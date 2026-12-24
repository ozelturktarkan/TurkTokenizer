"""Frozen P247 decisions, witness separation and the necessary surface condition."""
from collections import Counter

from context_p21 import prepare_text, signature
from experiments.p198_input_lm.data import read, records
from experiments.p198_input_lm.run import verified
from experiments.p245_geri_nominal.material import ADJ_IDS, ADV_IDS, CALIB, PLAN, partitions
from experiments.p245_geri_nominal.model import ADJ, ADV
from experiments.p247_vocal_yap import pilot as parent
from experiments.p247_vocal_yap.material import ARCHIVE
from stable_p21 import ROOT, digest
from .model import BASE, window

P247 = parent.BASE / "runs/20261212T125920171414Z"
CONTROLS = {
    "p247_gains": {"target"}, "p246_gains": {"gain"}, "adverbs": {"adverb", "motion"},
    "indirect": {"separated_clear", "coordination_shared_possible", "different_object"},
    "other_nouns": {"noun"}, "remaining": {"remaining"},
}


def verify_inputs():
    prep = BASE / "preparation.json"
    for name, sha in read(prep)["inputs"].items():
        if digest(ROOT / name) != sha:
            raise ValueError("P248 girdisi değişti " + name)
    verified(P247 / "receipt.json", digest(parent.BASE / "preparation.json"), parent.OUTPUTS)
    return digest(prep)


def pos(row):
    return row["sid"], row["start"]


def panel():
    earlier, votes = parent.panel()
    archive = read(P247 / "decisions.json")
    if [pos(c) for c in earlier] != [pos(r) for r in archive]:
        raise ValueError("P247 konumları uyuşmuyor")
    for case, row in zip(earlier, archive, strict=True):
        if any(row[k] != v for k, v in case.items() if k != "before") or row["other_changes"]:
            raise ValueError("P247 kaynak kaydı uyuşmuyor " + row["sid"])
        old = row["p247"]
        if row["group"] in {"gain", "target"}:
            if (old["key"], old["route"], old["emitted"]) != (ADJ, "MORPH", ADJ_IDS):
                raise ValueError("P247 kazanımı doğrulanamadı")
        elif not row["unchanged"] or row["marked"]:
            raise ValueError("P247 kontrolü değişmiş")
    targets = [r for r in archive if r["group"] == "no_head"]
    if len(targets) != 6 or len({r["doc"] for r in targets}) != 6:
        raise ValueError("Altı ayrı hedef belgesi gerekli")
    for r in targets:
        old = r["p247"]
        if (r["note"]["reason"] != "no_surface_noun_head"
                or (old["key"], old["route"], old["emitted"]) != (ADV, "MORPH", ADV_IDS)
                or not r["text"].startswith("geri vokal " + r["verb"], r["start"])
                or r["source_geri"][1:4] != ["geri", "geri", "ADJ"]):
            raise ValueError("P247 hedefi uyuşmuyor " + r["sid"])
    if sum(r["group"] in tags for tags in CONTROLS.values() for r in archive) != 39:
        raise ValueError("P248 kontrol sayısı değişti")
    # This is a raw surface inventory, not a model evaluation on the other rows.
    hits = set()
    rows = read(ARCHIVE)["rows"]
    for r in rows:
        ctx = prepare_text(r["text"])
        i, = (i for i, u in enumerate(ctx.units) if u.start == r["start"])
        if window(ctx, i):
            hits.add(pos(r))
    if len(rows) != 378 or hits != {pos(r) for r in archive if r["group"] in {"target", "no_head"}}:
        raise ValueError("Arşivdeki doğrudan geri vokal yap… konumları değişti")
    return archive, votes


def calibration_inventory(votes):
    # P248 can diverge only inside window(). For all other sentences the frozen
    # P247 base logit and threshold population are identical by construction.
    plan, learn, hold = partitions([dict(doc=v["document"], text=v["text"]) for v in votes])
    cfg = read(P247 / "gate.json")
    if (cfg["calibration"] != digest(CALIB) or cfg["document_plan"] != digest(PLAN)
            or set(cfg["fit_documents"]) != learn or set(cfg["threshold_documents"]) != hold
            or cfg["threshold"] != cfg["base_threshold"] or cfg["threshold"] is None
            or any(x["marked"] for x in cfg["support"].values())):
        raise ValueError("P247 kalibrasyon kanıtı uyuşmuyor")
    seen, docs, counts = {}, set(), Counter()
    for row in records(CALIB):
        sid, doc, text = row["id"], row["document"], row["text"]
        if doc not in learn | hold or seen.setdefault(sid, (doc, text)) != (doc, text):
            raise ValueError("CALIB belge veya metin uyuşmazlığı " + sid)
        docs.add(doc)
        counts["fit" if doc in learn else "threshold"] += 1
    if docs != learn | hold:
        raise ValueError("CALIB belge kapsamı eksik")
    for sid, (doc, text) in seen.items():
        if "geri" not in text or "vokal" not in text:
            continue
        ctx = prepare_text(text)
        if signature(ctx) != plan["context_by_id"][sid] or any(window(ctx, i) for i in range(len(ctx.units))):
            raise ValueError("P248 için CALIB yeniden hesaplanmalı " + sid)
    for v in votes:
        ctx = prepare_text(v["text"])
        if any(window(ctx, i) for i in range(len(ctx.units))):
            raise ValueError("Dış tanıkta yeni kalıp bulundu " + v["sid"])
    return dict(rows=dict(counts), sentences=len(seen), fit_documents=len(learn),
                threshold_documents=len(hold), fit_windows=0, threshold_windows=0,
                calibration_sha256=cfg["calibration"], plan_sha256=cfg["document_plan"])
