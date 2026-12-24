"""Audit and compare all preregistered P146 runs; never select the best seed."""
import csv
import hashlib
import json
import math
from pathlib import Path
import statistics
import sys

BASE = Path(__file__).resolve().parent
P145 = BASE.parent / "p145_ufakzeka"
PROJECT = BASE.parents[1]
sys.path[:0] = [str(P145), str(PROJECT)]
from train import normalize, verify_inputs

ARMS = ("C0", "C1", "C2", "C3")
SEEDS = (145, 146, 147)
FIELDS = ("owner", "giver", "recipient", "event")


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def lines(path):
    return [json.loads(s) for s in Path(path).read_text(encoding="utf8").splitlines() if s.strip()]


def sha(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def save(path, value):
    with Path(path).open("x", encoding="utf8") as f:
        json.dump(value, f, ensure_ascii=False, indent=2)


def describe(values):
    return {"values": values, "mean": statistics.mean(values), "min": min(values), "max": max(values),
            "sample_sd": statistics.stdev(values) if len(values) > 1 else 0.0}


def audited_predictions(path, references):
    result = read(path)
    predictions = {r["id"]: r for r in result["predictions"]}
    assert len(predictions) == len(result["predictions"]) == len(references) == 112, path
    assert set(predictions) == set(references)
    for ident, row in predictions.items():
        reference = references[ident]
        assert row["reference"] == reference["answer"]
        assert row["field"] == reference["field"] and row["family"] == reference["family"]
        assert row["context_id"] == reference["context_id"]
        assert row["correct"] == (normalize(row["answer"]) == normalize(reference["answer"]))
    correct = sum(r["correct"] for r in predictions.values())
    assert correct == result["metrics"]["exact"] and result["metrics"]["count"] == 112
    return result, predictions


def main():
    execution = read(BASE / "execution-summary.json")
    assert execution["status"] == "COMPLETE"
    prereg = read(BASE / "preregister.json")
    for name, expected in prereg["source_sha256"].items():
        assert sha(PROJECT / name) == expected, name
    lock, model, data = verify_inputs()
    reference_rows = lines(P145 / "data/dev.jsonl")
    references = {r["id"]: r for r in reference_rows}
    assert len(references) == 112
    contexts = {r["context_id"] for r in reference_rows}
    families = {r["family"] for r in reference_rows}
    ref_by_context = {}
    for row in reference_rows:
        ref_by_context.setdefault(row["context_id"], {})[row["field"]] = row["answer"]
    assert len(contexts) == 40 and len(families) == 6
    records, predictions, before, diagnostics, input_hashes = [], {}, {}, {}, {}
    for seed in SEEDS:
        run = P145 / "runs" / prereg["run_names"][str(seed)]
        summary = read(run / "summary.json")
        assert summary["status"] == "COMPLETE" and summary["steps_per_arm"] == 128
        assert summary["seed"] == seed and summary["arms"] == list(ARMS)
        assert summary["purpose"] == "SYNTHETIC_DEVELOPMENT_PILOT"
        assert set(summary["evaluated_ids"]) == set(references)
        assert summary["p21_verified_after"] and summary["tokenizer_unchanged"]
        assert summary["train_script_sha256"] == sha(P145 / "train.py")
        arm_summaries = [summary["results"][arm] for arm in ARMS]
        for field in ("initial_adapter_sha256", "trainable_parameters", "supervised_train_tokens", "padded_train_positions"):
            assert len({r[field] for r in arm_summaries}) == 1, (seed, field)
        input_hashes[str(seed)] = {"summary_sha256": sha(run / "summary.json"),
                                 "train_order_sha256": summary["train_order_sha256"]}
        for arm in ARMS:
            details = summary["results"][arm]
            assert details["frozen_base_verified"] and details["base_parameters"] == 182492928
            assert details["trainable_parameters"] == 5210112
            assert details["initial_adapter_sha256"] != details["final_adapter_sha256"]
            assert details["padded_train_positions"] == 128 * 8 * 512
            training = lines(run / arm / "losses.jsonl")
            assert [r["step"] for r in training] == list(range(1, 129))
            assert all(math.isfinite(r["loss"]) and math.isfinite(r["gradient_norm"]) for r in training)
            normal, preds = audited_predictions(run / arm / "after.json", references)
            prior, prior_preds = audited_predictions(run / arm / "before.json", references)
            predictions[seed, arm] = preds
            before[seed, arm] = prior_preds
            metrics = normal["metrics"]
            record = {"seed": seed, "arm": arm, "exact": metrics["exact"], "n": 112,
                      "accuracy_percent": 100 * metrics["exact"] / 112,
                      "before_exact": prior["metrics"]["exact"],
                      "all_correct_contexts": metrics["all_correct_contexts"],
                      "all_correct_families": metrics["all_correct_families"],
                      "owner_as_recipient_errors": metrics["owner_as_recipient_errors"],
                      "ambiguous_owner_exact": metrics["ambiguous_owner"]["exact"],
                      "ambiguous_owner_n": metrics["ambiguous_owner"]["n"],
                      "unstated_owner_exact": metrics["unstated_owner"]["exact"],
                      "unstated_owner_n": metrics["unstated_owner"]["n"],
                      "truncated": metrics["truncated"], "training_seconds": details["training_seconds"],
                      "evaluation_seconds": metrics["seconds"], "peak_allocated_GiB": details["peak_allocated_GiB"],
                      "active_train_tokens": details["active_train_tokens"],
                      "supervised_train_tokens": details["supervised_train_tokens"],
                      "mean_input_tokens": statistics.mean(r["input_tokens"] for r in preds.values()),
                      "last_loss": details["loss_last"]}
            for field in FIELDS:
                record[field + "_exact"] = metrics["by_field"][field]["exact"]
                record[field + "_n"] = metrics["by_field"][field]["n"]
            for variant in ("removed", "shuffled") if arm != "C0" else ():
                diagnostic, diag_preds = audited_predictions(run / arm / (variant + ".json"), references)
                diagnostics[seed, arm, variant] = diag_preds
                record[variant + "_exact"] = diagnostic["metrics"]["exact"]
                record[variant + "_truncated"] = diagnostic["metrics"]["truncated"]
            records.append(record)
    # Zero-initialized LoRA must reproduce the same original model predictions across seeds.
    for arm in ARMS:
        assert all([(i, before[seed, arm][i]["answer"]) for i in sorted(references)] ==
                   [(i, before[145, arm][i]["answer"]) for i in sorted(references)] for seed in SEEDS)
    aggregates = {}
    for arm in ARMS:
        group = [r for r in records if r["arm"] == arm]
        numeric = [k for k, v in group[0].items() if isinstance(v, (int, float)) and k != "seed"]
        aggregates[arm] = {key: describe([r[key] for r in group]) for key in numeric}
    contrasts = {}
    for left, right in (("C1", "C0"), ("C2", "C1"), ("C3", "C2"), ("C2", "C0"), ("C3", "C0")):
        paired = []
        for seed in SEEDS:
            wins = sum(predictions[seed, left][i]["correct"] and not predictions[seed, right][i]["correct"] for i in references)
            losses = sum(not predictions[seed, left][i]["correct"] and predictions[seed, right][i]["correct"] for i in references)
            paired.append({"seed": seed, "wins": wins, "losses": losses, "ties": 112 - wins - losses,
                           "difference_percentage_points": (wins - losses) * 100 / 112})
        contrasts[left + "-" + right] = {"paired": paired,
                                         "difference_pp": describe([r["difference_percentage_points"] for r in paired])}
    # Shuffling may preserve the answer to a particular question. Quantify that before interpreting it.
    shuffle_audit = {}
    for arm in ARMS[1:]:
        rows = []
        for seed in SEEDS:
            for field in FIELDS:
                same, changed, unavailable = [], [], []
                for ident, row in diagnostics[seed, arm, "shuffled"].items():
                    if row["field"] != field:
                        continue
                    donor = ref_by_context.get(row["evidence_donor"], {}).get(field)
                    (unavailable if donor is None else same if donor == row["reference"] else changed).append(ident)
                rows.append({"seed": seed, "field": field, "same_reference": len(same),
                             "different_reference": len(changed), "missing_donor_field": len(unavailable),
                             "normal_exact_on_changed": sum(predictions[seed, arm][i]["correct"] for i in changed),
                             "shuffled_exact_on_changed": sum(diagnostics[seed, arm, "shuffled"][i]["correct"] for i in changed)})
        shuffle_audit[arm] = rows
    failure_rows = []
    for seed in SEEDS:
        for arm in ARMS:
            for ident, prediction in predictions[seed, arm].items():
                if not prediction["correct"]:
                    failure_rows.append({"seed": seed, "arm": arm, "id": ident, "field": prediction["field"],
                                         "text": references[ident]["text"], "question": references[ident]["question"],
                                         "reference": prediction["reference"], "answer": prediction["answer"]})
    save(BASE / "comparison.json", {"status": "COMPLETE", "scope": "SYNTHETIC_DEVELOPMENT_ONLY",
                                    "n_distinct_questions": 112, "n_distinct_contexts": 40, "n_dev_families": 6,
                                    "seeds": list(SEEDS), "records": records, "aggregates": aggregates,
                                    "contrasts": contrasts, "shuffle_audit": shuffle_audit,
                                    "input_hashes": input_hashes, "execution": execution,
                                    "p21_verified_files": len(lock["files_sha256"]),
                                    "original_model_predictions_identical_across_seeds": True,
                                    "same_initialization_within_seed": True,
                                    "symbolic_resolver_exact": data["stats"]["dev"]["resolver_exact"]})
    columns = list(dict.fromkeys(k for row in records for k in row))
    with (BASE / "comparison.csv").open("x", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=columns); writer.writeheader(); writer.writerows(records)
    with (BASE / "errors.csv").open("x", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["seed", "arm", "id", "field", "text", "question", "reference", "answer"])
        writer.writeheader(); writer.writerows(failure_rows)
    for arm in ARMS:
        print(arm, "correct", aggregates[arm]["exact"]["values"], "mean %", round(aggregates[arm]["accuracy_percent"]["mean"], 3))
    print("contrasts", json.dumps({k: v["difference_pp"] for k, v in contrasts.items()}))
    print("P21 verified", len(lock["files_sha256"]), "errors", len(failure_rows))


if __name__ == "__main__":
    main()
