import json
import math

from candidates_p21 import encode_path
from context_p21 import prepare_text
from experiments.p180_bulk_admission.model import BASE as P180
from experiments.p181_path_support.combined import FIELD
from experiments.p185_plural_owner.model import tokenizer
from experiments.p198_input_lm.data import read
from experiments.p208_context_signals.lexicon import NAMES, NON_PERSON, lower, fingerprint
from experiments.p221_surname_reference.gate import person_context
from experiments.p221_surname_reference.pilot import describe
from experiments.p222_external_witness.gate import add_frequency, keys, variant, votes_by_document
from experiments.p222_external_witness.pilot import inspect_donor
from pipeline_p21 import emit, propose
from stable_p21 import digest
from .material import BASE, P221, PARENT, load_material, verify

OUTPUTS = ("run.json", "witnesses.json", "decisions.jsonl", "result.json", "SONUC.md")


def build_gate(bound, donors, doc, marks, votes, prior, identity):
    # Each external document contributes one successful proposal and one frequency observation.
    first = donors[0]
    local = {k:dict(votes[k]) for k in keys(first["raw"], first["key"])}
    for w in donors:
        for table in local.values():
            if w["document"] in table:
                raise ValueError("A2 tablosunda yinelenen belge: " + w["document"])
            table[w["document"]] = [(True, fingerprint(w["text"]))]
    gate, parent, terms = variant(bound, first, doc, marks, local, prior, False, identity)
    for w in donors:
        parent.base.frequencies = add_frequency(parent.base.frequencies, w["raw"], w["key"])
    return gate, parent, terms


def emitted(plan, proposals, index, gate, codec):
    # The report concerns one span. It retains the proposal computed in the complete sentence.
    _, spans = emit(plan, {index: proposals[index]}, gate, codec)
    span = spans[index]
    decision = describe(span["admission"], span["input_ids"])
    return dict(decision, route=span["route"])


def inspect_target(rt, r, donors, archived, doc_marks, votes, prior, identity, given, expected_id):
    raw = r["raw"]
    plan = prepare_text(r["text"])
    index, = [i for i,u in enumerate(plan.units) if (u.start, u.end) == (r["start"], r["end"])]
    proposals = propose(plan, rt.ranker, rt.analyzer, rt.codec)
    p = proposals[index]
    d = p["decision"]
    physical = encode_path(d["path"], rt.codec, raw) if p["encodable"] else []
    baseline = emitted(plan, proposals, index, rt.gate, rt.codec)
    person, cue = person_context(r["text"], r["start"], r["end"], given)
    if archived:
        expected = archived["arms"]["baseline"]
        if (any(baseline[k] != v for k,v in expected.items()) or physical != archived["selected_ids"]
                or (person, cue) != (archived["person"], archived["cue"])):
            raise ValueError("P222 temel ID, karar veya kişi bağı farklı: " + r["sentence"])
    eligible = bool(donors and baseline["reason"] == "P180_BPE" and p["search_complete"]
                    and len(p["candidate_keys"]) == 1 and p["encodable"] and p["boundary"]["allowed"]
                    and physical == [expected_id] and d["path"]["key"] == donors[0]["key"])
    arms = []
    for n in (1, 2, 3):
        batch = donors[:n]
        supported = eligible and len(batch) == n and all(w["usable"] for w in batch)
        unguarded = baseline
        score, crossed, terms = None, False, []
        if supported:
            gate, parent, terms = build_gate(rt.gate, batch, r["document"], doc_marks, votes, prior, identity + f"/{n}")
            old, can, _, _ = d[FIELD]
            first = parent.decide(raw, old, p["search_complete"], can)
            score, crossed = first["risk_score"], first["accepted"]
            unguarded = emitted(plan, proposals, index, gate, rt.codec)
        final = unguarded if person else baseline
        arms.append(dict(documents=n, supported=supported, first_score=score, crossed=crossed, terms=terms,
                         unguarded=unguarded, final=final))
    if archived and r["cohort"] == "person":
        one = archived["stages"]["external"]["score"]
        if (arms[0]["first_score"] is None or not math.isclose(arms[0]["first_score"], one, abs_tol=1e-10)
                or any(arms[0]["final"][k] != v for k,v in archived["arms"]["person"].items())):
            raise ValueError("P222 tek tanıklı kol yeniden üretilemedi: " + r["sentence"])
    return dict(raw=raw, cohort=r["cohort"], document=r["document"], sentence=r["sentence"], text=r["text"],
                start=r["start"], end=r["end"], person=person, cue=cue, selected_ids=physical,
                expected_id=expected_id, witness_documents=[w["document"] for w in donors], baseline=baseline, arms=arms)


