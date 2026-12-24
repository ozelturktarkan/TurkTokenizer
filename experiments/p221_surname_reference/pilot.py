import json
from collections import Counter, defaultdict
from itertools import groupby

from candidates_p21 import encodable, encode_path
from experiments.p185_plural_owner.model import tokenizer
from experiments.p185_plural_owner.run import OUTPUTS as P185_OUTPUTS, verify as verify_p185
from experiments.p198_input_lm.data import P185, read
from experiments.p198_input_lm.run import verified
from experiments.p208_context_signals.lexicon import NAMES, NON_PERSON, lower
from stable_p21 import ROOT, digest
from .gate import corrected_gate, counts_for, evaluate_arm, person_context
from .source import BASE, load_panel


OUTPUTS = ("run.json", "decisions.jsonl", "result.json", "SONUC.md")
ARMS = ("baseline", "corrected", "person", "other_doc_corrected", "other_doc_person")
P220 = ROOT / "experiments/p220_document_name/runs/20261207T003826289387Z/result.json"


def verify():
    prep = BASE / "preparation.json"
    for name, expected in read(prep)["inputs"].items():
        if digest(ROOT / name) != expected:
            raise ValueError("P221 girdisi değişti " + name)
    verified(P185 / "receipt.json", verify_p185(), P185_OUTPUTS)
    return digest(prep)


def describe(admission, ids):
    return dict(accepted=admission["accepted"], reason=admission["reason"], ids=ids,
                score=admission.get("risk_score"), threshold=admission.get("threshold"))


def inspect(runtime, row, span, given, variants):
    raw = row["raw"]
    old = span["admission"]
    if old is None:
        old = dict(accepted=False, reason=span["reason"])
    d = span["proposal"]
    native = runtime.analyzer.candidates(raw)
    complete = native["search_complete"]
    path = d["path"] if d else None
    ids = encode_path(path, runtime.codec, raw) if path and encodable(path, runtime.codec) else []
    unique = len(native["paths"]) == 1
    person, why = person_context(row["text"], row["start"], row["end"], given)
    arms = {"baseline": describe(old, span["input_ids"])}
    witness_counts = {}
    for name, gate, word_counts, guarded_name in variants:
        n = word_counts.get(raw, 0)
        revised = evaluate_arm(gate, raw, d, old, ids, unique, complete, n > 0)
        alternative = describe(revised, ids if revised["accepted"] else span["input_ids"])
        arms[name] = alternative
        arms[guarded_name] = alternative if person else arms["baseline"]
        witness_counts[name] = n
    return dict(line=row["line"], document=row["document"], sentence=row["sentence"], raw=raw,
                text=row["text"], start=row["start"], end=row["end"], group=row["group"],
                gold=row["gold"], original_key=row["original_key"], corrected_key=row["corrected_key"],
                selected_key=path["key"] if path else None, selected_ids=ids, unique=unique, complete=complete,
                person=person, cue=why, moved_counts=witness_counts, arms=arms)


def summarize(rows):
    expected_ids = read(BASE / "expected_ids.json")
    targets = [r for r in rows if r["group"] == "target"]
    if len(targets) != 76 or not all(r["unique"] and r["complete"] and r["selected_key"] == r["corrected_key"]
            and r["selected_ids"] == [expected_ids[r["raw"]]] and r["arms"]["baseline"]["reason"] == "P180_BPE"
            and not r["arms"]["baseline"]["accepted"] for r in targets):
        raise ValueError("76 donmuş A3 yolu, fiziksel ID veya P185 reddi uyuşmuyor")
    counts = {}
    for group in {r["group"] for r in rows}:
        part = [r for r in rows if r["group"] == group]
        counts[group] = {}
        for arm in ARMS:
            accepted = [r for r in part if r["arms"][arm]["accepted"]]
            opened = [r for r in accepted if not r["arms"]["baseline"]["accepted"]]
            counts[group][arm] = dict(rows=len(part), accepted=len(accepted), opened=len(opened),
                                      changed=sum(r["arms"][arm]["ids"] != r["arms"]["baseline"]["ids"] for r in part),
                                      surnames=len({r["raw"] for r in opened}), documents=len({r["document"] for r in opened}))
    zeytin = [r for r in rows if r["raw"] == "Zeytinoğlu"]
    if {r["line"] for r in zeytin} != {225909, 360287, 360347, 360391, 430331}:
        raise ValueError("Kişi ve cadde karşılaştırmasının konumları uyuşmuyor")
    street, = [r for r in zeytin if r["group"] == "place_org"]
    full_names = [r for r in zeytin if r["line"] in (360287, 430331)]
    controls = [r for r in rows if r["group"] != "target"]
    protected = all(r["arms"]["person"] == r["arms"]["baseline"]
                    and r["arms"]["other_doc_person"] == r["arms"]["baseline"] for r in controls)
    return dict(counts=counts, zeytin=zeytin, protected=protected,
                context_distinguishes=all(r["person"] for r in full_names) and not street["person"],
                full_names_open=sum(r["arms"]["person"]["accepted"] for r in full_names),
                other_doc_support=sum(r["moved_counts"]["other_doc_corrected"] > 0 for r in targets),
                person_support=sum(r["person"] for r in targets))


def execute(out, tick):
    tick("Özgün TRAIN paneli ve P185 kimlikleri")
    panel = load_panel()
    donors = [r for r in panel if r["group"] == "target"]
    runtime = tokenizer()
    baseline = dict(a1=runtime.a1_contract_id, a3=runtime.scorer.model_id, gate=runtime.gate.model_id)
    if baseline != read(P220)["baseline"]:
        raise ValueError("P185 A1, A3 veya A2 kimliği değişti")
    given = {lower(s.split()[0]) for s in NAMES.read_text(encoding="utf8").splitlines() if s.strip()} - NON_PERSON
    identity = "P221:" + digest(BASE / "preparation.json")
    marks = defaultdict(set)
    for r in panel:
        marks[r["document"]].add(r["mark"])

    def build_variant(counts, name):
        words = Counter()
        for (raw, _, _), n in counts.items():
            words[raw] += n
        return corrected_gate(runtime.gate, counts, identity + "/" + name), words

    full, full_counts = build_variant(counts_for(donors), "full")
    results = []
    with (out / "decisions.jsonl").open("w", encoding="utf8") as stream:
        for doc, doc_iterator in groupby(sorted(panel, key=lambda r: (r["document"], r["line"])), key=lambda r: r["document"]):
            tick("TRAIN belgesi " + doc)
            excluded, other_counts = build_variant(counts_for(donors, doc, marks[doc]), "exclude-" + doc)
            variants = [("corrected", full, full_counts, "person"),
                        ("other_doc_corrected", excluded, other_counts, "other_doc_person")]
            for _, sent_iterator in groupby(doc_iterator, key=lambda r: r["sentence"]):
                sent = list(sent_iterator)
                original = runtime.analyze_sentence(sent[0]["text"])
                spans = {(s["start"], s["end"]): s for s in original["spans"]}
                for row in sent:
                    span = spans[row["start"], row["end"]]
                    if span["raw"] != row["raw"]:
                        raise ValueError("P185 hedef aralığı değişti")
                    result = inspect(runtime, row, span, given, variants)
                    print(json.dumps(result, ensure_ascii=False), file=stream)
                    results.append(result)
    return dict(baseline=baseline, pilot_gate=identity, **summarize(results))
