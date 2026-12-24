import json
from collections import Counter
from functools import lru_cache
from pathlib import Path

from experiments.p198_input_lm.run import verified
from experiments.p208_context_signals.lexicon import unmark
from experiments.p208_context_signals.signals import view
from experiments.p215_reported_actor import pilot as p215
from stable_p21 import ROOT, digest
from .roles import decide
from .source import load_examples

BASE = Path(__file__).resolve().parent
ARCHIVE = p215.BASE / "runs/20261206T194630702185Z"
OUTPUTS = p215.OUTPUTS
ABSTAIN = p215.ABSTAIN


def verify():
    prep = BASE / "preparation.json"
    for name, sha in p215.read(prep)["inputs"].items():
        if digest(ROOT / name) != sha:
            raise ValueError("P216 girdisi değişti " + name)
    verified(ARCHIVE / "receipt.json", p215.verify(), p215.OUTPUTS)
    return digest(prep)


def details(row, witness, runtime, readings):
    raw = row["text"][row["start"]:row["end"]]
    word = unmark(raw)
    left, right = view(row["text"], row["start"], row["end"], word)
    names, _, known = p215.known_index(runtime)
    forms = {word, *names.get(word, ()), *p215.spellings(word, names)}
    proper, complete = p215.inventory(runtime, forms, known)
    def arm(source):
        return decide(ABSTAIN, word, left, right, row["document"], source, proper, complete, readings)
    current, without = arm(witness), arm(None)
    # Original spelling and annotated paths enter only after both arms finish.
    anchor, original_complete = p215.inventory(runtime, [raw], known)
    gold = row["reference"]
    ids = {k:proper[k] for k in current["current"][1]}
    exact = (complete and original_complete and current["current"] == ["PROPN", [gold]]
             and len(anchor.get(gold, [])) == 1 and ids[gold] == anchor[gold])
    relative = dict(phrase="ikram ettiği", actor="surname", offset=row["relative_offset"])
    matrix = dict(phrase="tadına baktık", actor="first_person_plural", offset=row["matrix_offset"])
    return dict(**row, word=word, raw=raw, normalized_forms=sorted(forms), candidates=proper,
                complete=complete, original_complete=original_complete, reference_ids=anchor.get(gold, []),
                selected_ids=ids, canonical_match=current["current"] == ["PROPN", [gold]],
                exact=bool(exact), decision=current, without_witness=without,
                relative_ok=current["relative"] == relative,
                matrix_ok=current["matrix"] == matrix,
                witness_ok=(current["witness_used"] and not without["witness_used"]
                            and without["relative"] is None and without["current"] == ABSTAIN
                            and without["matrix"] == matrix))


def archived(path):
    with path.open(encoding="utf8") as stream:
        return list(map(json.loads, stream))


def emit(stream, record):
    stream.write(json.dumps(record, ensure_ascii=False) + "\n")


