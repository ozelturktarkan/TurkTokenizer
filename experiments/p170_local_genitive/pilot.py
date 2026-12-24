"""Join identical P162/P169 targets, then compare label-blind evidence to the source."""
import gzip
import json
from pathlib import Path

from experiments.p170_local_genitive.evidence import inspect_target, summarize

ROOT = Path(__file__).resolve().parents[2]
BASE = Path(__file__).resolve().parent
P162 = ROOT / "experiments/p162_id_selector/runs/20261127T175648228748Z"
P168 = ROOT / "experiments/p168_noun_guard/runs/20261128T015457838373Z"
P169 = ROOT / "experiments/p169_poss_acc_evidence/runs/20261128T022532563192Z"


def read_json(path):
    return json.loads(path.read_text(encoding="utf8"))


def records(path):
    with gzip.open(path, "rt", encoding="utf8") as stream:
        for line in stream:
            yield json.loads(line)


def uid(row):
    return row["id"], row["unit"]


def measure(cached, previous, documents):
    prior = {}
    for row in previous:
        if uid(row) in prior:
            raise ValueError("Duplicate P169 target")
        prior[uid(row)] = row
    seen, visited, evidence = set(), set(), []
    for row in cached:
        identity = uid(row)
        if identity in seen or row["document"] not in documents:
            raise ValueError("Duplicate target or unexpected document")
        seen.add(identity)
        if identity not in prior:
            continue  # Same preselected family as P169, irrespective of its outcome.
        old = prior[identity]
        for field in ("words", "index", "document", "keys", "gold_key", "source_gold"):
            if row[field] != old[field]:
                raise ValueError(f"Frozen sources disagree at {identity}, {field}")
        words, index, inventories = row["words"], row["index"], row["context_keys"]
        if set(inventories[index]) != set(row["keys"]):
            raise ValueError("Target inventory changed")
        link, choices = inspect_target(words, index, inventories)
        old_pairs = {(p["poss"], p["acc"]) for p in old["evidence"]["pairs"]}
        if {(p["poss"], p["acc"]) for p in choices} != old_pairs:
            raise ValueError(f"P169 candidate population differs at {identity}")
        visited.add(identity)
        for pair in choices:
            side = next((s for s in ("poss", "acc") if pair[s] == row["gold_key"]), "outside")
            previous_word = words[index - 1] if index else None
            evidence.append({
                "id": row["id"], "unit": row["unit"], "document": row["document"],
                "context_signature": old["context_signature"], "words": words, "index": index,
                "left_word": previous_word, "target_word": words[index], "link": link,
                "root": json.loads(pair["poss"])[0], **pair, "reference_side": side,
                "reference_key": row["gold_key"], "target_inventory": row["keys"],
                "target_has_other_paths": len(set(row["keys"])) > 2,
                "p169_reason": old["evidence"]["reason"],
                # Report-only designation of the TRAIN example used to propose P170.
                "design_example": row["id"] == "3.159.16" and
                                  (previous_word, words[index]) == ("kişilerin", "isimleri"),
            })
    if visited != prior.keys():
        raise ValueError("P169 target absent from the frozen ID dataset")
    return evidence, len(seen)


def evaluate(out, tick):
    audit = read_json(P169 / "split-source-audit.json")
    parent_result = read_json(P169 / "result.json")
    docs = {role: set(values) for role, values in audit["documents"].items()}
    if (docs["train"] & docs["heldout"] or audit["exact_cross_role_context_overlap"] or
            not audit["original_labels_revalidated"] or parent_result["state"] != "COMPLETE"):
        raise ValueError("P169 population audit failed")
    reports, review, design, signatures = {}, [], [], {}
    for role, cache_name in (("train", "train-id-choices"), ("heldout", "validation-id-choices")):
        tick("read_" + role)
        rows, n = measure(records(P162 / (cache_name + ".jsonl.gz")),
                          records(P169 / (role + "-evidence.jsonl.gz")), docs[role])
        signatures[role] = {r["context_signature"] for r in rows}
        stats = summarize(rows)
        old = parent_result["roles"][role]["counts"]
        if (n, stats["pairs"], stats["evaluable"]) != (old["rows"], old["pairs"], old["evaluable_pairs"]):
            raise ValueError("Different denominator from P169: " + role)
        reports[role] = {**stats, "targets_screened": n,
                         "p169_decided": old["reference_support"] + old["reference_conflict"]}
        with gzip.open(out / (role + "-pairs.jsonl.gz"), "wt", encoding="utf8") as stream:
            for row in rows:
                stream.write(json.dumps(row, ensure_ascii=False) + "\n")
                if row["preferred"] or row["design_example"]:
                    review.append({"role": role, **row})
                if row["design_example"]:
                    design.append(row)
        if role == "train":
            reports[role]["excluding_design_sentence"] = summarize([r for r in rows if r["id"] != "3.159.16"])
    if signatures["train"] & signatures["heldout"]:
        raise ValueError("Shared target context between roles")
    if not design:
        raise ValueError("Known design example missing from matched population")
    review.sort(key=lambda row: (row["reference_side"] != "acc", row["role"], row["id"], row["unit"]))
    return {"roles": reports, "design_example": design, "review": review}
