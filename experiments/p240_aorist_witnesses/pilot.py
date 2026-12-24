"""Measure the new A3/A2 pair against the six archived P239 decisions."""
from functools import lru_cache

from a23.runtime import BoundGate
from candidates_p21 import encodable
from context_p21 import prepare_text, signature
from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p185_plural_owner.model import tokenizer
from experiments.p198_input_lm.data import content_key, read, records
from experiments.p198_input_lm.run import store_marker, verified
from experiments.p226_campaign_labels.material import NATIVE, OLD
from experiments.p226_campaign_labels.pilot import CALIB, GATE_PLAN, inspect_case
from experiments.p239_aorist_labels import pilot as previous
from path_ranker_p21 import DIMENSIONS
from stable_p21 import ROOT, digest
from training_controls.architecture_p17.native_train import fit as fit_ranker, np, sparse
from training_controls.architecture_p21.gate_train import fit as fit_gate

from .material import BASE, CONTROL, PARENT, REVIEW, TARGETS, external_rows, frequencies, labels, witness_matrix

FIT_FILES = ("weights.npy", "fit.json", "label-edits.json", "witnesses.json")
OUTPUTS = ("run.json", *FIT_FILES, "fit-receipt.json", "gate.json", "decisions.json", "result.json", "SONUC.md")


def verify():
    prep = BASE / "preparation.json"
    for name, sha in read(prep)["inputs"].items():
        if digest(ROOT / name) != sha:
            raise ValueError("P240 girdi özeti uyuşmuyor: " + name)
    verified(PARENT / "receipt.json", previous.verify(), previous.OUTPUTS)
    assert read(REVIEW)["source_decisions_sha256"] == digest(PARENT / "decisions.json")
    return digest(prep)


def train(out, starts, good, edits, witnesses, extra):
    matrix = sparse.load_npz(NATIVE / "matrix-split.npz")
    assert matrix.shape == (len(good), DIMENSIONS)
    x, extra_starts, extra_good = extra
    all_starts = np.concatenate((starts, len(good) + extra_starts))
    all_good = np.concatenate((good, extra_good))
    matrix = sparse.vstack((matrix, x), format="csr")
    authored = sparse.load_npz(OLD / "curriculum-train.npz")
    paired = sparse.load_npz(OLD / "paired-train.npz")
    with np.load(OLD / "curriculum-train-labels.npz", allow_pickle=False) as lab:
        weights, fit = fit_ranker((matrix, all_starts, all_good), (authored, lab["starts"], lab["good"]),
                                  paired, {"context_ce": 0.02, "paired": 0.0}, np.zeros(DIMENSIONS), "P240-full")
    if not fit["optimizer_success"]:
        raise ValueError(fit["optimizer_message"])
    np.save(out / "weights.npy", weights, allow_pickle=False)
    atomic_json(out / "fit.json", dict(fit, original_examples=len(starts), examples=len(all_starts),
                                      inherited_edits=5, new_edits=3, extra_examples=len(extra_starts)))
    atomic_json(out / "label-edits.json", edits)
    atomic_json(out / "witnesses.json", witnesses)


def calibrate(child, freq, docs, reserved, out, tick):
    plan = read(GATE_PLAN)
    fit_docs, cut_docs = set(plan["fit_documents"]), set(plan["threshold_documents"])
    assert (len(fit_docs), len(cut_docs)) == (24, 17) and not fit_docs & cut_docs
    assert not (fit_docs | cut_docs) & docs and not any(plan["overlap_signatures"].values())
    contexts = lru_cache(128)(prepare_text)

    @lru_cache(128)
    def verified_context(text):
        assert content_key(text) not in reserved
        return signature(contexts(text))

    candidates = lru_cache(1024)(child.analyzer.candidates)
    fit_rows, cut_rows = [], []
    for i, r in enumerate(records(CALIB), 1):
        doc, text, raw = r["document"], r["text"], r["raw"]
        assert doc in fit_docs | cut_docs and verified_context(text) == plan["context_by_id"][r["id"]]
        ctx = contexts(text)
        u = ctx.units[r["unit"]]
        assert (u.start, u.end, text[u.start:u.end]) == (r["start"], r["end"], raw)
        native = candidates(raw)
        d = child.ranker.choose(ctx.words(u), u.index, native["paths"], child.codec)
        r.update(decision=d, search_complete=native["search_complete"],
                 encodable=bool(d and encodable(d["path"], child.codec)),
                 correct=bool(d and d["path"]["key"] == r["gold_key"]))
        (fit_rows if doc in fit_docs else cut_rows).append(r)
        if i % 5000 == 0:
            tick(f"P240 A3 ile CALIB · {i} konum")
    gate = fit_gate(fit_rows, cut_rows, freq, "evidence", 0.001)
    assert set(gate["fit_documents"]) == fit_docs and set(gate["threshold_documents"]) == cut_docs
    gate.update(scope="P240_PILOT", a1=child.a1_contract_id, a3=child.scorer.model_id,
                preparation=digest(BASE / "preparation.json"), edits=digest(out / "label-edits.json"),
                witnesses=digest(out / "witnesses.json"))
    atomic_json(out / "gate.json", gate)
    child.gate = BoundGate(previous.RefittedGate(gate, freq), scorer_id=gate["a3"], a1_contract_id=gate["a1"],
                           model_id="P240-A2:" + digest(out / "gate.json"))
    return gate


