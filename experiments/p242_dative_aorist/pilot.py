"""Fit a scorer-bound A2 and evaluate actual emissions against the frozen P241 arm."""
from collections import Counter
from itertools import groupby
import json
from pathlib import Path

from context_p21 import prepare_text, signature
from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p198_input_lm.data import read, records
from experiments.p198_input_lm.run import verified
from experiments.p241_right_aorist import pilot as previous
from stable_p21 import ROOT, digest
from training_controls.architecture_p21.gate_train import eligible, fit
from .model import BASE, FINITE, INCOME, MARK, P241_RUN, VERB_IDS, DativeTokenizer, p241

AUDIT = ROOT / "research/p241-gelir-yonelme-bagi.json"
OUTPUTS = ("run.json", "gate.json", "decisions.json", "result.json", "SONUC.md")


def verify():
    prep = BASE / "preparation.json"
    for name, expected in read(prep)["inputs"].items():
        if digest(ROOT / name) != expected:
            raise ValueError("P242 girdisi değişti " + name)
    verified(P241_RUN / "receipt.json", previous.verify(), previous.OUTPUTS)
    return digest(prep)


def panel():
    rows = read(AUDIT)["rows"]
    for r in rows:
        r["group"] = ("target" if r["local_trigger"] else "unlinked") if r["role"] == "main_onset" else r["role"]
        r["document"] = ("parla:" + Path(r["source"]).stem if r["sid"].startswith("tbmm-")
                         else r["sid"].rsplit(".", 1)[0])
        assert r["text"][r["start"]:].startswith(r["surface"])
    counts = Counter(r["group"] for r in rows)
    if (counts != dict(target=4, unlinked=2, income=6, manner=6)
            or len({r["sid"] for r in rows}) != len(rows)):
        raise ValueError("P242 paneli beklenen dört hedef ve kontrollerle uyuşmuyor")
    return rows


def partitions(rows):
    plan = read(p241.parent.GATE_PLAN)
    fit_docs, hold_docs = previous.calibration_documents(plan, read(p241.P240 / "gate.json"))
    if ({r["document"] for r in rows} & (fit_docs | hold_docs) or
            {signature(prepare_text(r["text"])) for r in rows} & set(plan["context_by_id"].values())):
        raise ValueError("P242 panel belgesi veya cümlesi kalibrasyonda bulundu")
    return plan, fit_docs, hold_docs


def calibrate(child, rows, out, tick):
    plan, fit_docs, hold_docs = partitions(rows)
    folds = {"fit": [], "threshold": []}
    counts = {key: Counter() for key in folds}
    hits = []
    seen = set()
    for n, (sid, group) in enumerate(groupby(records(p241.parent.CALIB), key=lambda r:r["id"]), 1):
        items = list(group)
        text, doc = items[0]["text"], items[0]["document"]
        ctx = prepare_text(text)
        assert sid not in seen and doc in fit_docs | hold_docs
        assert signature(ctx) == plan["context_by_id"][sid]
        seen.add(sid)
        fold = "fit" if doc in fit_docs else "threshold"
        _, proposals = child.prepare(ctx)
        for r in items:
            u = ctx.units[r["unit"]]
            assert (r["document"], r["text"], r["start"], r["end"], r["raw"]) == (
                doc, text, u.start, u.end, text[u.start:u.end])
            p = proposals[r["unit"]]
            d = p["decision"]
            row = dict(raw=r["raw"], document=doc, decision=d, boundary=p["boundary"],
                       source_label_resolved=r["source_label_resolved"], encodable=p["encodable"],
                       search_complete=p["search_complete"], correct=bool(d and d["path"]["key"] == r["gold_key"]))
            folds[fold].append(row)
            counts[fold]["rows"] += 1
            if d and d.get(p241.MARK):
                counts[fold]["right_accepted"] += 1
            if d and d.get(MARK):
                counts[fold]["changed"] += 1
                labeled = eligible(row) and row["source_label_resolved"]
                counts[fold]["eligible_labeled"] += int(labeled)
                counts[fold]["correct_labeled"] += int(labeled and row["correct"])
                hits.append(dict(sid=sid, document=doc, start=u.start, fold=fold,
                                 proposed=d["path"]["key"], reference=r["gold_key"], eligible_labeled=labeled))
        if n % 500 == 0:
            tick(f"P242 A3 ile CALIB · {n} cümle")
    freq = child.parent.original_gate.delegate.frequencies
    cfg = fit(folds["fit"], folds["threshold"], freq, "evidence", read(p241.P240 / "gate.json")["l2"])
    assert set(cfg["fit_documents"]) == fit_docs and set(cfg["threshold_documents"]) == hold_docs
    cfg.update(a1=child.a1_contract_id, a3=child.scorer.model_id, parent_gate=child.parent.gate.model_id,
               scope="P242_changed_paths_only", calibration=digest(p241.parent.CALIB),
               plan=digest(p241.parent.GATE_PLAN), preparation=digest(BASE / "preparation.json"),
               support=counts, calibration_hits=hits)
    path = out / "gate.json"
    atomic_json(path, cfg)
    child.bind(path)
    return cfg


