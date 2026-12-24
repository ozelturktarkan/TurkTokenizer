"""Train only a small residual on top of the frozen native Ufak Zeka embeddings."""
from collections import defaultdict
import hashlib
import math
import time

import torch
from torch import nn
from torch.nn import functional as F

from experiments.p198_input_lm.lm import batches
from .inputs import MODEL, NATIVE, PAD

WIDTH, RANK, RADIX = 768, 16, 1024
MICRO = 4
RATE = 0.0002
PARAMS = (2*RADIX + WIDTH)*RANK


def load_base(device):
    from transformers import AutoModelForCausalLM
    base = AutoModelForCausalLM.from_pretrained(MODEL, local_files_only=True, trust_remote_code=False,
                                                torch_dtype=torch.bfloat16, attn_implementation="sdpa")
    base.requires_grad_(False).eval()
    base.config.use_cache = False
    if (sum(p.numel() for p in base.parameters()) != 182492928 or
            tuple(base.get_input_embeddings().weight.shape) != (NATIVE,WIDTH) or
            base.get_output_embeddings().weight is not base.get_input_embeddings().weight):
        raise ValueError("Ufak Zeka model kimliği veya bağlı girdi/çıktı ağırlıkları farklı")
    return base.to(device)


class InputAdapter(nn.Module):
    def __init__(self):
        super().__init__()
        self.low = nn.Embedding(RADIX, RANK)
        self.high = nn.Embedding(RADIX, RANK)
        self.up = nn.Linear(RANK, WIDTH, bias=False)
        nn.init.normal_(self.low.weight, std=0.1)
        nn.init.normal_(self.high.weight, std=0.1)
        nn.init.zeros_(self.up.weight)

    def code(self, ids):
        # Odd multiplier permutes the joint native + physical ID space one-to-one.
        # Unique row pairs, shared factors; the two namespaces never share a pair.
        key = (499979*ids + 104729) % (RADIX*RADIX)
        return self.low(key % RADIX) + self.high(key // RADIX)

    def forward(self, base_embeddings, ids, side, weights, use_morph):
        native = self.code(ids)
        physical = (self.code(NATIVE+side) * weights.unsqueeze(-1)).sum(dim=2)
        correction = self.up(native + physical * float(use_morph))
        return base_embeddings + correction.to(base_embeddings.dtype)


def signature(module):
    h = hashlib.sha256()
    for k,v in module.state_dict().items():
        h.update(k.encode())
        h.update(v.detach().cpu().contiguous().view(torch.uint8).numpy().tobytes())
    return h.hexdigest()


class Panel:
    def __init__(self, rows, device):
        self.rows = rows
        self.lengths = [len(r["p"]) + len(r["y"]) - 1 for r in rows]
        length = max(self.lengths)
        slots = max(1, max(len(slot)+len(zero) for r in rows for slot,zero in zip(r["links"],r["zeros"],strict=True)))
        shape = (len(rows), length)
        ids = torch.full(shape, PAD, dtype=torch.long)
        labels = torch.full(shape, -100, dtype=torch.long)
        side = torch.zeros((*shape,slots), dtype=torch.long)
        weights = torch.zeros_like(side,dtype=torch.float32)
        ends = torch.tensor(self.lengths)
        for i,r in enumerate(rows):
            p,y = r["p"],r["y"]
            ids[i,:ends[i]] = torch.tensor(p+y[:-1])
            labels[i,len(p)-1:ends[i]] = torch.tensor(y)
            for j,(slot,zero) in enumerate(zip(r["links"],r["zeros"],strict=True)):
                votes = slot + [[k,1] for k in zero]
                if votes:
                    keys,counts = zip(*votes)
                    side[i,j,:len(votes)] = torch.tensor(keys)
                    weights[i,j,:len(votes)] = torch.tensor(counts,dtype=torch.float32) / (r["sizes"][j]+len(zero))
        mask = torch.arange(length)[None,:] < ends[:,None]
        self.fields = tuple(x.to(device) for x in (ids, mask, labels, side, weights))

    def batch(self, indices):
        length = max(self.lengths[i] for i in indices)
        return tuple(x[indices,:length] for x in self.fields)


def loss_rows(base, adapter, batch, use_morph):
    ids, mask, labels, side, weights = batch
    emb = base.get_input_embeddings()(ids)
    if adapter is not None:
        emb = adapter(emb, ids, side, weights, use_morph)
    hidden = base.model(inputs_embeds=emb, attention_mask=mask, use_cache=False).last_hidden_state
    # Use the original, tied 40,960-way output head only where a target is scored.
    active = labels != -100
    logits = base.get_output_embeddings()(hidden[active])
    nll = F.cross_entropy(logits.float(), labels[active], reduction="none")
    return nll, active


@torch.inference_mode()
def evaluate(base,adapter,panel,use_morph):
    docs = defaultdict(lambda:dict(nats=0., bytes=0, samples=0))
    for start in range(0,len(panel.rows),MICRO):
        idx = list(range(start,min(start+MICRO,len(panel.rows))))
        nll, _ = loss_rows(base,adapter,panel.batch(idx),use_morph)
        parts = nll.double().cpu().split([len(panel.rows[i]["y"]) for i in idx])
        for i,part in zip(idx,parts,strict=True):
            r = panel.rows[i]
            d = docs[r["doc"]]
            d["nats"] += part.sum().item()
            d["bytes"] += r["nbytes"]
            d["samples"] += 1
    count = sum(d["bytes"] for d in docs.values())
    bpb = sum(d["nats"] for d in docs.values()) / (math.log(2)*count)
    if not math.isfinite(bpb):
        raise ValueError("Sonlu olmayan Ufak Zeka kaybı")
    return dict(bpb=bpb, docs=dict(docs), bytes=count)


def train_arm(base,panel,seed,arm,path,tick):
    torch.manual_seed(seed)
    adapter = InputAdapter().to(base.device)
    initial = signature(adapter)
    opt = torch.optim.AdamW(adapter.parameters(), lr=RATE, weight_decay=0.01, foreach=False)
    stats = dict(steps=0, train_bytes=0, target_tokens=0, padded_slots=0)
    order = hashlib.sha256()
    total_nats = 0.
    torch.cuda.reset_peak_memory_stats()
    torch.cuda.synchronize()
    started = time.perf_counter()
    for epoch, indices in batches(len(panel.rows), seed):
        denom = sum(panel.rows[i]["nbytes"] for i in indices)
        order.update((" ".join(panel.rows[i]["id"] for i in indices)+"\n").encode())
        opt.zero_grad(set_to_none=True)
        for j in range(0,len(indices),MICRO):
            batch = panel.batch(indices[j:j+MICRO])
            nll,_ = loss_rows(base,adapter,batch,arm=="hybrid")
            total = nll.sum()
            (total/denom).backward()
            total_nats += total.detach().item()
            stats["target_tokens"] += nll.numel()
            stats["padded_slots"] += batch[0].numel()
        nn.utils.clip_grad_norm_(adapter.parameters(),1.,error_if_nonfinite=True)
        opt.step()
        stats["steps"] += 1
        stats["train_bytes"] += denom
        if stats["steps"] == 1 or stats["steps"] % 32 == 0:
            tick(f"{seed} {arm} · epoch {epoch}/2 · adım {stats['steps']}/384")
    torch.cuda.synchronize()
    final = signature(adapter)
    params = sum(p.numel() for p in adapter.parameters())
    if initial == final or params != PARAMS or torch.count_nonzero(adapter.up.weight).item() == 0:
        raise ValueError("Girdi katmanı güncellenmedi")
    tmp = path.with_suffix(".part")
    torch.save(adapter.state_dict(), tmp)
    tmp.replace(path)
    return dict(seed=seed,arm=arm,parameters=params,init_sha256=initial,final_sha256=final,
                schedule_sha256=order.hexdigest(),training_bpb=total_nats/(math.log(2)*stats["train_bytes"]),
                train_seconds=time.perf_counter()-started,peak_mib=torch.cuda.max_memory_allocated()/2**20,**stats)
