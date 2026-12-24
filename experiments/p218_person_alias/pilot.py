import json
from collections import Counter
from functools import lru_cache
from pathlib import Path

from experiments.p198_input_lm.run import verified
from experiments.p208_context_signals.lexicon import lower
from experiments.p208_context_signals.signals import view
from experiments.p215_reported_actor import pilot as names
from experiments.p217_speech_subject import pilot as previous
from morphology_p21 import make_path
from stable_p21 import ROOT, digest
from .rules import ACTIVE, CONTROL, TITLES, person_link, propose
from .source import EXPECTED_IDS, examples


BASE = Path(__file__).resolve().parent
ARCHIVE = previous.BASE / "runs/20261206T200340518819Z"
OUTPUTS = previous.OUTPUTS


def verify():
    prep = BASE / "preparation.json"
    for filename, sha in names.read(prep)["inputs"].items():
        if digest(ROOT / filename) != sha:
            raise ValueError("P218 girdisi değişti " + filename)
    verified(ARCHIVE / "receipt.json", previous.verify(), OUTPUTS)
    return digest(prep)


def pools(runtime):
    _, _, known = names.known_index(runtime)
    promoted = runtime.analyzer.name_readings
    allowed = {ident for ident, r in promoted.items()
               if r["kind"] == "ROOT_NAME" and lower(r["source_lemma"]) in ACTIVE}

    @lru_cache(maxsize=16)
    def lookup(spelling, allow_alias):
        eligible = known | allowed if allow_alias else known
        return names.inventory(runtime, (spelling,), eligible)
    return lookup


def evaluate(row, lookup):
    word = row["word"]
    left, right = view(row["text"], row["start"], row["end"], word)
    link = person_link(left, right)
    # Only the target is masked. Recover the same candidate spelling for the
    # positives and negatives, irrespective of source case or annotation.
    title = word.capitalize()
    before, old_complete = lookup(title, False)
    after, complete = lookup(title, True)
    key = make_path(word, "PROPN", [], "PROPN")["key"]
    proposal = propose(word, link, after, complete)
    title_words = {w for phrase in TITLES for w in phrase}
    neutral = tuple("□" if lower(w) in title_words else w for w in left)
    no_title = person_link(neutral, right)
    closed = propose(word, link, before, old_complete)
    unlinked = propose(word, no_title, after, complete)

    # Evaluate the original case/labels after both decisions and controls.
    raw = row["text"][row["start"]:row["end"]]
    anchor, anchor_complete = lookup(raw, True)
    expected = EXPECTED_IDS.get(word)
    candidate = after.get(key, [])
    correct = (row["reference"] == key and bool(proposal) and anchor_complete
               and anchor.get(key) == [proposal] and proposal == [expected])
    paired = old_complete and complete and not before.get(key) and not closed and not unlinked and no_title is None
    if row["group"] == "positive":
        expected_role = {"yılmaz": "soyadı", "doğan": "ön ad"}[word]
        passed = bool(paired and link and link["position"] == expected_role and correct)
    elif row["group"] == "negative":
        passed = bool(paired and not link and not proposal and candidate == [[expected]]
                      and json.loads(row["reference"])[1] != "PROPN")
    else:
        passed = bool(word == CONTROL and paired and link and not proposal and before == after)
    return dict(**row, raw=raw, link=link, no_title_link=no_title, closed_ids=closed,
                without_title_ids=unlinked, proposed_ids=proposal, before_paths=before, after_paths=after,
                hypothesis_key=key, original_proper_ids_for_reference=anchor.get(row["reference"], []),
                complete=dict(before=old_complete, after=complete, original=anchor_complete),
                exact_original=correct, passed=passed)


def regression(stream, lookup):
    trace = previous.parent.archived(ARCHIVE / "decisions.jsonl")
    contexts = previous.previous_contexts()
    for r in previous.parent.archived(previous.ARCHIVE / "decisions.jsonl"):
        if r["group"] == "P216":
            contexts[r["sentence"], r.get("token")] = r
    counts = Counter()
    seen = set()
    for saved in trace:
        at = saved["sentence"], saved.get("token")
        if at in seen:
            raise ValueError("Arşivde yinelenen konum " + str(at))
        seen.add(at)
        word = saved["word"]
        old = saved["decision"]["current"]
        old_ids = saved["ids"] if "ids" in saved else saved["decision"]["selected_ids"]
        row = saved if saved["group"] == "P217" else contexts[at]
        new_ids = []
        if word in ACTIVE:
            counts["in_scope"] += 1
            if old == names.ABSTAIN:
                left, right = view(row["text"], row["start"], row["end"], word)
                paths, complete = lookup(word.capitalize(), True)
                new_ids = propose(word, person_link(left, right), paths, complete)
        counts["rows"] += 1
        counts["unchanged"] += not new_ids
        if json.loads(row["reference"])[1] == "NOUN":
            counts["common"] += 1
            counts["common_unchanged"] += not new_ids
        previous.parent.emit(stream, dict(group=saved["group"], sentence=at[0], token=at[1], word=word,
                                          previous_decision=old, previous_ids=old_ids, proposed_ids=new_ids))
    return dict(counts, in_scope=counts["in_scope"])


def execute(out, tick):
    archived = names.read(ARCHIVE / "result.json")
    tick("Özgün TRAIN bağlamları ve kayıtlı P185 bileşenleri")
    rows = examples(names.read(names.parent.p209.PLAN))
    runtime = names.tokenizer()
    components = dict(a1=runtime.a1_contract_id, a3=runtime.scorer.model_id, gate=runtime.gate.model_id)
    if components != archived["baseline"]:
        raise ValueError("P185 bileşen kimlikleri uyuşmuyor")
    lookup = pools(runtime)
    tick("Kişi bağı, kapalı filtre ve unvanı maskelenmiş karşılaştırma")
    focus = [evaluate(row, lookup) for row in rows]
    tick("P217 dahil arşivlenmiş konumlarda yeni öneri denetimi")
    with (out / "decisions.jsonl").open("w", encoding="utf8") as stream:
        for row in focus:
            previous.parent.emit(stream, row)
        guards = regression(stream, lookup)
    refs = [json.loads(r["reference"])[1] for r in focus if r["group"] == "reference"]
    protected = (guards["rows"] == guards["unchanged"] == 317
                 and guards["common"] == guards["common_unchanged"] == 208 and archived["protected"])
    return dict(focus=focus, baseline=components, guards=guards, protected=protected,
                full_success=bool(protected and sorted(refs) == ["NOUN", "PROPN"]
                                  and all(r["passed"] for r in focus)))
