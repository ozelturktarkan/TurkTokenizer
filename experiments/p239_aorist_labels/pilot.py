"""Full sparse A3 refit on the pilot label overlay, then document-separated A2 calibration."""
from copy import copy
from functools import lru_cache

from a23.runtime import BoundGate, checked_ranker
from candidates_p21 import encodable
from confidence_p21 import Gate
from context_p21 import prepare_text, signature
from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p185_plural_owner.model import tokenizer
from experiments.p185_plural_owner.run import OUTPUTS as P185_OUTPUTS, verify as verify_p185
from experiments.p198_input_lm.data import P185, read, records
from experiments.p198_input_lm.run import store_marker, verified
from experiments.p226_campaign_labels.material import NATIVE, OLD
from experiments.p226_campaign_labels.pilot import CALIB, GATE_PLAN, inspect_case, updated_frequencies
from path_ranker_p21 import DIMENSIONS
from stable_p21 import ROOT, digest, verify_lock
from training_controls.architecture_p17.native_train import fit as fit_ranker, np, sparse
from training_controls.architecture_p21.gate_train import fit as fit_gate

from .material import AUDIT, BASE, label_copy, panel

FIT_FILES = ("weights.npy", "label-edits.json", "fit.json")
OUTPUTS = ("run.json", *FIT_FILES, "fit-receipt.json", "gate.json", "decisions.json", "result.json", "SONUC.md")


def verify():
    manifest = BASE / "preparation.json"
    for name, sha in read(manifest)["inputs"].items():
        if digest(ROOT / name) != sha:
            raise ValueError("P239 girdi değişti: " + name)
    verify_lock()
    verified(P185 / "receipt.json", verify_p185(), P185_OUTPUTS)
    return digest(manifest)


def train(out, starts, good, edits):
    matrix = sparse.load_npz(NATIVE / "matrix-split.npz")
    assert matrix.shape == (len(good), DIMENSIONS)
    authored = sparse.load_npz(OLD / "curriculum-train.npz")
    paired = sparse.load_npz(OLD / "paired-train.npz")
    with np.load(OLD / "curriculum-train-labels.npz", allow_pickle=False) as labels:
        weights, fit = fit_ranker((matrix, starts, good), (authored, labels["starts"], labels["good"]),
                                  paired, {"context_ce": 0.02, "paired": 0.0}, np.zeros(DIMENSIONS), "P239-full")
    if not fit["optimizer_success"]:
        raise ValueError(fit["optimizer_message"])
    np.save(out / "weights.npy", weights, allow_pickle=False)
    atomic_json(out / "label-edits.json", edits)
    atomic_json(out / "fit.json", dict(fit, examples=len(starts), changed=len(edits)))


def refitted(parent, out):
    child = copy(parent)
    child.scorer = copy(parent.scorer)
    child.scorer.base = copy(parent.scorer.base)
    child.scorer.base.ranker = copy(parent.scorer.base.ranker)
    weights = np.load(out / "weights.npy", allow_pickle=False)
    assert weights.shape == (DIMENSIONS,) and np.isfinite(weights).all()
    child.scorer.base.ranker.weights = weights
    child.scorer.model_id = ":".join(("P239", parent.scorer.model_id, digest(out / "weights.npy")))
    child.ranker = checked_ranker(child.scorer)
    child.gate = None
    return child


class RefittedGate(Gate):
    def __init__(self, model, frequencies):
        self.model = model
        self.frequencies = frequencies