def same_bpe(old, final):
    return old["route"] == final["route"] == "BPE" and not final["accepted"] and old["ids"] == final["ids"]


def summarize(rows):
    targets = [r for r in rows if r["cohort"] == "person"]
    places = [r for r in rows if r["cohort"] == "place_org"]
    org, = [r for r in rows if r["cohort"] == "organization"]
    arms = []
    for i in range(3):
        correct = sum(r["arms"][i]["final"]["accepted"] and r["arms"][i]["final"]["route"] == "MORPH"
                      and r["arms"][i]["final"]["ids"] == [r["expected_id"]] for r in targets)
        arms.append(dict(documents=i+1, crossed=sum(r["arms"][i]["crossed"] for r in targets), correct=correct,
                         organization_bpe=same_bpe(org["baseline"], org["arms"][i]["final"]),
                         organization_unguarded=org["arms"][i]["unguarded"]["route"],
                         places_bpe=sum(same_bpe(r["baseline"], r["arms"][i]["final"]) for r in places)))
    last = arms[-1]
    return dict(arms=arms, targets=len(targets), places=len(places), matching_places=sum(bool(r["witness_documents"]) for r in places),
                passed=last["correct"] == len(targets) == 9 and last["organization_bpe"] and last["places_bpe"] == len(places) == 33)


def execute(out, tick):
    tick("TRAIN belgeleri, hedefler ve içerik örtüşmesi")
    material, cases, archived, marks = load_material()
    expected_ids = read(P221 / "expected_ids.json")
    rt = tokenizer()
    identity = digest(BASE / "preparation.json")
    parent = rt.gate.delegate.parent.parent.parent
    threshold = parent.model["threshold"]
    components = dict(a1=rt.a1_contract_id, a3=rt.scorer.model_id, gate=rt.gate.model_id)
    previous = read(PARENT / "result.json")
    if components != previous["baseline"] or threshold != previous["threshold"]:
        raise ValueError("P185 kimliği veya eşiği farklı")
    tick("27 dış tanıkta fiziksel yol ve ID denetimi")
    witnesses = {raw:[inspect_donor(rt, w, expected_ids[raw]) for w in sorted(items, key=lambda w:w["order"])]
                 for raw,items in material.items()}
    (out / "witnesses.json").write_text(json.dumps(witnesses, ensure_ascii=False, indent=2), encoding="utf8")
    requested = {k for raw,ws in witnesses.items() for k in keys(raw, ws[0]["key"])}
    prior = read(P180 / "results/result.json")["train"]["base_agreement"]
    votes = votes_by_document(requested, parent.model["tables"], prior)
    given = {lower(s.split()[0]) for s in NAMES.read_text(encoding="utf8").splitlines() if s.strip()} - NON_PERSON
    rows = []
    with (out / "decisions.jsonl").open("w", encoding="utf8") as stream:
        for i,r in enumerate(cases, 1):
            if i == 1 or i % 10 == 0:
                tick(f"Hedef ve kontroller {i}/{len(cases)}")
            reference = None if r["cohort"] == "organization" else archived[r["line"]]
            row = inspect_target(rt, r, witnesses.get(r["raw"], []), reference,
                                 marks[r["document"]], votes, prior, identity, given, expected_ids.get(r["raw"]))
            rows.append(row)
            print(json.dumps(row, ensure_ascii=False), file=stream, flush=True)
    return dict(baseline=components, threshold=threshold, usable_witnesses=sum(w["usable"] for ws in witnesses.values() for w in ws),
                **summarize(rows), rows=rows)
