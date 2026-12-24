"""Estimate one coefficient on the original fit fold and replay actual ID emission."""
from collections import Counter
from itertools import groupby
import json
import math

from candidates_p21 import encode_path
from context_p21 import prepare_text, signature
from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p198_input_lm.data import read, records
from experiments.p198_input_lm.run import verified
from stable_p21 import ROOT, digest
from .model import BASE, MARK, P240, PairTokenizer, load_parent, parent, shift, surface_pairs, witness

AUDIT = ROOT / "research/p240-ikileme-a2-baglam-kaniti.json"
TRAIN_PLAN = ROOT / "results_architecture_p21/document-plan.json"
TARGETS = ("1.3.306", "1.17.215", "3.198.85")
CONTROLS = ("olur olmaz", "ister istemez")
OUTPUTS = ("run.json", "calibration.json", "gate.json", "decisions.json", "result.json", "SONUC.md")


def verify():
    prep = BASE / "preparation.json"
    for name, expected in read(prep)["inputs"].items():
        if digest(ROOT / name) != expected:
            raise ValueError("P241 girdi özeti uyuşmuyor " + name)
    verified(P240 / "receipt.json", parent.verify(), parent.OUTPUTS)
    sources = read(AUDIT)["sources"]
    assert digest(P240 / "receipt.json") == sources["p240_receipt"]
    assert digest(ROOT / sources["panel"]) == sources["panel_sha256"]
    return digest(prep)


def fit_weight(rows, l2):
    """Minimise mean binary log loss on marked fit rows + l2 * weight**2."""
    if not rows:
        return 0.
    if l2 <= 0:
        raise ValueError("Pozitif düzenleme gerekli")
    bound = 1. / (2. * l2) + 1.
    lo, hi = -bound, bound
    for _ in range(64):
        mid = (lo + hi) / 2.
        grad = sum(shift(r["score"], mid) - r["correct"] for r in rows) / len(rows) + 2. * l2 * mid
        if grad == 0:
            return mid
        if grad > 0:
            hi = mid
        else:
            lo = mid
    return (lo + hi) / 2.


def calibration_documents(plan, baseline):
    # P25 stores the TRAIN count. P21 stores the corresponding document IDs as keys.
    train = set(read(TRAIN_PLAN)["documents"])
    if len(train) != plan["train_documents"]:
        raise ValueError("P21 TRAIN belge sayısı P25 planındaki sayıyla uyuşmuyor")
    train.update(w["document"] for w in read(P240 / "witnesses.json"))
    fit, hold = set(plan["fit_documents"]), set(plan["threshold_documents"])
    if (len(fit), len(hold)) != (24, 17) or fit & hold or (fit | hold) & train:
        raise ValueError("TRAIN, CALIB öğrenme ve eşik belgelerinin ayrımı doğrulanamadı")
    if any(plan["overlap_signatures"].values()):
        raise ValueError("P25 planında ortak bağlam imzası var")
    if fit != set(baseline["fit_documents"]) or hold != set(baseline["threshold_documents"]):
        raise ValueError("CALIB belge kimlikleri P240 kapısıyla uyuşmuyor")
    return fit, hold


def calibrate(rt, panel, baseline):
    plan = read(parent.GATE_PLAN)
    fit, hold = calibration_documents(plan, baseline)
    reserved = {signature(prepare_text(r["text"])) for r in panel if r["sid"] in TARGETS}
    rows, seen_docs, seen_ids = [], set(), set()
    seen_folds = Counter()
    for sid, group in groupby(records(parent.CALIB), key=lambda r: r["id"]):
        items = list(group)
        doc, text = items[0]["document"], items[0]["text"]
        ctx = prepare_text(text)
        sig = signature(ctx)
        assert sig == plan["context_by_id"][sid] and sig not in reserved
        assert sid not in seen_ids and doc in fit | hold
        assert all((r["text"], r["document"]) == (text, doc) for r in items)
        seen_ids.add(sid)
        seen_docs.add(doc)
        fold = "fit" if doc in fit else "hold"
        seen_folds[fold] += 1
        pairs = list(surface_pairs(ctx))
        if not pairs:
            continue
        spans = rt.analyze_sentence(text)["spans"]
        labels = {r["unit"]: r for r in items}
        assert len(labels) == len(items)
        for i, j in pairs:
            proof = witness(spans[i], spans[j])
            if not proof:
                continue
            src = labels.get(i)
            if src:
                assert (src["raw"], src["start"], src["end"]) == (
                    spans[i]["raw"], spans[i]["start"], spans[i]["end"])
            gold = src["gold_key"] if src and src["source_label_resolved"] else None
            rows.append(dict(sid=sid, document=doc, fold=fold, start=spans[i]["start"],
                             pair=text[spans[i]["start"]:spans[j]["end"]], gold=gold, proof=proof,
                             correct=(proof["left_key"] == gold) if gold else None,
                             accepted_before=spans[i]["route"] == "MORPH", score=spans[i]["admission"]["risk_score"]))
    assert seen_docs == fit | hold
    weight = fit_weight([r for r in rows if r["fold"] == "fit" and r["correct"] is not None], baseline["l2"])
    cut = baseline["threshold"]
    summary = {}
    for fold, docs in (("fit", fit), ("hold", hold)):
        selected = [r for r in rows if r["fold"] == fold]
        for r in selected:
            r["after_score"] = shift(r["score"], weight)
            r["accepted_after"] = r["after_score"] >= cut
            assert r["accepted_before"] == (r["score"] >= cut)
        opened = [r for r in selected if r["accepted_after"] and not r["accepted_before"]]
        summary[fold] = dict(documents=len(docs), sentences=seen_folds[fold], active=len(selected),
                             active_docs=len({r["document"] for r in selected}),
                             resolved=sum(r["correct"] is not None for r in selected),
                             positive=sum(r["correct"] is True for r in selected),
                             opens_correct=sum(r["correct"] is True for r in opened),
                             opens_wrong=sum(r["correct"] is False for r in opened),
                             opens_unknown=sum(r["correct"] is None for r in opened),
                             closed=sum(r["accepted_before"] and not r["accepted_after"] for r in selected))
    return dict(weight=weight, l2=baseline["l2"], threshold=cut, folds=summary, active_rows=rows)


