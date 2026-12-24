import json
from collections import Counter, defaultdict
from pathlib import Path

from candidates_p21 import encodable, encode_path
from experiments.p185_plural_owner.model import tokenizer
from experiments.p198_input_lm.run import verified
from experiments.p207_informal_names.probe import known_index, nominal, spellings
from experiments.p208_context_signals.lexicon import unmark
from experiments.p208_context_signals.signals import view
from experiments.p214_given_transfer import pilot as parent
from stable_p21 import ROOT, digest
from .rules import decide
from .sources import examples

BASE = Path(__file__).resolve().parent
ARCHIVE = parent.BASE / "runs/20261206T192709316273Z"
OUTPUTS = parent.OUTPUTS
read = parent.p208.read
ABSTAIN = ["abstain", []]


def verify():
    prep = BASE / "preparation.json"
    for filename, sha in read(prep)["inputs"].items():
        if digest(ROOT / filename) != sha:
            raise ValueError("P215 girdisi değişti " + filename)
    verified(ARCHIVE / "receipt.json", parent.verify(), parent.OUTPUTS)
    return digest(prep)


def inventory(runtime, forms, known_ids):
    paths = defaultdict(set)
    complete = True
    for spelling in sorted(set(forms)):
        native = runtime.analyzer.candidates(spelling)
        complete = complete and native["search_complete"]
        for p in native["paths"]:
            parts = p["parts"]
            if (p["root_pos"] != "PROPN" or p["final_pos"] != "PROPN"
                    or parts[0]["lexeme_id"] not in known_ids
                    or (p["events"] and not nominal(p["events"])) or not encodable(p, runtime.codec)):
                continue
            encode_path(p, runtime.codec, spelling)
            ids = tuple(runtime.codec.lookup[t["kind"], t["key"]] for t in parts if t["kind"] != "LAYOUT")
            paths[p["key"]].add(ids)
    return {k:[list(ids) for ids in sorted(v)] for k,v in sorted(paths.items())}, complete


def focus(row, witness, runtime, name_forms, known_ids):
    raw = row["text"][row["start"]:row["end"]]
    word = unmark(raw)
    left, right = view(row["text"], row["start"], row["end"], word)
    forms = {word, *name_forms.get(word, ()), *spellings(word, name_forms)}
    proper, complete = inventory(runtime, forms, known_ids)
    decision = decide(ABSTAIN, word, left, right, row["document"], witness, proper, complete)
    without = decide(ABSTAIN, word, left, right, row["document"], None, proper, complete)
    # Only now use the original spelling and source labels to evaluate the predicted path.
    anchor, anchor_complete = inventory(runtime, [raw], known_ids)
    gold = row["reference"]
    ids = {k:proper[k] for k in decision["current"][1]}
    anchored = (complete and anchor_complete and decision["current"] == ["PROPN", [gold]]
                and len(anchor.get(gold, [])) == 1 and ids[gold] == anchor[gold])
    return dict(**row, word=word, raw=raw, decision=decision, without_witness=without,
                normalized_forms=sorted(forms), proper=proper, complete=complete, selected_ids=ids,
                reference_ids=anchor.get(gold, []), original_complete=anchor_complete,
                reference_in_pool=gold in proper, exact_physical=bool(anchored))


def regression(rows, pools, witness, stream):
    counts = Counter()
    positions = set()
    for row in rows:
        at = row["sentence"], row["token"]
        if at in positions:
            raise ValueError("Tekrarlı P214 konumu")
        positions.add(at)
        word = row["word"]
        proper = pools[word]["inventory"]["proper"]
        previous = row["current"]
        left, right = view(row["text"], row["start"], row["end"], word)
        new = decide(previous, word, left, right, row["document"], witness, proper)
        current = new["current"]
        ids = {k:proper[k] for k in current[1] if k in proper}
        same = current == previous and ids == row["proper_ids"]
        gold = row["reference"]
        common = json.loads(gold)[1] == "NOUN"
        exact = current == ["PROPN", [gold]] and len(ids.get(gold, ())) == 1
        counts["unchanged"] += same
        counts["common_preserved"] += common and same
        counts["new_false_proper"] += common and current[0] == "PROPN" and previous[0] != "PROPN"
        counts["new_actor_links"] += new["actor"] is not None
        counts["exact_preserved"] += same and exact and row["physical_correct"]
        if at == parent.p213.POSITIVE:
            counts["senol"] += same and exact and ids.get(gold) == [[98996, 223534]]
        if at == parent.NEGATIVE:
            counts["senol_negative"] += same and current == ABSTAIN and new["actor"] is None
        record = dict(group="P214", sentence=at[0], token=at[1], word=word, previous=previous,
                      decision=new, ids=ids, same=same, reference=gold)
        stream.write(json.dumps(record, ensure_ascii=False) + "\n")
    counts["rows"] = len(positions)
    return counts


def execute(out, tick):
    cfg = read(BASE / "preparation.json")
    rows = [json.loads(s) for s in (ARCHIVE / "decisions.jsonl").read_text(encoding="utf8").splitlines()]
    panel_docs = {r["document"] for r in rows}
    if len(rows) != 313 or len(panel_docs) != 92:
        raise ValueError("P214 paneli uyuşmuyor")
    tick("TRMOR ve IMST TRAIN kaynakları, Ali Acar tanığı ve belge ayrımı")
    witness, targets, overlap = examples(cfg, panel_docs, read(parent.p209.PLAN))
    tick("İki yeni konum için donmuş P185 fiziksel adayları")
    runtime = tokenizer()
    baseline = read(ARCHIVE / "result.json")["baseline"]
    if (runtime.a1_contract_id, runtime.scorer.model_id, runtime.gate.model_id) != tuple(
            baseline[k] for k in ("a1", "a3", "gate")):
        raise ValueError("P185 bileşen kimlikleri uyuşmuyor")
    name_forms, _, known_ids = known_index(runtime)
    details = [focus(row, witness, runtime, name_forms, known_ids) for row in targets]
    tick("Aynı kural ile 313 P214 kararı, Şenol ve 208 cins isim")
    pools = read(parent.p209.ARCHIVE / "by-form.json")
    with (out / "decisions.jsonl").open("w", encoding="utf8") as stream:
        for detail in details:
            stream.write(json.dumps(dict(group="P215", **detail), ensure_ascii=False) + "\n")
        counts = regression(rows, pools, witness, stream)
    yes, no = details
    actor_ok = (yes["decision"]["actor"] == "genitive_report"
                and yes["decision"]["predicate"] == yes["expected_actor"])
    negative_ok = no["decision"]["actor"] is None and no["decision"]["current"] == ABSTAIN
    paired = all(d["decision"]["witness_used"] and d["without_witness"]["actor"] is None
                 and d["without_witness"]["current"] == ABSTAIN for d in details)
    safe = (counts["unchanged"] == counts["rows"] == 313 and counts["common_preserved"] == 208
            and counts["exact_preserved"] == 13 and counts["senol"] == counts["senol_negative"] == 1
            and counts["new_false_proper"] == counts["new_actor_links"] == 0)
    return dict(witness=witness, overlap=overlap, focus=details, counts=counts, baseline=baseline,
                actor_ok=actor_ok, negative_ok=negative_ok, same_witness_control=paired,
                role_success=bool(actor_ok and negative_ok and paired and safe), protected=safe,
                full_success=bool(actor_ok and negative_ok and paired and safe and yes["exact_physical"]))