def regression(archive, panel, pools, witness, readings, stream):
    counts = Counter()
    seen = set()
    for saved in archive:
        group = saved["group"]
        at = (saved["sentence"], saved.get("token"))
        if at in seen:
            raise ValueError("Koruma panelinde yinelenen konum " + str(at))
        seen.add(at)
        if group == "P214":
            row = panel[at]
            proper = pools[row["word"]]["inventory"]["proper"]
            old_ids = saved["ids"]
            legacy_actor = row["evidence"]["verb"] if row["evidence"]["link"] else None
        elif group == "P215":
            row = saved
            proper = row["proper"]
            old_ids = saved["selected_ids"]
            legacy_actor = saved["decision"]["predicate"]
        else:
            raise ValueError("Bilinmeyen koruma grubu " + group)
        word = row["word"]
        left, right = view(row["text"], row["start"], row["end"], word)
        previous = saved["decision"]["current"]
        d = decide(previous, word, left, right, row["document"], witness, proper, True, readings)
        current = d["current"]
        ids = {k:proper[k] for k in current[1] if k in proper}
        same = current == previous and ids == old_ids
        no_new_actor = d["relative"] is None
        gold = row["reference"]
        common = json.loads(gold)[1] == "NOUN"
        exact = current == ["PROPN", [gold]] and len(ids.get(gold, [])) == 1
        counts[group + "_rows"] += 1
        counts[group + "_unchanged"] += same
        counts["new_name_links"] += not no_new_actor
        counts["false_proper"] += common and current[0] == "PROPN" and previous[0] != "PROPN"
        if group == "P214":
            counts["common_preserved"] += common and same
            counts["exact_preserved"] += same and exact and row["physical_correct"]
            if at == p215.parent.p213.POSITIVE:
                counts["senol"] += same and no_new_actor and legacy_actor == "çalıştırdığı" and ids.get(gold) == [[98996, 223534]]
            if at == p215.parent.NEGATIVE:
                counts["senol_negative"] += same and no_new_actor and legacy_actor is None and current == ABSTAIN
        elif at[0] == "00095233_153":
            counts["babaoglu"] += same and no_new_actor and legacy_actor == "dediği" and ids.get(gold) == [[110459, 223551]]
        elif at[0] == "3.52.89":
            counts["durust"] += same and no_new_actor and legacy_actor is None and current == ABSTAIN
        emit(stream, dict(group=group, sentence=at[0], token=at[1], document=row["document"], word=word,
                          previous=previous, legacy_actor=legacy_actor, decision=d, ids=ids, same=same))
    safe = (counts["P214_rows"] == counts["P214_unchanged"] == 313
            and counts["P215_rows"] == counts["P215_unchanged"] == 2
            and counts["common_preserved"] == 208 and counts["exact_preserved"] == 13
            and counts["false_proper"] == counts["new_name_links"] == 0
            and all(counts[k] == 1 for k in ("senol", "senol_negative", "babaoglu", "durust")))
    return counts, safe


def execute(out, tick):
    cfg = p215.read(BASE / "preparation.json")
    trace = archived(ARCHIVE / "decisions.jsonl")
    rows = archived(p215.ARCHIVE / "decisions.jsonl")
    panel = {(r["sentence"], r["token"]):r for r in rows}
    panel_docs = {r["document"] for r in rows}
    extra_docs = {r["document"] for r in trace if r["group"] == "P215"}
    if len(panel) != 313 or len(panel_docs) != 92 or len(panel_docs | extra_docs) != 94:
        raise ValueError("P214–P215 koruma konumları uyuşmuyor")
    tick("Mehmet Can tanığı, Kanbur cümlesi ve belge ayrımı")
    witness, target, overlap = load_examples(cfg, panel_docs | extra_docs, p215.read(p215.parent.p209.PLAN))
    tick("P185 adaylarında iki eylemin öznesi ve soyadının tam yolu")
    runtime = p215.tokenizer()
    baseline = p215.read(ARCHIVE / "result.json")["baseline"]
    if (runtime.a1_contract_id, runtime.scorer.model_id, runtime.gate.model_id) != tuple(
            baseline[k] for k in ("a1", "a3", "gate")):
        raise ValueError("P185 bileşen kimlikleri uyuşmuyor")

    @lru_cache(maxsize=8)
    def readings(word):
        native = runtime.analyzer.candidates(word)
        return native["paths"] if native["search_complete"] else []

    focus = details(target, witness, runtime, readings)
    tick("P214 ve P215 arşivindeki 315 konuma yeni kural uygulanıyor")
    pools = p215.read(p215.parent.p209.ARCHIVE / "by-form.json")
    with (out / "decisions.jsonl").open("w", encoding="utf8") as stream:
        emit(stream, dict(group="P216", **focus))
        counts, safe = regression(trace, panel, pools, witness, readings, stream)
    roles_ok = focus["relative_ok"] and focus["matrix_ok"] and focus["witness_ok"]
    return dict(baseline=baseline, witness=witness, overlap=overlap, focus=focus, counts=counts,
                protected=safe, roles_ok=roles_ok, full_success=bool(roles_ok and focus["exact"] and safe))
