import json
from collections import Counter
from functools import lru_cache
from pathlib import Path

from experiments.p198_input_lm.run import verified
from experiments.p208_context_signals.lexicon import unmark
from experiments.p208_context_signals.signals import view
from experiments.p215_reported_actor import pilot as names
from experiments.p216_compound_actor import pilot as parent
from stable_p21 import ROOT, digest
from .source import load
from .speech import decide

BASE = Path(__file__).resolve().parent
ARCHIVE = parent.BASE / "runs/20261206T195343774698Z"
OUTPUTS = parent.OUTPUTS


def verify():
    prep = BASE / "preparation.json"
    for filename, sha in names.read(prep)["inputs"].items():
        if digest(ROOT / filename) != sha:
            raise ValueError("P217 girdisi değişti " + filename)
    verified(ARCHIVE / "receipt.json", parent.verify(), parent.OUTPUTS)
    return digest(prep)


def evaluate(row, witness, lookup, readings, original):
    raw = row["text"][row["start"]:row["end"]]
    word = unmark(raw)
    left, right = view(row["text"], row["start"], row["end"], word)
    def arm(source, gap):
        return decide(names.ABSTAIN, word, left, right, row["document"], source, lookup, readings, allow_gap=gap)
    active, direct, without = arm(witness, True), arm(witness, False), arm(None, True)
    # Both reference identity and original-case inventory enter after all three decisions.
    proper, complete = lookup(word)
    anchor, original_complete = original(raw)
    key = row["reference"]
    correct_actor = active["speaker"] == dict(actor="surname", predicate=row["predicate"], offset=row["offset"])
    exact = (complete and original_complete and active["current"] == ["PROPN", [key]]
             and len(anchor.get(key, [])) == 1 and active["selected_ids"].get(key) == anchor[key])
    paired = (active["witness_used"] and direct["witness_used"] and not without["witness_used"]
              and all(r["current"] == names.ABSTAIN and r["speaker"] is None for r in (direct, without)))
    return dict(**row, word=word, candidates=proper, complete=complete, original_complete=original_complete,
                reference_ids=anchor.get(key, []), reference_in_pool=key in proper, decision=active,
                direct=direct, without_witness=without, correct_actor=correct_actor,
                paired_controls=paired, exact=bool(exact))


def previous_contexts():
    rows = parent.archived(names.ARCHIVE / "decisions.jsonl")
    rows += [r for r in parent.archived(parent.ARCHIVE / "decisions.jsonl") if r["group"] == "P215"]
    return {(r["sentence"], r.get("token")):r for r in rows}


