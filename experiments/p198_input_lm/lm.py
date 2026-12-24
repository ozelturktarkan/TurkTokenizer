"""A fixed-size causal Transformer with a shared byte continuation head."""
from collections import defaultdict
import hashlib
import math
import random
import time

import torch
from torch import nn
from torch.nn import functional as F

from .data import PREFIX_BYTES, TARGET_BYTES, VOCAB

SEEDS = (145, 146, 147)
EPOCHS, BATCH = 2, 16
WIDTH, HEADS, LAYERS, EMBED = 96, 4, 3, 16
LR = 0.001
# LM-local symbols only. Physical P185 IDs pass through directly.
START, PAD, BYTE = VOCAB, VOCAB + 1, VOCAB + 2
LENGTH = PREFIX_BYTES + TARGET_BYTES


class Block(nn.Module):
    def __init__(self):
        super().__init__()
        self.norm1 = nn.LayerNorm(WIDTH)
        self.qkv = nn.Linear(WIDTH, 3 * WIDTH)
        self.out = nn.Linear(WIDTH, WIDTH)
        self.norm2 = nn.LayerNorm(WIDTH)
        self.ff = nn.Sequential(nn.Linear(WIDTH, 4 * WIDTH), nn.GELU(), nn.Linear(4 * WIDTH, WIDTH))

    def forward(self, x, causal):
        b, t, _ = x.shape
        q, k, v = self.qkv(self.norm1(x)).reshape(b, t, 3, HEADS, WIDTH // HEADS).permute(2, 0, 3, 1, 4).unbind(0)
        weights = (q @ k.transpose(-2, -1)) * (WIDTH // HEADS) ** -0.5
        weighted = weights.masked_fill(causal[:t, :t], -torch.inf).softmax(dim=-1) @ v
        x = x + self.out(weighted.transpose(1, 2).reshape(b, t, WIDTH))
        return x + self.ff(self.norm2(x))


class LanguageModel(nn.Module):
    def __init__(self):
        super().__init__()
        self.ids = nn.Embedding(BYTE + 256, EMBED, padding_idx=PAD)
        self.project = nn.Linear(EMBED, WIDTH)
        self.position = nn.Embedding(LENGTH, WIDTH)
        self.blocks = nn.ModuleList(Block() for _ in range(LAYERS))
        self.norm = nn.LayerNorm(WIDTH)
        self.head = nn.Linear(WIDTH, 256)
        self.register_buffer("causal", torch.ones(LENGTH, LENGTH, dtype=torch.bool).triu(1), persistent=False)

    def forward(self, inputs, positions):
        x = self.project(self.ids(inputs)) + self.position(torch.arange(inputs.size(1), device=inputs.device))
        for block in self.blocks:
            x = block(x, self.causal)
        batch = torch.arange(x.size(0), device=x.device)[:, None]
        return self.head(self.norm(x[batch, positions]))


def tensors(rows, arm):
    inputs = torch.full((len(rows), LENGTH), PAD, dtype=torch.long)
    positions = torch.zeros((len(rows), TARGET_BYTES), dtype=torch.long)
    labels = torch.full_like(positions, -100)
    for i, row in enumerate(rows):
        prefix = row[arm]
        target = list(row["target"].encode())
        if not 0 < len(prefix) <= PREFIX_BYTES or not 0 < len(target) <= TARGET_BYTES:
            raise ValueError("Örnek sabit bütçeye sığmıyor")
        sequence = [*prefix, START, *(BYTE + b for b in target[:-1])]
        inputs[i, :len(sequence)] = torch.tensor(sequence)
        positions[i, :len(target)] = torch.arange(len(prefix), len(sequence))
        labels[i, :len(target)] = torch.tensor(target)
    return inputs, positions, labels


def batches(size, seed):
    rng = random.Random(seed)
    for epoch in range(EPOCHS):
        order = list(range(size))
        rng.shuffle(order)
        for i in range(0, size, BATCH):
            yield epoch + 1, order[i:i + BATCH]


def losses(model, packed):
    inputs, positions, labels = packed
    scores = model(inputs, positions).transpose(1, 2)
    return F.cross_entropy(scores, labels, ignore_index=-100, reduction="none")


@torch.inference_mode()
def evaluate(model, packed, rows):
    model.eval()
    # Retain one raw sum per document for genuinely paired uncertainty estimates.
    docs = defaultdict(lambda: dict(nats=0., first_nats=0., bytes=0, samples=0))
    for start in range(0, len(rows), BATCH):
        part = tuple(a[start:start+BATCH] for a in packed)
        nll = losses(model, part)
        totals = torch.stack((nll.double().sum(1), nll[:, 0]), dim=1).tolist()
        for row, (total, first) in zip(rows[start:start+BATCH], totals, strict=True):
            d = docs[row["doc"]]
            d["nats"] += total
            d["first_nats"] += first
            d["bytes"] += len(row["target"].encode())
            d["samples"] += 1
    n = sum(d["bytes"] for d in docs.values())
    return dict(bpb=sum(d["nats"] for d in docs.values()) / (n * math.log(2)),
                first_byte_bits=sum(d["first_nats"] for d in docs.values()) / (len(rows) * math.log(2)),
                docs=dict(docs), bytes=n)


def initial_digest(model):
    h = hashlib.sha256()
    for p in model.parameters():
        h.update(p.detach().numpy().tobytes())
    return h.hexdigest()


def train_arm(out, seed, arm, splits, tick):
    torch.manual_seed(seed)
    net = LanguageModel()
    initial = initial_digest(net)
    net = net.cuda()
    packed = {k: tuple(t.cuda() for t in tensors(rows, arm)) for k, rows in splits.items()}
    opt = torch.optim.AdamW(net.parameters(), lr=LR, weight_decay=0.01, foreach=False)
    torch.cuda.reset_peak_memory_stats()
    tick(f"{seed} {arm} başlangıç ölçümü")
    before = evaluate(net, packed["dev"], splits["dev"])["bpb"]
    schedule = hashlib.sha256()
    slots = steps = seen_bytes = 0
    train_nats = 0.
    net.train()
    torch.cuda.synchronize()
    started = time.perf_counter()
    for epoch, indices in batches(len(splits["train"]), seed):
        part = tuple(t[indices] for t in packed["train"])
        per_byte = losses(net, part)
        n = sum(len(splits["train"][i]["target"].encode()) for i in indices)
        total = per_byte.sum()
        loss = total / n
        opt.zero_grad(set_to_none=True)
        loss.backward()
        nn.utils.clip_grad_norm_(net.parameters(), 1., error_if_nonfinite=True)
        opt.step()
        train_nats += total.detach().item()
        steps += 1
        slots += len(indices) * LENGTH
        seen_bytes += n
        schedule.update((" ".join(splits["train"][i]["id"] for i in indices) + "\n").encode())
        if steps % 64 == 0:
            tick(f"{seed} {arm} epoch {epoch}/{EPOCHS} · adım {steps}")
    torch.cuda.synchronize()
    seconds = time.perf_counter() - started
    after = evaluate(net, packed["dev"], splits["dev"])
    if not all(map(math.isfinite, (before, after["bpb"], after["first_byte_bits"], train_nats))):
        raise ValueError("Sonlu olmayan dil modeli ölçümü")
    # Write the checkpoint before the completion marker; a partial arm is retried.
    path = out / f"{seed}-{arm}.pt"
    tmp = path.with_suffix(".part")
    torch.save(net.state_dict(), tmp)
    tmp.replace(path)
    return dict(seed=seed, arm=arm, init_sha256=initial, parameters=sum(p.numel() for p in net.parameters()),
                schedule_sha256=schedule.hexdigest(), steps=steps, train_bytes=seen_bytes, padded_slots=slots,
                train_online_bpb=train_nats/(seen_bytes*math.log(2)), initial_bpb=before, final=after,
                train_seconds=seconds, peak_allocated_mib=torch.cuda.max_memory_allocated()/2**20)