def assessment(rows):
    by_id = {r["sid"]: r for r in rows}
    assert len(rows) == len(by_id) == 6
    targets = [by_id[s] for s in TARGETS]
    control = by_id[CONTROL]
    assert all(r["P239"]["correct"] and r["P239"]["route"] == "BPE" for r in targets)
    accepted = [r for r in rows if previous.accepted_verb(r, r["P239"])]
    assert len(accepted) == 4 and control in accepted
    preserved = (previous.accepted_verb(control, control["P240"]) and
                 control["P240"]["emitted"] == control["P239"]["emitted"] == control["P185"]["emitted"])
    a3 = sum(r["P240"]["correct"] for r in targets)
    a2 = sum(previous.accepted_verb(r, r["P240"]) for r in targets)
    return dict(targets_selected=a3, targets_accepted=a2, control_preserved=preserved,
                earlier_accepts_kept=sum(previous.accepted_verb(r, r["P240"]) for r in accepted),
                pilot_passed=a3 == a2 == 2 and preserved)


def execute(out, tick):
    prep = digest(BASE / "preparation.json")
    review = read(REVIEW)
    cases = read(PARENT / "decisions.json")
    tick("P239 paneli, üç yeni etiket ve iki dış TRAIN tanığı")
    witnesses = external_rows(review)
    starts, good, edits, docs = labels(review, witnesses)
    freq, counts = frequencies(edits, witnesses)
    new_sentences = {e["sentence"] for e in edits[5:]}
    protected = cases + witnesses + [c for c in review["train_reference_review"] if c["sentence"] in new_sentences]
    reserved = {content_key(c["text"]) for c in protected}
    plan = read(GATE_PLAN)
    assert {signature(prepare_text(c["text"])) for c in protected}.isdisjoint(plan["context_by_id"].values())
    parent = tokenizer()
    assert dict(a1=parent.a1_contract_id, a3=parent.scorer.model_id, gate=parent.gate.model_id) == read(previous.AUDIT)["components"]
    extra = witness_matrix(witnesses, parent.analyzer, parent.codec)
    receipt = out / "fit-receipt.json"
    if receipt.exists():
        verified(receipt, prep, FIT_FILES)
        assert read(out / "label-edits.json") == edits and read(out / "witnesses.json") == witnesses
        tick("Tamamlanmış P240 A3 eğitimi doğrulandı")
    else:
        tick("P240 A3 · iki ek TRAIN konumu ile tam eğitim")
        train(out, starts, good, edits, witnesses, extra)
        store_marker(receipt, prep, [out / f for f in FIT_FILES])
    child = previous.refitted(parent, out)
    child.scorer.model_id = ":".join(("P240", parent.scorer.model_id, digest(out / "weights.npy")))
    tick("P240 A3 için A2 öğrenimi ve ayrı belgelerde eşik seçimi")
    gate = calibrate(child, freq, docs | {w["document"] for w in witnesses}, reserved, out, tick)
    rows = []
    for case in cases:
        row = {k: case[k] for k in ("sid", "doc", "raw", "text", "phrase", "gold", "ids", "P185", "P239")}
        row["P240"] = inspect_case(child, case)
        rows.append(row)
    atomic_json(out / "decisions.json", rows)
    return dict(assessment(rows), a1=child.a1_contract_id, a3=child.scorer.model_id, a2=child.gate.model_id,
                threshold=gate["threshold"], previous_threshold=read(PARENT / "gate.json")["threshold"],
                frequencies=counts, fit_documents=len(gate["fit_documents"]), threshold_documents=len(gate["threshold_documents"]))