def snapshot(span, codec):
    d = span["proposal"]
    path = d["path"] if d else None
    return dict(key=path["key"] if path else None,
                ids=encode_path(path, codec, span["raw"]) if path else None,
                score=span["admission"]["risk_score"], route=span["route"], emitted=span["input_ids"],
                reason=span["reason"])


def route_ids(span):
    return span["route"], span["input_ids"]


def evaluate(child, row):
    before, output = child.compare(row["text"])
    after = output["spans"]
    by_start = {s["start"]: i for i, s in enumerate(before)}
    pair = {}
    for side, offset in (("left", row["p"]), ("right", row["q"])):
        i = by_start[offset]
        old, new = snapshot(before[i], child.codec), snapshot(after[i], child.codec)
        archive = row[side]
        assert (archive["key"], archive["ids"], archive["accepted"]) == (
            old["key"], old["ids"], old["route"] == "MORPH"), (row["sid"], side)
        a, b = archive["score"], old["score"]
        assert (a is None and b is None) or (a is not None and b is not None and math.isclose(a,b,abs_tol=1e-8))
        assert (old["key"], old["ids"]) == (new["key"], new["ids"])
        pair[side] = dict(before=old, after=new, same=route_ids(before[i]) == route_ids(after[i]))
    for a, b in zip(before, after, strict=True):
        if MARK not in (b["proposal"] or {}):
            assert route_ids(a) == route_ids(b) and a["admission"] == b["admission"]
    left = pair["left"]
    note = (after[by_start[row["p"]]]["proposal"] or {}).get(MARK)
    assert bool(note) == row["both_selected_right_accepted"], row["sid"]
    new = left["after"]
    correct = (json.loads(new["key"]) == row["expected"] and new["emitted"] == new["ids"]
               if row["expected"] is not None and new["route"] == "MORPH" else None)
    return dict(sid=row["sid"], document=row["doc"], fold=row["fold"], pair=row["pair"],
                usage=row["usage"], text=row["text"], expected=row["expected"], reference=row["reference_left"],
                expected_basis=row["expected_basis"], evidence=note, **pair, correct_accepted=correct,
                opened=left["before"]["route"] == "BPE" and new["route"] == "MORPH",
                retained=left["same"] and pair["right"]["same"])


def family(row):
    return row["pair"].replace("İ", "i").lower()


def execute(out, tick):
    audit = read(AUDIT)
    panel = audit["positions"]
    tick("P240 A3 ağırlıkları ve P240 A2 yükleniyor")
    rt = load_parent()
    assert (rt.scorer.model_id, rt.gate.model_id) == (audit["sources"]["model"], audit["sources"]["gate"])
    tick("24 ayrı CALIB öğrenme belgesi ve 17 eşik belgesinde sağ fiil kanıtı")
    cal = calibrate(rt, panel, read(P240 / "gate.json"))
    atomic_json(out / "calibration.json", cal)
    gate = dict(a1=rt.a1_contract_id, a3=rt.scorer.model_id, parent_a2=rt.gate.model_id,
                calibration=digest(out / "calibration.json"), preparation=digest(BASE / "preparation.json"),
                threshold=cal["threshold"], weight=cal["weight"])
    atomic_json(out / "gate.json", gate)
    child = PairTokenizer(rt, out / "gate.json")
    tick("Üç hedef, iki kontrol ailesi ve diğer kayıtların fiziksel ID karşılaştırması")
    rows = [evaluate(child, r) for r in panel]
    targets = [r for r in rows if r["sid"] in TARGETS]
    assert len(rows) == 44 and {r["sid"] for r in targets} == set(TARGETS)
    assert all(r["left"]["before"]["route"] == "BPE" for r in targets)
    controls = {}
    for name in CONTROLS:
        group = [r for r in rows if family(r) == name]
        controls[name] = dict(total=len(group), retained=sum(r["retained"] for r in group),
                              marked=sum(bool(r["evidence"]) for r in group),
                              score_changed=sum(r["left"]["before"]["score"] != r["left"]["after"]["score"] for r in group))
    assert [controls[k]["total"] for k in CONTROLS] == [4,6]
    others = [r for r in rows if r["sid"] not in TARGETS]
    opened = sum(r["opened"] and r["correct_accepted"] is True for r in targets)
    atomic_json(out / "decisions.json", rows)
    return dict(**gate, a2=child.gate.model_id, targets_opened_correct=opened, controls=controls,
                other_total=len(others), other_retained=sum(r["retained"] for r in others), folds=cal["folds"],
                panel_passed=opened == 3 and all(r["retained"] for r in others)
                and all(r["right"]["same"] for r in targets))
