"""Replay two P202 news rows while suppressing one active physical root ID at a time."""
import math
from pathlib import Path

import torch

from experiments.p198_input_lm import data
from experiments.p198_input_lm.run import verified
from experiments.p200_fresh_docs.pilot import read_news
from experiments.p201_ufak_hybrid import engine
from experiments.p201_ufak_hybrid.inputs import CACHE, SEEDS, native_tools
from experiments.p202_root_affix import pilot as p202
from stable_p21 import ROOT, digest

BASE = Path(__file__).resolve().parent
PARENT = p202.BASE / "runs/20261206T064912597718Z"
CASES = {"halktv:38234/5": 202, "halktv:11177/9": 203}
OUTPUTS = ["run.json", "result.json", "SONUC.md"]


def verify():
    path = BASE / "preparation.json"
    for name, expected in data.read(path)["inputs"].items():
        if digest(ROOT / name) != expected:
            raise ValueError("P203 girdisi değişti " + name)
    verified(PARENT / "receipt.json", p202.verify(), p202.OUTPUTS)
    return digest(path)


def prepare(device):
    from codec_p21 import Tokenizer
    rows = [r for r in data.records(CACHE) if r["split"] == "news"]
    sources = read_news()
    if [r["id"] for r in rows] != [r["id"] for r in sources]:
        raise ValueError("P201 haber sırası değişti")
    # P201/P202 pads side slots across the panel and native tokens within the
    # original microbatch. Both shapes can affect BF16 rounding on replay.
    panel = engine.Panel(rows, device)
    codec = Tokenizer()
    is_root = torch.tensor([r["kind"] == "ROOT" for r in codec.entries], device=device)
    tok, pieces = native_tools()
    cases = {}
    for i,(r,src) in enumerate(zip(rows,sources,strict=True)):
        if r["id"] not in CASES:
            continue
        if (r["doc"] != src["doc"] or r["p"] != tok.encode(src["prefix"],add_special_tokens=False).ids
                or r["y"] != tok.encode(src["target"],add_special_tokens=False).ids
                or r["nbytes"] != len(src["target"].encode())):
            raise ValueError("P201 başlangıcı veya hedefi uyuşmuyor " + r["id"])
        start = i - i % engine.MICRO
        batch = panel.batch(list(range(start,min(start+engine.MICRO,len(rows)))))
        at = i-start
        side, weights = batch[-2][at], batch[-1][at]
        roots = is_root[side] & (weights > 0)
        if roots[len(r["p"]):].any() or not roots.any():
            raise ValueError("Görünür kök konumları geçersiz " + r["id"])
        root_info = []
        for k in sorted(set(side[roots].tolist())):
            entry = codec.entries[k]
            positions = ((side == k) & roots).any(1).nonzero().flatten().tolist()
            root_info.append(dict(id=k, surface=codec.surfaces[k].decode(), lemma=entry["lemma"],
                                  pos=entry["root_pos"], native_positions=positions))
        meta = dict(id=r["id"],doc=r["doc"],prefix=src["prefix"],target=src["target"],nbytes=r["nbytes"],
                    focus_seed=CASES[r["id"]], roots=root_info, target_ids=r["y"],
                    target_pieces=[pieces[k].hex() for k in r["y"]])
        cases[r["id"]] = (meta,batch,at,roots)
    if cases.keys() != CASES.keys():
        raise ValueError("İki seçilmiş haber bulunamadı")
    return cases


def suppress(batch, at, mask):
    # Alter only physical votes in this one example, after P201 normalization.
    weights = batch[-1].clone()
    weights[at].masked_fill_(mask, 0)
    return (*batch[:-1], weights)


@torch.inference_mode()
def score(base, adapter, batch, at):
    losses, active = engine.loss_rows(base, adapter, batch, True)
    counts = active.sum(1).tolist()
    parts = losses.double().cpu().split(counts)[at]
    nats = parts.sum().item()
    if not math.isfinite(nats):
        raise ValueError("Sonlu olmayan hedef kaybı")
    return dict(nats=nats, bits=nats/math.log(2), token_bits=(parts/math.log(2)).tolist())


def replay(score_result, ref, meta):
    if (ref["bytes"],ref["samples"]) != (meta["nbytes"],1):
        raise ValueError("P202 haber kapsamı değişti")
    err = abs(score_result["nats"]-ref["nats"])/(math.log(2)*ref["bytes"])
    if not math.isfinite(err) or err > p202.REPLAY_ATOL:
        raise ValueError(f"P202 tekrarı uyuşmuyor {meta['id']} · {err:.8f} bit/bayt")
    return err


def execute(tick):
    env = p202.p201.configure()
    tick("İki haberin P201 tokenları ve fiziksel kökleri")
    cases = prepare("cuda")
    base = engine.load_base("cuda")
    result = {key:dict(meta=case[0],seeds={}) for key,case in cases.items()}
    for seed in SEEDS:
        adapter = p202.frozen_adapter(seed, base.device)
        old = data.read(PARENT / f"{seed}.json")["measurements"]["news"]
        for key,(meta,batch,at,roots) in cases.items():
            tick(f"{seed} · {key} · iki kontrol ve tek tek kök kapatma")
            full = score(base,adapter,batch,at)
            off = score(base,adapter,suppress(batch,at,roots),at)
            errors = {mode:replay(value,old[mode]["docs"][meta["doc"]],meta)
                      for mode,value in (("both",full),("no_root",off))}
            single = {}
            for item in meta["roots"]:
                k = item["id"]
                masked = suppress(batch,at,roots & (batch[-2][at] == k))
                s = score(base,adapter,masked,at)
                single[str(k)] = dict(**s,delta_bits=s["bits"]-full["bits"],
                                      delta_token_bits=[a-b for a,b in zip(s["token_bits"],full["token_bits"],strict=True)])
            joint = off["bits"]-full["bits"]
            result[key]["seeds"][str(seed)] = dict(both=full,no_root=off,joint_bits=joint,single=single,
                    residual_bits=joint-sum(v["delta_bits"] for v in single.values()),replay_error_bpb=errors)
    return dict(environment=env, p201_run=p202.PARENT.name, p202_run=PARENT.name,
                replay_atol_bpb=p202.REPLAY_ATOL, cases=result)
