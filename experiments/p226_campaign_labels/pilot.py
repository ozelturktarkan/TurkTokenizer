"""Refit the original sparse A3 objective with three changed labels in memory."""
from copy import copy
from functools import lru_cache
import json

from a23.runtime import BoundGate, checked_ranker
from candidates_p21 import encode_path, encodable
from confidence_p21 import Gate as BaseGate
from context_p21 import prepare_text, signature
from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p180_bulk_admission.run import records
from experiments.p185_plural_owner.model import tokenizer
from experiments.p198_input_lm.run import store_marker, verified
from experiments.p225_blind_paths.pilot import verify as verify_parent
from path_ranker_p21 import DIMENSIONS
from training_controls.architecture_p17.native_train import fit as fit_ranker, np, sparse
from training_controls.architecture_p21.gate_train import fit as fit_gate

from .material import BASE, NATIVE, OLD, P225, ROOT, cases, digest, label_copy, read, verify_package

GATE_PLAN = ROOT / "results_architecture_p25/document-plan.json"
CALIB = NATIVE.parent / "calib-aligned-units.jsonl.gz"
FIT_FILES = ("weights.npy", "fit.json", "label-edits.json")
OUTPUTS = ("run.json", *FIT_FILES, "fit-receipt.json", "gate.json", "decisions.json", "result.json", "SONUC.md")


def verify():
    verify_parent()
    return verify_package()


def train(out, starts, good, edits):
    matrix = sparse.load_npz(NATIVE / "matrix-split.npz")
    assert matrix.shape == (len(good), DIMENSIONS)
    authored = sparse.load_npz(OLD / "curriculum-train.npz")
    paired = sparse.load_npz(OLD / "paired-train.npz")
    with np.load(OLD / "curriculum-train-labels.npz", allow_pickle=False) as labels:
        weights, report = fit_ranker((matrix, starts, good), (authored, labels["starts"], labels["good"]),
                                     paired, {"context_ce":0.02, "paired":0.0},
                                     np.zeros(DIMENSIONS, dtype=np.float64), "P226-full")
    if not report["optimizer_success"]:
        raise ValueError(report["optimizer_message"])
    np.save(out / "weights.npy", weights, allow_pickle=False)
    atomic_json(out / "label-edits.json", edits)
    atomic_json(out / "fit.json", dict(report, examples=len(starts), changed_targets=len(edits)))


def updated_frequencies(edits):
    freq = read(NATIVE.parent / "full-frequencies.json")
    for e in edits:
        for table in (freq["words"][e["raw"]], freq["paths"]):
            assert table[e["old"]] >= 1
            table[e["old"]] -= 1
            table[e["new"]] = table.get(e["new"],0) + 1
    return freq


def with_weights(parent, out):
    child = copy(parent)
    child.scorer = copy(parent.scorer)
    child.scorer.base = copy(parent.scorer.base)
    child.scorer.base.ranker = copy(parent.scorer.base.ranker)
    w = np.load(out / "weights.npy", allow_pickle=False)
    assert w.shape == (DIMENSIONS,) and np.isfinite(w).all()
    child.scorer.base.ranker.weights = w
    child.scorer.model_id = ":".join(("P226",parent.scorer.model_id,digest(out / "weights.npy")))
    child.ranker = checked_ranker(child.scorer)
    child.gate = None  # Assigned only after calibrating this scorer.
    return child


class PilotGate(BaseGate):
    def __init__(self, cfg, frequencies):
        self.model, self.frequencies = cfg, frequencies

    def decide(self, raw, decision, search_complete, can_encode):
        result = super().decide(raw,decision,search_complete,can_encode)
        if result["risk_score"] is not None:
            result["reason"] = "P226_ACCEPT" if result["accepted"] else "P226_BPE"
        return result


