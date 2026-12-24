"""Document votes from exact, original TRAIN labels. No evaluation labels enter this table."""
from collections import Counter, defaultdict
from pathlib import Path

from context_p21 import signature, source_view
from morphology_p21 import source_path
from experiments.p180_bulk_admission.run import P25, ROOT, records, read, save
from stable_p21 import digest

BASE = Path(__file__).resolve().parent
TRAIN = ROOT/"results_architecture_p15/repaired-train.jsonl.gz"


def neighbours(words, index):
    for direction, j in (("L",index-1), ("R",index+1)):
        if 0 <= j < len(words) and words[j].isalpha():
            yield "|".join((words[index], direction, words[j]))


def build():
    plan = read(P25/"document-plan.json")
    outside = set(plan["context_by_id"].values())
    excluded_docs = set(plan["dev_documents"] + plan["fit_documents"] + plan["threshold_documents"])
    votes = defaultdict(lambda: defaultdict(set))
    docs = set()
    stats = Counter()
    for row in records(TRAIN):
        doc = row["document"]
        if doc in excluded_docs:
            raise ValueError("TRAIN belgesi değerlendirmede")
        ctx, _, aligned = source_view(row["tokens"])
        if signature(ctx) in outside:
            stats["excluded_sentences"] += 1
            continue
        docs.add(doc)
        for j,t in aligned.items():
            token = row["tokens"][t]
            raw = token["raw"]
            if not raw.isalpha() or token["quality_status"] != "ORIGINAL" or token["gold"] != token["original_gold"]:
                continue
            path = source_path(token["gold"]) if token["gold"] else None
            if not path or "UNSUPPORTED" in path["key"]:
                continue
            u = ctx.units[j]
            for k in (raw, *neighbours(ctx.words(u),u.index)):
                votes[k][doc].add(path["key"])
            stats["training_words"] += 1
    # Split one vote across distinct labels within each document.
    lex = {}
    for k, group in votes.items():
        if len(group) < 2:
            continue
        paths = Counter()
        for keys in group.values():
            for path in sorted(keys):
                paths[path] += 1/len(keys)
        lex[k] = dict(sorted(paths.items()))
    save(BASE/"train-support.json", dict(votes=lex, documents=len(docs), stats=stats,
         train_sha=digest(TRAIN), plan_sha=digest(P25/"document-plan.json")))


if __name__ == "__main__":
    build()
