"""P120 fixed-seed, paired title-cluster quality statistics.

Reads sealed evaluator outputs only. Does not import training code or run models.
The sole output is results/quality-summary.json, created exclusively.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import random
import statistics

ARMS = ("plain", "morph", "surface", "shuffle")
SEEDS = (17, 29, 43)
CONTROLS = ("plain", "surface", "shuffle")
REPLICATES = 10000
BOOTSTRAP_SEED = 20260923
QUANTILES = (0.05 / 6, 1 - 0.05 / 6)
MIN_GROUPS = 30
MIN_GAIN = 0.01


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_json(path):
    with Path(path).open(encoding="utf-8-sig") as handle:
        return json.load(handle)


def sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def record_key(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, allow_nan=False)


def integer(value, label, minimum=0):
    require(type(value) is int and value >= minimum, f"invalid integer {label}")
    return value


def number(value, label, minimum=0.0):
    require(type(value) in (int, float) and math.isfinite(value)
            and value >= minimum, f"invalid finite number {label}")
    return float(value)


def same_number(actual, expected, label):
    actual = number(actual, label)
    require(math.isclose(actual, expected, rel_tol=1e-12, abs_tol=1e-8),
            f"aggregate mismatch {label}: {actual} != {expected}")


def linear_quantile(sorted_values, q):
    """Linear interpolation at (N-1)*q; equivalent to NumPy method='linear'."""
    location = (len(sorted_values) - 1) * q
    lower = math.floor(location)
    upper = math.ceil(location)
    return sorted_values[lower] + (location - lower) * (
        sorted_values[upper] - sorted_values[lower])


def validate_protocol(protocol):
    require(protocol["stage"] == "P120", "wrong protocol stage")
    require(tuple(protocol["arms"]) == ARMS, "arms changed")
    require(tuple(protocol["seeds"]) == SEEDS, "seeds changed")
    settings = protocol["statistics"]
    require(settings["bootstrap_replicates"] == REPLICATES, "bootstrap count changed")
    require(settings["bootstrap_seed"] == BOOTSTRAP_SEED, "bootstrap seed changed")
    require(settings["comparisons"] == [f"morph vs {a}" for a in CONTROLS],
            "comparison family changed")
    require(all(math.isclose(a, b, rel_tol=0, abs_tol=1e-15)
                for a, b in zip(settings["quantiles"], QUANTILES))
            and len(settings["quantiles"]) == 2, "quantiles changed")
    require(protocol["evaluation"]["min_groups_for_directional_gate"] == MIN_GROUPS,
            "minimum group count changed")
    require(protocol["model"]["max_length"] == 256, "window changed")


def expected_records(data):
    require(isinstance(data, list) and data, "empty evaluation data")
    expected = {}
    for row in data:
        require(isinstance(row, dict), "evaluation row is not an object")
        key = record_key(row["id"])
        require(key not in expected, f"duplicate evaluation ID {key}")
        require(isinstance(row["group"], str) and row["group"], "invalid title group")
        require(isinstance(row["text"], str) and isinstance(row["ids"], list),
                "invalid evaluation text/IDs")
        byte_count, tokens = len(row["text"].encode("utf-8")), len(row["ids"])
        require((byte_count == 0) == (tokens == 0), "empty text/token inconsistency")
        expected[key] = {"id": row["id"], "group": row["group"],
                         "bytes": byte_count, "content_tokens": tokens}
    require(sum(r["bytes"] for r in expected.values()) > 0, "zero content bytes")
    require(sum(r["content_tokens"] for r in expected.values()) > 0, "zero tokens")
    return expected


def validate_evaluation(evaluation, arm, seed, expected, data_hash, config, counts):
    label = f"{arm}-{seed}"
    require(evaluation["status"] == "PASS", f"non-PASS evaluation {label}")
    require(evaluation["arm"] == arm and evaluation["seed"] == seed,
            f"wrong arm/seed {label}")
    require(evaluation["data_sha256"] == data_hash, f"data hash mismatch {label}")
    require(evaluation["config"] == config, f"model config mismatch {label}")
    require(evaluation["parameter_counts"] == counts, f"capacity mismatch {label}")
    require(evaluation["precision"] == "float32_no_tf32_no_autocast",
            f"precision mismatch {label}")
    require(evaluation["auxiliary_head_calls"] == 0, f"auxiliary inference {label}")
    ep = evaluation["protocol"]
    require(ep["window"] == 256 and ep["context_resets_at_chunk_boundary"] is True
            and ep["content_targets_exactly_once"] is True
            and ep["eos_targets_per_document"] == 1
            and ep["primary_excludes_bos_eos_and_padding"] is True,
            f"evaluation contract mismatch {label}")
    raw = evaluation["records"]
    require(isinstance(raw, list) and len(raw) == len(expected), f"record count {label}")
    records = {}
    for row in raw:
        key = record_key(row["id"])
        require(key in expected and key not in records, f"unknown/duplicate ID {label}:{key}")
        reference = expected[key]
        require(row["group"] == reference["group"], f"group mismatch {label}:{key}")
        for field in ("bytes", "content_tokens"):
            require(integer(row[field], f"{label}:{key}:{field}") == reference[field],
                    f"content count mismatch {label}:{key}:{field}")
        correct = integer(row["content_top1_correct"], f"{label}:{key}:correct")
        require(correct <= row["content_tokens"], f"top1 count overflow {label}:{key}")
        content_nll = number(row["content_nll"], f"{label}:{key}:content_nll")
        eos_nll = number(row["eos_nll"], f"{label}:{key}:eos_nll")
        require(row["content_tokens"] > 0 or content_nll == 0,
                f"NLL for empty content {label}:{key}")
        records[key] = {**reference, "content_nll": content_nll,
                        "eos_nll": eos_nll, "content_top1_correct": correct}
    require(set(records) == set(expected), f"missing IDs {label}")
    ordered = [records[k] for k in sorted(records)]
    total_bytes = sum(r["bytes"] for r in ordered)
    total_tokens = sum(r["content_tokens"] for r in ordered)
    content_nll = math.fsum(r["content_nll"] for r in ordered)
    eos_nll = math.fsum(r["eos_nll"] for r in ordered)
    correct = sum(r["content_top1_correct"] for r in ordered)
    require(content_nll > 0, f"undefined relative gain from zero NLL {label}")
    bpb = content_nll / (math.log(2) * total_bytes)
    accuracy = correct / total_tokens
    summary = evaluation["summary"]
    integers = {"documents": len(ordered), "bytes": total_bytes,
                "content_tokens": total_tokens, "eos_tokens": len(ordered),
                "total_target_tokens": total_tokens + len(ordered),
                "content_top1_correct": correct,
                "chunks": sum((r["content_tokens"] + 1 + 255) // 256 for r in ordered)}
    for field, value in integers.items():
        require(integer(summary[field], f"{label}:{field}") == value,
                f"summary count mismatch {label}:{field}")
    for field, value in {"content_nll": content_nll, "eos_nll": eos_nll,
                         "total_nll_including_eos": content_nll + eos_nll,
                         "content_bits_per_byte": bpb,
                         "content_top1_accuracy": accuracy}.items():
        same_number(summary[field], value, f"{label}:{field}")
    number(summary["elapsed_seconds"], f"{label}:elapsed")
    result = {"seed": seed, "content_nll": content_nll, "content_bits_per_byte": bpb,
              "bytes": total_bytes, "content_tokens": total_tokens,
              "content_top1_correct": correct, "content_top1_accuracy": accuracy,
              "eos_nll": eos_nll, "eos_tokens": len(ordered),
              "mean_eos_nll": eos_nll / len(ordered)}
    return records, result


def run(base=None):
    base = Path(base) if base is not None else Path(__file__).resolve().parents[1]
    output = base / "results" / "quality-summary.json"
    require(not output.exists(), f"output already exists: {output}")
    protocol_path = base / "controls" / "protocol.json"
    protocol = read_json(protocol_path)
    validate_protocol(protocol)
    data_path = base / "data" / "eval.json"
    data_hash = sha256(data_path)
    expected = expected_records(read_json(data_path))
    inputs = {"controls/protocol.json": sha256(protocol_path), "data/eval.json": data_hash}
    audit_path = base / "data" / "overlap-audit.json"
    require(audit_path.is_file(), "missing overlap audit")
    inputs["data/overlap-audit.json"] = sha256(audit_path)
    all_records, arms, provenance = {}, {}, {}
    reference_config = reference_counts = None
    for arm in ARMS:
        all_records[arm], per_seed = {}, []
        for seed in SEEDS:
            path = base / "results" / f"eval-{arm}-{seed}.json"
            evaluation = read_json(path)
            inputs[path.relative_to(base).as_posix()] = sha256(path)
            if reference_config is None:
                reference_config = evaluation["config"]
                reference_counts = evaluation["parameter_counts"]
                for key, value in protocol["model"].items():
                    if key == "tied_embedding":
                        require(reference_counts[key] is value, "tied embedding contract")
                    else:
                        require(reference_config[key] == value, f"config/protocol {key}")
            records, metrics = validate_evaluation(
                evaluation, arm, seed, expected, data_hash, reference_config, reference_counts)
            checkpoint = Path(evaluation["checkpoint"])
            require(checkpoint.is_file(), f"missing checkpoint {arm}-{seed}")
            require(sha256(checkpoint) == evaluation["checkpoint_sha256"],
                    f"checkpoint hash mismatch {arm}-{seed}")
            provenance[f"{arm}-{seed}"] = {
                "checkpoint": str(checkpoint), "checkpoint_sha256": evaluation["checkpoint_sha256"],
                "evaluation_sha256": inputs[path.relative_to(base).as_posix()],
                "device": evaluation["device"], "precision": evaluation["precision"]}
            all_records[arm][seed] = records
            per_seed.append(metrics)
        arms[arm] = {"per_seed": per_seed,
                     "mean_content_bits_per_byte": statistics.fmean(x["content_bits_per_byte"] for x in per_seed),
                     "mean_content_nll": statistics.fmean(x["content_nll"] for x in per_seed),
                     "mean_content_top1_accuracy": statistics.fmean(x["content_top1_accuracy"] for x in per_seed),
                     "mean_eos_nll": statistics.fmean(x["mean_eos_nll"] for x in per_seed)}
    grouped = {}
    for key, row in expected.items():
        grouped.setdefault(row["group"], []).append(key)
    groups = sorted(grouped)
    group_rows = []
    for group in groups:
        keys = sorted(grouped[group])
        byte_count = sum(expected[k]["bytes"] for k in keys)
        require(byte_count > 0, f"empty title group {group}")
        losses = {arm: statistics.fmean(math.fsum(all_records[arm][seed][k]["content_nll"]
                                                for k in keys) for seed in SEEDS) for arm in ARMS}
        require(all(losses[arm] > 0 for arm in CONTROLS), f"zero control title NLL {group}")
        group_rows.append({"group": group, "documents": len(keys), "bytes": byte_count,
                           "content_tokens": sum(expected[k]["content_tokens"] for k in keys),
                           "seed_mean_content_nll": losses})
    title_nll = {arm: [row["seed_mean_content_nll"][arm] for row in group_rows] for arm in ARMS}
    for arm in ARMS:
        same_number(math.fsum(title_nll[arm]), arms[arm]["mean_content_nll"], f"title sum {arm}")
    # One shared set of title draws for every comparison; never resample tokens,
    # paragraphs, arms, or the three fixed training seeds independently.
    rng = random.Random(BOOTSTRAP_SEED)
    bootstrap = {arm: [] for arm in CONTROLS}
    population = range(len(groups))
    for _ in range(REPLICATES):
        indices = rng.choices(population, k=len(groups))
        sums = {arm: math.fsum(title_nll[arm][i] for i in indices) for arm in ARMS}
        for arm in CONTROLS:
            bootstrap[arm].append((sums[arm] - sums["morph"]) / sums[arm])
    comparisons = {}
    enough_groups = len(groups) >= MIN_GROUPS
    for arm in CONTROLS:
        baseline = arms[arm]["mean_content_nll"]
        point = (baseline - arms["morph"]["mean_content_nll"]) / baseline
        ordered = sorted(bootstrap[arm])
        interval = [linear_quantile(ordered, q) for q in QUANTILES]
        seed_gains = []
        for b, m in zip(arms[arm]["per_seed"], arms["morph"]["per_seed"]):
            require(b["seed"] == m["seed"], "unpaired training seeds")
            seed_gains.append({"seed": b["seed"], "relative_bpb_reduction":
                               (b["content_nll"] - m["content_nll"]) / b["content_nll"]})
        all_positive = all(row["relative_bpb_reduction"] > 0 for row in seed_gains)
        comparisons[f"morph_vs_{arm}"] = {
            "relative_bpb_reduction": point, "bootstrap_ci": interval,
            "individual_seed_reductions": seed_gains,
            "all_three_seed_directions_positive": all_positive,
            "ci_lower_exceeds_one_percent": interval[0] > MIN_GAIN,
            "meaningful_gate_passed": enough_groups and all_positive and interval[0] > MIN_GAIN}
    passed = all(row["meaningful_gate_passed"] for row in comparisons.values())
    result = {
        "stage": "P120", "status": "PASS", "meaningful_gate_passed": passed,
        "evaluation": {"documents": len(expected), "title_groups": len(groups),
                       "content_bytes": sum(r["bytes"] for r in expected.values()),
                       "content_tokens": sum(r["content_tokens"] for r in expected.values()),
                       "minimum_group_count": MIN_GROUPS, "minimum_group_gate_passed": enough_groups,
                       "metric": "total content token NLL / ln(2) / exact original UTF-8 bytes; EOS excluded",
                       "context": protocol["evaluation"]["context"]},
        "arms": arms, "comparisons": comparisons,
        "statistics": {"replicates": REPLICATES, "seed": BOOTSTRAP_SEED,
                       "generator": "Python random.Random (MT19937); choices with replacement",
                       "unit": "normalized title cluster; paired across every arm and seed",
                       "training_seeds": list(SEEDS), "training_seed_resampling": False,
                       "conditional_on_fixed_training_seeds": True,
                       "seed_aggregation": "arithmetic mean content NLL before title resampling",
                       "ci_percent": 100 * (1 - 0.05 / 3), "quantiles": list(QUANTILES),
                       "quantile_method": "linear interpolation at (replicates-1)*q",
                       "family_size": 3, "nominal_bonferroni_family_confidence": 0.95,
                       "minimum_relative_gain": MIN_GAIN,
                       "interpretation": "approximate cluster bootstrap intervals, conditional on three fixed training seeds"},
        "validation": {"evaluation_files": 12, "identical_id_group_byte_token_records": True,
                       "data_hash_identical_and_verified": True, "aggregate_counts_and_nll_verified": True,
                       "checkpoint_hashes_verified": True, "same_core_and_allocated_head_capacity": True,
                       "no_auxiliary_head_executed_at_evaluation": True},
        "config": reference_config, "parameter_counts": reference_counts,
        "title_aggregates": group_rows, "input_sha256": inputs, "model_provenance": provenance,
        "claim_scope": "Small fixed-training causal LM mechanism pilot on external TQuAD context paragraphs; not QA accuracy, general BPE superiority, or 12B/27B equivalence",
        "general_bpe_superiority_demonstrated": False,
        "capacity_note": "Plain has the same core/inference capacity; its unused auxiliary head is not equally supervised active capacity",
        "decision": "pre_registered_mechanism_gate_passed" if passed else "pre_registered_mechanism_gate_not_demonstrated",
    }
    with output.open("x", encoding="utf-8") as handle:
        json.dump(result, handle, ensure_ascii=False, indent=2, allow_nan=False)
        handle.write("\n")
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", type=Path, default=None)
    args = parser.parse_args(argv)
    result = run(args.base)
    print(json.dumps({"status": result["status"], "meaningful_gate_passed": result["meaningful_gate_passed"],
                      "groups": result["evaluation"]["title_groups"],
                      "comparisons": result["comparisons"]}, ensure_ascii=False, allow_nan=False), flush=True)
    return result


if __name__ == "__main__":
    main()