"""Frozen P222 targets, verified source excerpts and one matched organization control."""
import json
from collections import defaultdict
from pathlib import Path

from experiments.p177_document_train.sources import MAT
from experiments.p180_bulk_admission.run import sig
from experiments.p198_input_lm.data import DEV_PLAN, TRAIN, read, records
from experiments.p198_input_lm.run import verified
from experiments.p208_context_signals.lexicon import fingerprint
from experiments.p222_external_witness import pilot as p222
from experiments.p222_external_witness.sources import PANEL, P221
from stable_p21 import ROOT, digest

BASE = Path(__file__).resolve().parent
PARENT = p222.BASE / "runs/20261209T194628174117Z"


def verify():
    prep = BASE / "preparation.json"
    for name, expected in read(prep)["inputs"].items():
        if digest(ROOT / name) != expected:
            raise ValueError("P223 girdisi değişti: " + name)
    verified(PARENT / "receipt.json", p222.verify(), p222.OUTPUTS)
    return digest(prep)


def distinct(witnesses, target_doc, excluded_marks):
    docs = {w["document"] for w in witnesses}
    marks = {fingerprint(w["text"]) for w in witnesses}
    return (len(docs) == len(marks) == len(witnesses)
            and target_doc not in docs and marks.isdisjoint(excluded_marks))


def load_material():
    fixed = read(BASE / "preparation.json")["targets"]
    original = read(PARENT / "witnesses.json")
    previous = read(PARENT / "result.json")
    archived = {r["line"]:r for r in previous["targets"] + previous["places"]}
    with (PANEL / "decisions.jsonl").open(encoding="utf8") as f:
        panel = [json.loads(line) for line in f]
    targets = [r for r in panel if r["line"] in fixed.values()]
    controls = [r for r in panel if r["group"] == "place_org"]
    expected_ids = read(P221 / "expected_ids.json")
    if ({r["raw"]:r["line"] for r in targets} != fixed or len(targets) != 9 or len(controls) != 33
            or any(not r["person"] or not archived[r["line"]]["target"]
                   or r["selected_ids"] != [expected_ids[r["raw"]]] for r in targets)):
        raise ValueError("P221/P222 karşılaştırma paneli farklı")

    groups = {name:[dict(original[name], order=1)] for name in fixed}
    excerpts = read(BASE / "source_excerpts.json")
    org, = [w for w in excerpts if w["role"] == "organization"]
    for w in excerpts:
        if (w["text"][w["start"]:w["end"]] != w["raw"] or w["cue"] not in w["text"]
                or w["raw"] != w["lemma"] or w["pos"] != "PROPN"
                or "Case=Nom" not in w["features"].split("|") or "Number=Sing" not in w["features"].split("|")
                or "psor" in w["features"]):
            raise ValueError("Kaynak metin, sınır veya yalın yol farklı: " + w["sentence"])
        if w["role"] == "person":
            groups[w["raw"]].append(w)
    if (len(excerpts) != 19 or org["raw"] != "Tabanlıoğlu" or "Tabanlıoğlu Mimarlık" not in org["cue"]
            or any(sorted(w["order"] for w in batch) != [1, 2, 3] for batch in groups.values())):
        raise ValueError("Üç belge veya eş yazımlı kurum kontrolü eksik")

    marks = defaultdict(set)
    for r in panel + [org]:
        marks[r["document"]].add(fingerprint(r["text"]))
    train_docs = {r[0] for r in records(MAT / "train.jsonl.gz")}
    protected = {fingerprint(" ".join(t["raw"] for t in s["tokens"])) for s in records(TRAIN)}
    held = set(read(DEV_PLAN)["context_by_id"].values())
    external = [w for batch in groups.values() for w in batch] + [org]
    for w in external:
        if w["document"].startswith("imst:"):
            if w["source"] != "data/a1a2a3-sources-v1/IMST/tr_imst-ud-train.conllu":
                raise ValueError("IMST TRAIN kaynağı farklı")
        elif w["document"] not in train_docs:
            raise ValueError("P177 TRAIN belge üyeliği bulunamadı: " + w["document"])
        if fingerprint(w["text"]) in protected or sig(w["text"]) in held:
            raise ValueError("Değerlendirme veya eski TRAIN cümlesiyle örtüşme: " + w["sentence"])
    for r in targets + controls + [org]:
        if not distinct(groups.get(r["raw"], []), r["document"], marks[r["document"]]):
            raise ValueError("Tanık tekrarlandı veya hedef belgeden geldi: " + r["sentence"])
    cases = [dict(r, cohort="person") for r in targets] + [dict(org, cohort="organization")]
    cases.extend(dict(r, cohort="place_org") for r in controls)
    return groups, cases, archived, marks