def calibrate(child, edits, train_docs, cases, out, tick):
    plan = read(GATE_PLAN)
    fit_docs, cut_docs = set(plan["fit_documents"]), set(plan["threshold_documents"])
    docs = fit_docs | cut_docs
    assert (len(fit_docs), len(cut_docs)) == (24, 17)
    assert not (fit_docs & cut_docs or docs & train_docs or any(plan["overlap_signatures"].values()))
    reserved = {c["context_signature"] for c in cases}
    contexts = lru_cache(128)(prepare_text)
    signatures = lru_cache(128)(lambda text: signature(contexts(text)))
    candidates = lru_cache(1024)(child.analyzer.candidates)
    fit_rows, cut_rows = [], []
    for i, row in enumerate(records(CALIB), 1):
        doc, raw, text = row["document"], row["raw"], row["text"]
        assert doc in docs and signatures(text) == plan["context_by_id"][row["id"]]
        assert signatures(text) not in reserved
        ctx = contexts(text)
        u = ctx.units[row["unit"]]
        assert (u.start, u.end, text[u.start:u.end]) == (row["start"], row["end"], raw)
        native = candidates(raw)
        d = child.ranker.choose(ctx.words(u), u.index, native["paths"], child.codec)
        row.update(decision=d, search_complete=native["search_complete"],
                   encodable=bool(d and encodable(d["path"], child.codec)),
                   correct=bool(d and d["path"]["key"] == row["gold_key"]))
        (fit_rows if doc in fit_docs else cut_rows).append(row)
        if i % 5000 == 0:
            tick(f"Yeni A3 ile CALIB · {i} konum")
    frequencies = updated_frequencies(edits)
    model = fit_gate(fit_rows, cut_rows, frequencies, "evidence", 0.001)
    assert set(model["fit_documents"]) == fit_docs and set(model["threshold_documents"]) == cut_docs
    model.update(scope="P239_PILOT", a1=child.a1_contract_id, a3=child.scorer.model_id,
                 preparation=digest(BASE / "preparation.json"), edits=digest(out / "label-edits.json"))
    atomic_json(out / "gate.json", model)
    child.gate = BoundGate(RefittedGate(model, frequencies), scorer_id=model["a3"], a1_contract_id=model["a1"],
                           model_id="P239-A2:" + digest(out / "gate.json"))
    return model


def accepted_verb(case, arm):
    return arm["correct"] and arm["route"] == "MORPH" and arm["emitted"] == case["ids"]


def execute(out, tick):
    tick("Özgün TRAIN konumları ve beş etiketin matris kopyası")
    cases = panel()
    starts, good, edits, docs = label_copy(cases)
    parent = tokenizer()
    assert read(AUDIT)["components"] == dict(a1=parent.a1_contract_id, a3=parent.scorer.model_id, gate=parent.gate.model_id)
    baselines = {}
    for c in cases:
        before = inspect_case(parent, c)
        assert before["key"] == c["old"] and before["route"] == "MORPH"
        assert before["emitted"] == before["ids"] == c["p185_ids"]
        baselines[c["sid"]] = before
    prep = digest(BASE / "preparation.json")
    receipt = out / "fit-receipt.json"
    if receipt.exists():
        verified(receipt, prep, FIT_FILES)
        assert read(out / "label-edits.json") == edits
        tick("Tamamlanmış A3 eğitim makbuzu doğrulandı")
    else:
        tick("Beş TRAIN düzeltmesiyle CPU üzerinde tam A3 eğitimi")
        train(out, starts, good, edits)
        store_marker(receipt, prep, [out / f for f in FIT_FILES])
    child = refitted(parent, out)
    tick("Yeni A3 için A2 öğrenme ve ayrı belgelerde eşik seçimi")
    gate = calibrate(child, edits, docs, cases, out, tick)
    rows = []
    for c in cases:
        before = baselines[c["sid"]]
        after = inspect_case(child, c)
        rows.append(dict(c, P185=before, P239=after, accepted_verb=accepted_verb(c, after)))
    atomic_json(out / "decisions.json", rows)
    targets = [r for r in rows if r["role"] == "target"]
    control, = (r for r in rows if r["role"] == "control")
    selected = sum(r["P239"]["correct"] for r in targets)
    accepted = sum(r["accepted_verb"] for r in targets)
    preserved = control["accepted_verb"] and control["P239"]["emitted"] == control["P185"]["emitted"]
    return dict(targets_selected=selected, targets_accepted=accepted, control_preserved=preserved,
                pilot_passed=selected == accepted == 2 and preserved, a1=child.a1_contract_id,
                a3=child.scorer.model_id, a2=child.gate.model_id, threshold=gate["threshold"],
                fit_docs=len(gate["fit_documents"]), cut_docs=len(gate["threshold_documents"]))
