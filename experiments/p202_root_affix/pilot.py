"""Inference-only paired ablations of P201's three trained hybrid adapters."""
from copy import copy
import math
from pathlib import Path

import torch

from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p198_input_lm import data
from experiments.p198_input_lm.run import store_marker, verified
from experiments.p201_ufak_hybrid import engine, pilot as p201
from experiments.p201_ufak_hybrid.inputs import CACHE, SEEDS
from stable_p21 import ROOT, digest
from .report import summarize

BASE = Path(__file__).resolve().parent
PARENT = p201.BASE / "runs/20261206T051928028014Z"
PANELS = ("news", "dev")
MODES = ("both", "neither", "no_root", "no_affix")
REPLAY_ATOL = 0.00001  # bit / target UTF-8 byte, checked for each document
OUTPUTS = ["run.json", "result.json", "SONUC.md", "environment.json"] + [
    f"{s}{suffix}.json" for s in SEEDS for suffix in ("", "-receipt")]


def verify():
    manifest = BASE / "preparation.json"
    for name, sha in data.read(manifest)["inputs"].items():
        if digest(ROOT / name) != sha:
            raise ValueError("P202 girdisi değişti " + name)
    verified(PARENT / "receipt.json", p201.verify(), p201.OUTPUTS)
    return digest(manifest)


def frozen_adapter(seed, device):
    record = data.read(PARENT / f"{seed}-hybrid.json")
    adapter = engine.InputAdapter()
    adapter.load_state_dict(torch.load(PARENT / f"{seed}-hybrid.pt", map_location="cpu", weights_only=True))
    if (record["seed"], record["arm"], record["final_sha256"]) != (seed, "hybrid", engine.signature(adapter)):
        raise ValueError("P201 hibrit ağırlık kimliği farklı")
    return adapter.requires_grad_(False).eval().to(device)


def physical_kinds():
    from codec_p21 import Tokenizer
    codec = Tokenizer()
    # 0 is for padding/other, 1 is ROOT, 2 is AFFIX. Use the physical registry,
    # which also covers append-only IDs and suffixes with empty surfaces.
    kind = {"ROOT": 1, "AFFIX": 2}
    return torch.tensor([kind.get(entry["kind"], 0) for entry in codec.entries], dtype=torch.uint8)


def views(rows, kinds, device):
    panel = engine.Panel(rows, device)
    ids, attention, labels, side, weights = panel.fields
    kinds = kinds.to(device)
    slot_kind = kinds[side]
    single = {}
    for mode, keep in (("no_root", 2), ("no_affix", 1)):
        # Mask AFTER P201 has divided by byte length + silent-affix count.
        # Keep the shape, slot order, and exact scale of the surviving channel.
        masked = weights.masked_fill(slot_kind != keep, 0)
        view = copy(panel)
        view.fields = (ids, attention, labels, side, masked)
        single[mode] = view
    if not torch.equal(single["no_root"].fields[-1] + single["no_affix"].fields[-1], weights):
        raise ValueError("Kök ve ek maskeleri P201 ağırlıklarını tam ayırmadı")
    zero_ids = [k for r in rows for slot in r["zeros"] for k in slot]
    if zero_ids and not torch.all(kinds[zero_ids] == 2).item():
        raise ValueError("Yüzeysiz ek sınıfı doğrulanamadı")
    root = (single["no_affix"].fields[-1] > 0).flatten(1).any(1)
    affix = (single["no_root"].fields[-1] > 0).flatten(1).any(1)
    coverage = dict(samples=len(rows), docs=len({r["doc"] for r in rows}),
                    bytes=sum(r["nbytes"] for r in rows), target_tokens=sum(len(r["y"]) for r in rows),
                    root=int(root.sum()), affix=int(affix.sum()), both=int((root & affix).sum()),
                    any_morph=int((root | affix).sum()), silent_affixes=len(zero_ids))
    return {"both":panel, "neither":panel, **single}, coverage


def panels(device, expected):
    groups = {role: [] for role in PANELS}
    for row in data.records(CACHE):
        if row["split"] in groups:
            groups[row["split"]].append(row)
    kinds = physical_kinds()
    all_views, coverage = {}, {}
    for role, rows in groups.items():
        all_views[role], c = views(rows, kinds, device)
        coverage[role] = c
        d = expected[role]
        for k, old in (("docs","docs"), ("samples","samples"), ("bytes","target_bytes"),
                       ("target_tokens","target_tokens"), ("any_morph","samples_with_morph"),
                       ("silent_affixes","zero_affixes")):
            if c[k] != d[old]:
                raise ValueError("P201 panel sayısı uyuşmuyor " + role + " " + k)
    return all_views, coverage


def replay_error(actual, reference):
    if actual["bytes"] != reference["bytes"] or actual["docs"].keys() != reference["docs"].keys():
        raise ValueError("P201 tekrarında belge veya hedef baytlar farklı")
    errors = [abs(actual["bpb"] - reference["bpb"])]
    for doc, a in actual["docs"].items():
        b = reference["docs"][doc]
        if (a["bytes"], a["samples"]) != (b["bytes"], b["samples"]):
            raise ValueError("P201 tekrarında belge kapsamı farklı " + doc)
        errors.append(abs(a["nats"] - b["nats"]) / (a["bytes"] * math.log(2)))
    if not all(math.isfinite(x) and x <= REPLAY_ATOL for x in errors):
        raise ValueError("P201 tekrarında belge kaybı toleransı aşıldı")
    return max(errors)


def execute(out, prep, tick):
    env = p201.configure()
    env_file = out / "environment.json"
    if env_file.exists() and data.read(env_file) != env:
        raise ValueError("Devam edilen ölçümde CUDA ortamı değişti")
    atomic_json(env_file, env)
    original = data.read(PARENT / "result.json")
    tick("P201 haber ve DEV hizalamaları ile fiziksel kök ve ek sınıfları")
    all_views, coverage = panels("cuda", original["counts"])
    base = engine.load_base("cuda")
    scores = {}
    for seed in SEEDS:
        path = out / f"{seed}.json"
        marker = out / f"{seed}-receipt.json"
        if marker.exists():
            verified(marker, prep, [path.name])
        else:
            adapter = frozen_adapter(seed, base.device)
            reference = original["evaluations"][f"{seed}-hybrid"]
            measurements, replay = {}, {}
            for role in PANELS:
                measurements[role], replay[role] = {}, {}
                for mode in MODES:
                    tick(f"{seed} · {role} · {mode}")
                    score = engine.evaluate(base, adapter, all_views[role][mode], mode != "neither")
                    measurements[role][mode] = score
                    if mode in ("both","neither"):
                        key = role if mode == "both" else role + "_off"
                        replay[role][mode] = replay_error(score, reference[key])
            atomic_json(path, dict(seed=seed, measurements=measurements, max_replay_error_bpb=replay))
            store_marker(marker, prep, [path])
        scores[seed] = data.read(path)
    tick("Eşlenmiş belge aralıkları ve tohum başına kapatma etkisi")
    return dict(parent=PARENT.name, environment=env, coverage=coverage, replay_atol_bpb=REPLAY_ATOL,
                replay={s:v["max_replay_error_bpb"] for s,v in scores.items()},
                summary={role:summarize(scores, original["training"], role, coverage[role]["bytes"])
                         for role in PANELS})
