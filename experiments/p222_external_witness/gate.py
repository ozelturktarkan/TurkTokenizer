"""One new observation per verified external document. All changes live in a gate copy."""
import math
from collections import ChainMap, defaultdict

from experiments.p180_bulk_admission.model import evidence_keys
from experiments.p180_bulk_admission.run import P21, P25, eligible, read, records, sig
from experiments.p208_context_signals.lexicon import fingerprint
from experiments.p221_surname_reference.gate import corrected_gate


def keys(raw, path):
    return evidence_keys(raw, {"path": {"key": path}, "candidate_paths": 1})[:2]


def votes_by_document(requested, frozen_tables, prior):
    votes = defaultdict(lambda: defaultdict(list))
    external = set(read(P25 / "document-plan.json")["context_by_id"].values())
    for row in records(P21 / "inner-aligned-units.jsonl.gz"):
        if not eligible(row) or not row["source_label_resolved"] or row["source_alignment"] != "EXACT_WORD":
            continue
        relevant = requested.intersection(evidence_keys(row["raw"], row["decision"])[:2])
        if relevant and sig(row["text"]) not in external:
            for k in relevant:
                votes[k][row["document"]].append((bool(row["correct"]), fingerprint(row["text"])))
    for i, table in enumerate(frozen_tables[:2]):
        for k in requested.intersection(table):
            if not math.isclose(value(votes[k], prior), table[k], abs_tol=1e-10):
                raise ValueError(f"P180 tablo {i+1} özgün değeri uyuşmuyor: {k}")
    return votes


def value(by_doc, prior, excluded=None, marks=frozenset(), extra=False):
    fractions = []
    for doc, rows in by_doc.items():
        if doc != excluded:
            observations = [ok for ok, mark in rows if mark not in marks]
            if observations:
                fractions.append(sum(observations) / len(observations))
    if extra:
        fractions.append(1.)
    if not fractions:
        return 0.
    rate = (sum(fractions) + 6 * prior) / (len(fractions) + 6)
    return math.log(rate / (1-rate)) - math.log(prior / (1-prior))


def add_frequency(frequencies, raw, path):
    # An external observation is an addition. It cannot relabel a target-document token.
    word = frequencies["words"].get(raw, {}).copy()
    word[path] = word.get(path, 0) + 1
    paths = {path: frequencies["paths"].get(path, 0) + 1}
    return dict(frequencies, words=ChainMap({raw: word}, frequencies["words"]),
                paths=ChainMap(paths, frequencies["paths"]))


def variant(bound, donor, doc, marks, votes, prior, extra, prep):
    raw, path = donor["raw"], donor["key"]
    gate = corrected_gate(bound, {}, f"P222:{prep}:{doc}:{raw}:{int(extra)}")
    parent = gate.delegate.parent.parent.parent
    tables = list(parent.model["tables"])
    if extra:
        parent.base.frequencies = add_frequency(parent.base.frequencies, raw, path)
    terms = []
    for i,k in enumerate(keys(raw, path)):
        original = tables[i].get(k, 0.)
        updated = value(votes[k], prior, doc, marks, extra)
        tables[i] = ChainMap({k: updated}, tables[i])
        terms.append({"original": original, "updated": updated, "weight": parent.model["weights"][i]})
    parent.model = dict(parent.model, tables=tables)
    return gate, parent, terms
