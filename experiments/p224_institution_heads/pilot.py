"""Paired P223/P224 TRAIN diagnostic. All model components come from the frozen parent."""
import json
from collections import Counter
from itertools import islice
from pathlib import Path

from experiments.p177_document_train.sources import MAT
from experiments.p180_bulk_admission.run import sig
from experiments.p185_plural_owner.model import tokenizer
from experiments.p198_input_lm.data import DEV_PLAN, read, records
from experiments.p198_input_lm.run import verified
from experiments.p208_context_signals.lexicon import NAMES, NON_PERSON, lower
from experiments.p222_external_witness.gate import keys, votes_by_document
from experiments.p223_three_documents import pilot as parent
from stable_p21 import ROOT, digest
from .heads import guard

BASE = Path(__file__).resolve().parent
P223 = parent.BASE / "runs/20261209T201658181482Z"
OUTPUTS = ("run.json", "decisions.jsonl", "result.json", "SONUC.md")


def verify_package():
    prep = BASE / "preparation.json"
    for name, expected in read(prep)["inputs"].items():
        if digest(ROOT / name) != expected:
            raise ValueError("P224 sabit girdisi farklı: " + name)
    verified(P223 / "receipt.json", digest(parent.BASE / "preparation.json"), parent.OUTPUTS)
    return digest(prep)


def verify():
    identity = verify_package()
    if parent.verify() != read(P223 / "receipt.json")["preparation"]:
        raise ValueError("P223 hazırlık kimliği farklı")
    return identity


def natural_cases():
    data = read(BASE / "preparation.json")["examples"]
    train = {row[0] for row in records(MAT / "train.jsonl.gz")}
    held = set(read(DEV_PLAN)["context_by_id"].values())
    cases = []
    for item in data:
        path = ROOT / item["source"]
        with path.open(encoding="utf8") as stream:
            line = next(islice(stream, item["line"] - 1, item["line"]), "").rstrip("\r\n")
        prefix = "# text = "
        if not line.startswith(prefix):
            raise ValueError("TRAIN cümle satırı bulunamadı: " + str(item["line"]))
        text = line[len(prefix):]
        doc = "parla:" + path.stem
        phrase = item["phrase"]
        if doc not in train or sig(text) in held or text.count(phrase) != 1:
            raise ValueError("TRAIN kaynağı veya hedef değişti: " + phrase)
        raw = item["raw"]
        start = text.index(phrase) + phrase.index(raw)
        cases.append(dict(item, document=doc, sentence=f"{path.name}/{item['line']}",
                          text=text, start=start, end=start+len(raw), expected_id=None))
    return cases


def inspect(row, head_expected=None):
    arm = row["arms"][-1]
    old, baseline = arm["final"], row["baseline"]
    person, head = guard(row["person"], row["text"], row["end"])
    final = arm["unguarded"] if person else baseline
    return dict(cohort=row["cohort"], document=row["document"], sentence=row["sentence"],
                text=row["text"], raw=row["raw"], start=row["start"], end=row["end"],
                previous_person=row["person"], previous_cue=row["cue"], person=person, head=head,
                expected_head=head_expected, expected_id=row["expected_id"], baseline=baseline,
                old=old, unguarded=arm["unguarded"], final=final,
                witnesses=row["witness_documents"], first_score=arm["first_score"])


def summarize(rows):
    groups = Counter(r["cohort"] for r in rows)
    if groups != {"person":9, "place_org":33, "organization":1, "target":2, "extra":2}:
        raise ValueError("P224 panel büyüklüğü değişti")
    counts = Counter()
    for r in rows:
        group, final = r["cohort"], r["final"]
        if group in ("target", "extra"):
            good = (r["previous_person"] and not r["person"] and r["head"] == r["expected_head"]
                    and not r["witnesses"] and final == r["baseline"])
        elif group == "person":
            good = (r["person"] and final == r["old"] and final["accepted"] and final["route"] == "MORPH"
                    and final["ids"] == [r["expected_id"]])
        else:
            good = (final == r["old"] and r["person"] == r["previous_person"]
                    and parent.same_bpe(r["baseline"], final))
            if group == "organization":
                good = good and not r["person"] and r["unguarded"]["route"] == "MORPH"
        counts[group] += int(good)
    return dict(counts=dict(counts), totals=dict(groups), passed=counts == groups)


def execute(out, tick):
    tick("Özgün TRAIN cümleleri ve P223 makbuzu")
    examples = natural_cases()
    previous = read(P223 / "result.json")
    witnesses = read(P223 / "witnesses.json")
    _, cases, _, marks = parent.load_material()
    frozen = {(r["sentence"], r["start"]): r for r in previous["rows"]}
    given = {lower(s.split()[0]) for s in NAMES.read_text(encoding="utf8").splitlines() if s.strip()} - NON_PERSON
    runtime = tokenizer()
    base = runtime.gate.delegate.parent.parent.parent
    components = dict(a1=runtime.a1_contract_id, a3=runtime.scorer.model_id, gate=runtime.gate.model_id)
    if components != previous["baseline"] or base.model["threshold"] != previous["threshold"]:
        raise ValueError("P185 bileşen kimliği veya A2 eşiği değişti")
    prior = read(parent.P180 / "results/result.json")["train"]["base_agreement"]
    requested = {key for raw, ws in witnesses.items() for key in keys(raw, ws[0]["key"])}
    votes = votes_by_document(requested, base.model["tables"], prior)
    identity = digest(parent.BASE / "preparation.json")
    rows = []
    with (out / "decisions.jsonl").open("w", encoding="utf8") as stream:
        for i, case in enumerate(cases + examples, 1):
            if i == 1 or i % 10 == 0 or i > len(cases):
                tick(f"Kişi bağı ve fiziksel çıktı {i}/{len(cases) + len(examples)}")
            archived = frozen.get((case["sentence"], case["start"]))
            if (archived is None) != (case["cohort"] in ("target", "extra")):
                raise ValueError("P223 panel eşlemesi farklı")
            live = parent.inspect_target(runtime, case, witnesses.get(case["raw"], []), None,
                                         marks.get(case["document"], set()), votes, prior, identity, given,
                                         archived["expected_id"] if archived else None)
            if archived and live != archived:
                raise ValueError("P223 kararı yeniden üretilemedi: " + case["sentence"])
            row = inspect(live, case.get("head"))
            print(json.dumps(row, ensure_ascii=False), file=stream, flush=True)
            rows.append(row)
    return dict(baseline=components, threshold=previous["threshold"], rows=rows, **summarize(rows))
