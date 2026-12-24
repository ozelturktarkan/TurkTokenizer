import json
from collections import defaultdict
from itertools import groupby

from candidates_p21 import encodable, encode_path
from experiments.p180_bulk_admission.run import BASE as P180
from experiments.p181_path_support.combined import FIELD
from experiments.p185_plural_owner.model import tokenizer
from experiments.p198_input_lm.data import read
from experiments.p198_input_lm.run import verified
from experiments.p208_context_signals.lexicon import NAMES, NON_PERSON, lower, fingerprint
from experiments.p221_surname_reference.gate import evaluate_arm, person_context
from experiments.p221_surname_reference import pilot as p221
from morphology_p21 import make_path
from stable_p21 import ROOT, digest, verify_lock
from .gate import keys, variant, votes_by_document
from .sources import BASE, P221, PANEL, donors, panel

OUTPUTS = ("run.json", "decisions.jsonl", "witnesses.json", "result.json", "SONUC.md")


def verify():
    prep = BASE / "preparation.json"
    for name, expected in read(prep)["inputs"].items():
        if digest(ROOT / name) != expected:
            raise ValueError("P222 girdisi değişti: " + name)
    verify_lock()
    verified(PANEL / "receipt.json", p221.verify(), p221.OUTPUTS)
    return digest(prep)


def inspect_donor(runtime, w, expected_id):
    sentence = runtime.analyze_sentence(w["text"])
    span = next((s for s in sentence["spans"] if (s["start"],s["end"]) == (w["start"],w["end"])), None)
    d = span["proposal"] if span else None
    old = d[FIELD][0] if d else None
    key = make_path(w["raw"], "PROPN", [], "PROPN")["key"]
    native = runtime.analyzer.candidates(w["raw"])
    ids = encode_path(d["path"], runtime.codec, w["raw"]) if d and encodable(d["path"], runtime.codec) else []
    usable = bool(span and span["raw"] == w["raw"] and native["search_complete"] and len(native["paths"]) == 1
                  and old and old["path"]["key"] == key == d["path"]["key"] and ids == [expected_id])
    return dict(w, key=key, usable=usable, ids=ids, selected_key=d["path"]["key"] if d else None)


