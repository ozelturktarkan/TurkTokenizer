"""Match frozen prior decisions and reviewed TRAIN words to complete local inventories."""
import json
from collections import defaultdict
from pathlib import Path

from context_p21 import source_view, signature
from grammar_p21 import affected
from morphology_p21 import source_path
from experiments.p169_poss_acc_evidence.rules import pairs
from experiments.p170_local_genitive.pilot import P162, ROOT, read_json, records, uid
from experiments.p171_nonfinite_object.pilot import BASE as P171_BASE

BASE = Path(__file__).resolve().parent
PRIOR = P171_BASE / "runs/20261128T111527088207Z"
REVIEW = P171_BASE / "reviews/other-train-documents.json"
SOURCE = ROOT / "results_architecture_p15/repaired-train.jsonl.gz"
META = ROOT / "results_architecture_p21/native-trained/example-metadata.jsonl.gz"
CACHE = ROOT / "results_architecture_p11/native-trained/typed-train-candidates.jsonl.gz"
DELTA = ROOT / "results_architecture_p21/candidate-delta.jsonl.gz"
DESIGN = ("3.318.6", 36)
GUARD = ("3.325.31", 4)
# Matched lexical and particle contexts. Review readings never enter the rule.
NEAR = {
    ("3.311.2", 2): ("talebi", "artan talebi karşılayabilmek", "near"),
    ("3.332.22", 24): ("talebi", "firmanın talebi üzerine", "near_suspect"),
    ("3.334.10", 18): ("talebi", "yabancıların talebi biraz artmış", "near_suspect"),
    ("1.17.94", 32): ("kuşları", "kuşları avlamaları da", "near_suspect"),
}


def previous_cases():
    prior = defaultdict(list)
    for line in (PRIOR / "pairs.jsonl").read_text(encoding="utf8").splitlines():
        r = json.loads(line)
        prior[r["split"], *uid(r)].append(r)
    for split, prefix in (("train", "train"), ("heldout", "validation")):
        for item in records(P162 / (prefix + "-id-choices.jsonl.gz")):
            for old in prior.pop((split, *uid(item)), []):
                pair = {s: old[s] for s in ("poss", "acc")}
                if (pair not in pairs(item["keys"]) or old["words"] != item["words"] or
                    old["index"] != item["index"] or old["document"] != item["document"] or
                    old["reference_key"] != item["gold_key"]):
                    raise ValueError("P171 ve P162 hedefleri uyuşmuyor")
                yield {"id": old["id"], "unit": old["unit"], "split": split, "document": old["document"],
                       "group": "prior_" + old["group"], "words": item["words"], "index": item["index"],
                       "keys": item["context_keys"], "pair": pair, "side": old["reference_side"],
                       "prior_bonus": old["local_bonus_before"], "prior_withheld": old["withheld"],
                       "prior_witnesses": old["witnesses"]}
    if prior:
        raise ValueError("Önceki koşudan eksik çift var")


def other_cases():
    review = read_json(REVIEW)
    specs = {(c["sentence_id"], c["unit"]): (c["roles"]["object"]["raw"], c["reading"],
             "clean" if c["group"] == "ana" else "supplement", c) for c in review["cases"]}
    for c in review["other_paired_hits"]:
        specs[c["sentence_id"], c["unit"]] = (c["object_candidate"], c["exclusion"], "attachment_control", {})
    specs.update({key: (*value, {}) for key, value in NEAR.items()})
    audit = read_json(P162 / "split-audit.json")
    train = set(audit["documents"]["train"]) - set(review["scope"]["prior_documents"])
    plan = read_json(ROOT / "results_architecture_p21/document-plan.json")
    blocked = (set(audit["blocked_contexts"]) | set(plan["excluded_external_context_signatures"])
               | set(plan["excluded_cross_inner_context_signatures"]))
    meta = {uid(m): m for m in records(META) if uid(m) in specs}
    ids = {i for i, _ in specs}
    sentences = {r["id"]: r for r in records(SOURCE) if r["id"] in ids}
    pending, wanted = [], set()
    for (sid, unit), (word, note, group, saved) in specs.items():
        m, s = meta[sid, unit], sentences[sid]
        ctx, bounds, _ = source_view(s["tokens"])
        u = ctx.units[unit]
        words = list(ctx.words(u))
        gold = s["tokens"][m["token"]]
        if (m["inner_group"] != 0 or m["document"] not in train or m["document"] != s["document"] or
            signature(ctx) != m["context_signature"] or m["context_signature"] in blocked or
            m["label_origin"] != "EXACT_WORD" or bounds[m["token"]][2] != unit or
            m["context_index"] != u.index or not (word == words[u.index] == m["raw"] == gold["raw"]) or
            gold["quality_status"] != "ORIGINAL" or gold["original_gold"] != gold["gold"] or
            source_path(gold["gold"])["key"] != m["gold_key"]):
            raise ValueError(f"TRAIN kaynak uyuşmazlığı: {sid}/{unit}")
        options = [p for p in pairs(m["keys"]) if m["gold_key"] in p.values()]
        if len(options) != 1:
            raise ValueError(f"Hedefte tek eşleşen tam yol çifti bekleniyor: {sid}/{unit}")
        pair, = options
        lo = max(0, u.index - 3)
        local = words[lo:u.index + 4]
        row = {"id": sid, "unit": unit, "document": s["document"], "split": "train", "group": group,
               "words": local, "index": u.index - lo, "pair": pair, "note": note,
               "side": "acc" if pair["acc"] == m["gold_key"] else "poss"}
        if saved:
            if saved["context_signature"] != signature(ctx) or saved["same_root_target_pair"] != {
                    k: json.loads(v) for k, v in pair.items()}:
                raise ValueError(f"İnceleme ve kaynak ayrışıyor: {sid}")
            row.update(prior_bonus=saved["p171_local_bonus_before"], prior_withheld=saved["p171_withheld"])
            triple = {}
            for role in ("subject", "object", "predicate"):
                token = saved["roles"][role]["token_index"]
                src = s["tokens"][token]
                if src["gold"] != saved["roles"][role]["original_gold"]:
                    raise ValueError(f"Kaynak yol değişmiş: {sid}/{token}")
                triple[role + "_key"] = source_path(src["gold"])["key"]
                triple[role + "_index"] = ctx.units[bounds[token][2]].index - lo
            row["source_triple"] = triple
        wanted.update(local)
        pending.append((row, set(m["keys"])))
    by_word = {}
    for file in (CACHE, DELTA):
        for item in records(file):
            word = item["raw"]
            if word in wanted and (file == DELTA or not affected(word)):
                if not item["search_complete"]:
                    raise ValueError("Eksik aday araması: " + word)
                by_word[word] = sorted({p["key"] for p in item["paths"]})
    for row, target_keys in pending:
        inv = [by_word[w] if any(ch.isalnum() for ch in w) else [] for w in row["words"]]
        if set(inv[row["index"]]) != target_keys:
            raise ValueError("TRAIN hedef envanteri değişmiş")
        yield {**row, "keys": inv}