def regression(trace, contexts, witness, lookup, readings, stream):
    counts = Counter()
    seen = set()
    for old in trace:
        group = old["group"]
        at = (old["sentence"], old.get("token"))
        if at in seen:
            raise ValueError("Tekrarlı koruma konumu " + str(at))
        seen.add(at)
        row = old if group == "P216" else contexts[at]
        word = row["word"]
        left, right = view(row["text"], row["start"], row["end"], word)
        before = old["decision"]["current"]
        old_ids = old["selected_ids"] if group == "P216" else old["ids"]
        new = decide(before, word, left, right, row["document"], witness, lookup, readings, allow_gap=True)
        current = new["current"]
        ids = old_ids if before == current else new["selected_ids"]
        same = before == current and ids == old_ids
        stable = same and new["speaker"] is None
        counts[group + "_rows"] += 1
        counts[group + "_unchanged"] += same
        counts["new_links"] += new["speaker"] is not None
        gold = row["reference"]
        common = json.loads(gold)[1] == "NOUN"
        counts["new_false_proper"] += common and before[0] != "PROPN" and current[0] == "PROPN"
        if group == "P214":
            counts["common_preserved"] += common and same
            counts["exact_preserved"] += bool(same and row["physical_correct"] and current == ["PROPN",[gold]]
                                               and len(ids.get(gold, [])) == 1)
            if at == names.parent.p213.POSITIVE:
                counts["senol"] += stable and old["legacy_actor"] == "çalıştırdığı" and ids.get(gold) == [[98996,223534]]
            if at == names.parent.NEGATIVE:
                counts["senol_negative"] += stable and old["legacy_actor"] is None and current == names.ABSTAIN
        elif group == "P215" and at[0] == "00095233_153":
            counts["babaoglu"] += stable and old["legacy_actor"] == "dediği" and ids.get(gold) == [[110459,223551]]
        elif group == "P215" and at[0] == "3.52.89":
            counts["durust"] += stable and old["legacy_actor"] is None and current == names.ABSTAIN
        elif group == "P216":
            d = old["decision"]
            counts["kanbur"] += bool(stable and ids.get(gold) == [[146419,223539]] and d["relative"]
                                     and d["relative"]["actor"] == "surname" and d["relative"]["phrase"] == "ikram ettiği")
            counts["biz"] += bool(stable and d["matrix"] and d["matrix"]["actor"] == "first_person_plural"
                                  and d["matrix"]["phrase"] == "tadına baktık")
        parent.emit(stream, dict(group=group, sentence=at[0], token=at[1], word=word, document=row["document"],
                                 previous=before, decision=new, ids=ids, same=same,
                                 previous_actor=old.get("legacy_actor"), relative=old["decision"].get("relative"),
                                 matrix=old["decision"].get("matrix")))
    safe = (all(counts[g+"_rows"] == counts[g+"_unchanged"] == n for g,n in (("P214",313),("P215",2),("P216",1)))
            and counts["common_preserved"] == 208 and counts["exact_preserved"] == 13
            and counts["new_links"] == counts["new_false_proper"] == 0
            and all(counts[k] == 1 for k in ("senol","senol_negative","babaoglu","durust","kanbur","biz")))
    return counts, safe


def execute(out, tick):
    cfg = names.read(BASE / "preparation.json")
    previous = names.read(ARCHIVE / "result.json")
    trace = parent.archived(ARCHIVE / "decisions.jsonl")
    prior_docs = {r["document"] for r in trace}
    if not previous["full_success"] or len(prior_docs) != 95 or len(trace) != 316:
        raise ValueError("P216 arşivi beklenen paneli içermiyor")
    tick("P216 Mehmet Can tanığı, IMST özne kaydı ve belge ayrımı")
    witness, target, overlap = load(cfg, prior_docs, previous["witness"], names.read(names.parent.p209.PLAN))
    tick("Küçük harfli soyadı için P185 fiziksel adayları ve üç karşılaştırma kolu")
    runtime = names.tokenizer()
    baseline = previous["baseline"]
    if (runtime.a1_contract_id, runtime.scorer.model_id, runtime.gate.model_id) != tuple(
            baseline[k] for k in ("a1", "a3", "gate")):
        raise ValueError("P185 bileşen kimlikleri uyuşmuyor")
    forms, _, known = names.known_index(runtime)
    @lru_cache(maxsize=64)
    def lookup(word):
        variants = {word, *forms.get(word, ()), *names.spellings(word, forms)}
        return names.inventory(runtime, variants, known)
    @lru_cache(maxsize=8)
    def readings(word):
        native = runtime.analyzer.candidates(word)
        return native["paths"] if native["search_complete"] else []
    focus = evaluate(target, witness, lookup, readings, lambda raw: names.inventory(runtime, [raw], known))
    tick("Önceki 316 konumda kararlar, kişi bağları ve fiziksel ID dizileri")
    with (out / "decisions.jsonl").open("w", encoding="utf8") as stream:
        parent.emit(stream, dict(group="P217", **focus))
        counts, safe = regression(trace, previous_contexts(), witness, lookup, readings, stream)
    role_success = focus["correct_actor"] and focus["paired_controls"]
    return dict(witness=witness, overlap=overlap, focus=focus, baseline=baseline, counts=counts,
                role_success=role_success, protected=safe, full_success=bool(role_success and focus["exact"] and safe))
