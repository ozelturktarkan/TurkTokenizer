"""Post-run diagnostic: does C3 follow the deliberately wrong donor's ownership?"""
import collections
import csv
import json
from pathlib import Path
import sys

BASE = Path(__file__).resolve().parent
P145 = BASE.parent / "p145_ufakzeka"
sys.path.insert(0, str(P145))
from train import normalize


def main():
    rows = [json.loads(s) for s in (P145 / "data/dev.jsonl").read_text(encoding="utf8").splitlines()]
    references = {r["id"]: r for r in rows}
    by_context = {}
    for row in rows:
        by_context.setdefault(row["context_id"], {})[row["field"]] = row["answer"]
    results = []
    for seed in (145, 146, 147):
        source = P145 / f"runs/p146-pilot-{seed}-20261126/C3/shuffled.json"
        predictions = json.loads(source.read_text(encoding="utf8"))["predictions"]
        owners = []
        for prediction in predictions:
            if prediction["field"] != "owner":
                continue
            donor = by_context[prediction["evidence_donor"]]["owner"]
            assert donor != prediction["reference"]
            owners.append({"id": prediction["id"], "text": references[prediction["id"]]["text"],
                           "reference": prediction["reference"], "donor_reference": donor,
                           "answer": prediction["answer"],
                           "followed_donor": normalize(prediction["answer"]) == normalize(donor),
                           "correct_context": prediction["correct"]})
        results.append({"seed": seed, "n": len(owners),
                        "correct_context": sum(r["correct_context"] for r in owners),
                        "followed_donor": sum(r["followed_donor"] for r in owners), "rows": owners})
    with (BASE / "errors.csv").open(encoding="utf-8-sig", newline="") as f:
        errors = list(csv.DictReader(f))
    counts = collections.Counter((r["arm"], r["field"]) for r in errors)
    report = {"status": "POST_RUN_DESCRIPTIVE_DIAGNOSTIC", "primary_scoring_unchanged": True,
              "scope": "The entire evidence block (morphology AND roles) was rotated; not an isolated role-only intervention",
              "ownership": results,
              "primary_error_counts": [{"arm": a, "field": f, "n": n} for (a, f), n in sorted(counts.items())]}
    with (BASE / "donor-following.json").open("x", encoding="utf8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    print(json.dumps({"ownership": [{k: v for k, v in r.items() if k != "rows"} for r in results],
                      "errors": report["primary_error_counts"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