def calibrate(child, edits, train_docs, panel, out, tick):
    plan = read(GATE_PLAN)
    fit_docs, cut_docs = set(plan["fit_documents"]), set(plan["threshold_documents"])
    assert not (fit_docs & cut_docs or (fit_docs | cut_docs) & train_docs or any(plan["overlap_signatures"].values()))
    reserved = {signature(prepare_text(c["text"])) for c in panel}
    cached_text = lru_cache(maxsize=128)(prepare_text)
    cached_sig = lru_cache(maxsize=128)(lambda t: signature(cached_text(t)))
    native_for = lru_cache(maxsize=1024)(child.analyzer.candidates)
    fit_rows, cut_rows = [], []
    seen_docs = set()
    for i,r in enumerate(records(CALIB),1):
        doc = r["document"]
        assert doc in fit_docs | cut_docs
        text, raw = r["text"], r["raw"]
        mark = cached_sig(text)
        assert mark == plan["context_by_id"][r["id"]]
        if mark in reserved:
            raise ValueError("P226 tanısı ve CALIB cümlesi çakışıyor")
        seen_docs.add(doc)
        ctx = cached_text(text)
        u = ctx.units[r["unit"]]
        assert (u.start,u.end,text[u.start:u.end]) == (r["start"],r["end"],raw)
        native = native_for(raw)
        d = child.ranker.choose(ctx.words(u),u.index,native["paths"],child.codec)
        r.update(decision=d, search_complete=native["search_complete"],
                 encodable=bool(d and encodable(d["path"],child.codec)),
                 correct=bool(d and r["gold_key"] == d["path"]["key"]))
        (fit_rows if doc in fit_docs else cut_rows).append(r)
        if i % 5000 == 0:
            tick(f"Yeni A3 ile CALIB {i} konum")
    assert seen_docs == fit_docs | cut_docs
    frequencies = updated_frequencies(edits)
    cfg = fit_gate(fit_rows, cut_rows, frequencies, "evidence", 0.001)
    cfg.update(scope="P226_PILOT", a1=child.a1_contract_id, a3=child.scorer.model_id,
               preparation=digest(BASE/"preparation.json"), calibration=digest(CALIB))
    atomic_json(out/"gate.json",cfg)
    # Use the existing P21 logistic decision interface with the pilot parameters.
    delegate = PilotGate(cfg,frequencies)
    child.gate = BoundGate(delegate, scorer_id=cfg["a3"], a1_contract_id=cfg["a1"],
                           model_id="P226-A2:"+digest(out/"gate.json"))
    return cfg


def inspect_case(runtime, case):
    text, raw = case["text"], case["raw"]
    ctx = prepare_text(text)
    u, = (u for u in ctx.units if text[u.start:u.end] == raw)
    words = ctx.words(u)
    native = runtime.analyzer.candidates(raw)
    assert native["search_complete"]
    paths = native["paths"]
    keys = tuple(sorted({p["key"] for p in paths}))
    s = runtime.scorer.score(tuple(words),u.index,keys)
    s.validate(len(keys))
    ranking = sorted((dict(key=k, local=s.local[j], context=s.context[j], total=s.total[j])
                      for j,k in enumerate(keys)), key=lambda a:(-a["total"],a["key"]))
    result = runtime.analyze_sentence(text)
    assert runtime.decode(result["input_ids"]) == text
    span, = (v for v in result["spans"] if (v["start"],v["end"]) == (u.start,u.end))
    selected = span["proposal"]["path"]
    ids = encode_path(selected,runtime.codec,raw)
    assert ranking[0]["key"] == selected["key"] and runtime.decode(ids) == raw
    assert any(p["key"] == case["gold"] and encodable(p,runtime.codec)
               and encode_path(p,runtime.codec,raw) == case["ids"] for p in paths)
    morph = span["route"] == "MORPH"
    assert not morph or span["input_ids"] == ids
    return dict(key=selected["key"], ids=ids, correct=(selected["key"] == case["gold"] and ids == case["ids"]),
                ranking=ranking, route=span["route"], emitted=span["input_ids"], reason=span["reason"],
                admission=span["admission"])


def execute(out, tick):
    prep = digest(BASE/"preparation.json")
    starts, good, edits, train_docs = label_copy()
    panel = cases(edits)
    marker = out / "fit-receipt.json"
    if marker.exists():
        verified(marker,prep,FIT_FILES)
    else:
        tick("Üç etiket değişikliğiyle tam A3 eğitimi")
        train(out,starts,good,edits)
        store_marker(marker,prep,[out/f for f in FIT_FILES])
    tick("P185 temel bileşenleri ve ayrı belge kümelerinde P226 A2")
    parent = tokenizer()
    assert dict(a1=parent.a1_contract_id,a3=parent.scorer.model_id,gate=parent.gate.model_id) == read(P225/"preparation.json")["p185_components"]
    child = with_weights(parent,out)
    cfg = calibrate(child,edits,train_docs,panel,out,tick)
    decisions = []
    for case in panel:
        tick(case["role"] + " / " + case["raw"])
        before,after = (inspect_case(m,case) for m in (parent,child))
        if case["role"] == "target":
            archived = case["archived"]
            assert (before["route"],before["emitted"]) == (archived["route"],archived["ids"])
            assert json.loads(before["key"]) == archived["key"]
        decisions.append(dict(case, P185=before,P226=after))
    atomic_json(out/"decisions.json",decisions)
    primary = [r for r in decisions if r["role"] != "train"]
    return dict(decisions=decisions, a1=child.a1_contract_id, a3=child.scorer.model_id, a2=child.gate.model_id,
                cut=cfg["threshold"], fit_documents=len(cfg["fit_documents"]),
                threshold_documents=len(cfg["threshold_documents"]),
                a3_targets_correct=sum(r["P226"]["correct"] for r in primary),
                a3_goal=all(r["P226"]["correct"] for r in primary))