def execute(out, tick):
    rows, target_lines = panel()
    prep = digest(BASE / "preparation.json")
    tick("Dış TRAIN belgeleri, özgün cümleler ve örtüşme denetimi")
    external = donors(rows)
    tick("P185 kaynak ve hedef yollarının fiziksel ID denetimi")
    runtime = tokenizer()
    baseline = dict(a1=runtime.a1_contract_id, a3=runtime.scorer.model_id, gate=runtime.gate.model_id)
    if baseline != read(PANEL / "result.json")["baseline"]:
        raise ValueError("P185 bileşen kimlikleri değişti")
    ids = read(P221 / "expected_ids.json")
    witnesses = {w["raw"]: inspect_donor(runtime, w, ids[w["raw"]]) for w in external}
    (out / "witnesses.json").write_text(json.dumps(witnesses, ensure_ascii=False, indent=2), encoding="utf8")
    parent = runtime.gate.delegate.parent.parent.parent
    threshold = parent.model["threshold"]
    prior = read(P180 / "results/result.json")["train"]["base_agreement"]
    tick("İki P180 tablosunun kayıtlı belge oyları")
    requested = {k for w in witnesses.values() for k in keys(w["raw"], w["key"])}
    votes = votes_by_document(requested, parent.model["tables"], prior)
    given = {lower(s.split()[0]) for s in NAMES.read_text(encoding="utf8").splitlines() if s.strip()} - NON_PERSON
    marks = defaultdict(set)
    for r in rows:
        marks[r["document"]].add(fingerprint(r["text"]))
    results = []
    with (out / "decisions.jsonl").open("w", encoding="utf8") as stream:
        for doc, members in groupby(sorted(rows, key=lambda r:(r["document"],r["line"])), key=lambda r:r["document"]):
            tick("TRAIN belgesi " + doc)
            for sid, group in groupby(members, key=lambda r:r["sentence"]):
                batch = list(group)
                spans = {(s["start"],s["end"]):s for s in runtime.analyze_sentence(batch[0]["text"])["spans"]}
                for r in batch:
                    raw = r["raw"]
                    span = spans[r["start"],r["end"]]
                    old = span["admission"] or dict(accepted=False, reason=span["reason"])
                    base = p221.describe(old, span["input_ids"])
                    d = span["proposal"]
                    path = d["path"] if d else None
                    physical = encode_path(path, runtime.codec, raw) if path and encodable(path, runtime.codec) else []
                    if (base != r["arms"]["baseline"] or span["raw"] != raw or physical != r["selected_ids"]
                            or (path["key"] if path else None) != r["selected_key"]):
                        raise ValueError(f"P221 temel kararı veya fiziksel yolu farklı: {sid}/{r['line']}")
                    person, cue = person_context(r["text"], r["start"], r["end"], given)
                    if (person, cue) != (r["person"], r["cue"]):
                        raise ValueError("P221 kişi bağı farklı")
                    w = witnesses.get(raw)
                    eligible = bool(w and w["usable"] and old["reason"] == "P180_BPE" and r["complete"]
                                    and r["unique"] and physical == [ids[raw]] and path["key"] == w["key"])
                    arms = {"baseline": base, "without_external": base, "external": base, "person": base}
                    stage = {}
                    if eligible:
                        for arm, extra in (("without_external", False), ("external", True)):
                            gate, first_gate, terms = variant(runtime.gate, w, doc, marks[doc], votes, prior, extra, prep)
                            original, can, _, _ = d[FIELD]
                            first = first_gate.decide(raw, original, r["complete"], can)
                            admission = evaluate_arm(gate, raw, d, old, physical, r["unique"], r["complete"], True)
                            arms[arm] = p221.describe(admission, physical if admission["accepted"] else span["input_ids"])
                            stage[arm] = {"score": first["risk_score"], "threshold": first["threshold"],
                                          "crossed": first["accepted"], "terms": terms}
                        if person:
                            arms["person"] = arms["external"]
                    result = dict(line=r["line"], sentence=sid, document=doc, raw=raw, text=r["text"],
                                  group=r["group"], target=r["line"] in target_lines, person=person, cue=cue,
                                  witness=w["document"] if w else None, eligible=eligible, stages=stage,
                                  selected_ids=physical, arms=arms)
                    print(json.dumps(result, ensure_ascii=False), file=stream)
                    results.append(result)
    return summarize(results, baseline, threshold, witnesses)


def summarize(rows, baseline, threshold, witnesses):
    targets = [r for r in rows if r["target"]]
    places = [r for r in rows if r["group"] == "place_org"]
    controls = [r for r in rows if r["group"] != "target"]
    return dict(baseline=baseline, threshold=threshold, total=len(rows), targets=targets,
                usable_witnesses=sum(w["usable"] for w in witnesses.values()),
                eligible=sum(r["eligible"] for r in targets),
                crossed=sum(r["person"] and r["stages"].get("external", {}).get("crossed", False) for r in targets),
                accepted=sum(r["arms"]["person"]["accepted"] for r in targets),
                gained=sum(r["arms"]["person"]["accepted"] and not r["arms"]["without_external"]["accepted"]
                           for r in targets),
                places=places, matching_places=sum(r["witness"] is not None for r in places),
                places_bpe=sum(not r["arms"]["person"]["accepted"] and r["arms"]["person"]["ids"] == r["arms"]["baseline"]["ids"]
                                              and r["arms"]["baseline"]["reason"] == "P180_BPE" for r in places),
                unguarded_places=sum(r["arms"]["external"]["accepted"] for r in places),
                controls=len(controls), protected=sum(r["arms"]["person"] == r["arms"]["baseline"] for r in controls))