def physical(span):
    return (span["start"], span["end"], span["route"], span["input_ids"])


def inspect(child, row):
    before, output = child.compare(row["text"])
    after = output["spans"]
    if len(before) != len(after) or child.decode(output["input_ids"]) != row["text"]:
        raise ValueError("P242 cümle sınırları veya geri çözüm uyuşmuyor")
    i, = (i for i,s in enumerate(before) if s["start"] == row["start"] and s["raw"] == row["surface"])
    old = previous.snapshot(before[i], child.codec)
    new = previous.snapshot(after[i], child.codec)
    if (json.loads(old["key"]), old["route"], old["emitted"]) != (
            row["left_chosen"], row["p241_route"], row["ids"]):
        raise ValueError("P241 arşiv kararı yeniden üretilemedi " + row["sid"])
    others_same = all(physical(a) == physical(b) for j,(a,b) in enumerate(zip(before, after)) if j != i)
    proposal = after[i]["proposal"]
    return dict(sid=row["sid"], document=row["document"], group=row["group"], text=row["text"],
                prev=row["prev_surface"], surface=row["surface"], right=row["right_surface"],
                source_label=row.get("gold") or row["ud"]["left"], P241=old, P242=new,
                evidence=proposal.get(MARK), margin=proposal["margin"],
                exact_a3=new["key"] == FINITE and new["ids"] == VERB_IDS,
                exact_a2=new["key"] == FINITE and new["route"] == "MORPH" and new["emitted"] == VERB_IDS,
                same=physical(before[i]) == physical(after[i]), other_spans_same=others_same)


def execute(out, tick):
    rows = panel()
    tick("Donmuş P240 ve P241 bileşenleri yükleniyor")
    parent = p241.PairTokenizer(p241.load_parent(), P241_RUN / "gate.json")
    child = DativeTokenizer(parent)
    tick("P242 A3 kararlarıyla 24 CALIB belgesinde A2 eğitimi ve 17 ayrı belgede eşik seçimi")
    gate = calibrate(child, rows, out, tick)
    tick("Dört hedef ve on dört kontrol · A3 önerisi ve yayımlanan fiziksel ID karşılaştırması")
    results = [inspect(child, row) for row in rows]
    atomic_json(out / "decisions.json", results)
    targets = [r for r in results if r["group"] == "target"]
    controls = {}
    for group in ("income", "manner", "unlinked"):
        members = [r for r in results if r["group"] == group]
        controls[group] = dict(total=len(members), kept=sum(r["same"] and r["other_spans_same"] for r in members),
                               triggered=sum(bool(r["evidence"]) for r in members))
    income = [r for r in results if r["group"] == "income"]
    assert all(r["P241"]["key"] == INCOME and r["P241"]["emitted"] == [216933] for r in income)
    return dict(a1=child.a1_contract_id, a3=child.scorer.model_id, a2=child.gate.model_id,
                parent_a2=parent.gate.model_id, threshold=gate["threshold"], support=gate["support"],
                fit_documents=len(gate["fit_documents"]), threshold_documents=len(gate["threshold_documents"]),
                targets=len(targets), selected=sum(r["exact_a3"] for r in targets),
                accepted=sum(r["exact_a2"] for r in targets), controls=controls,
                targets_with_unchanged_neighbors=sum(r["other_spans_same"] for r in targets))
