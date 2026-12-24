"""P123 paired document-cluster statistics; no model or training imports.

Wiki is the sole primary dataset. TQuAD is descriptive regression data.
The sole output is results/quality-summary.json, created exclusively.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import random
import statistics

PYBASE = Path(__file__).resolve().parents[1]
ARMS = ("plain", "morph", "surface", "shuffle")
SEEDS = (17, 29, 43)
CONTROLS = ("plain", "surface", "shuffle", "base")
DATASETS = ("wiki", "tquad")
REPLICATES = 10000
BOOTSTRAP_SEED = 123606
QUANTILES = (0.00625, 0.99375)
MIN_GROUPS = 30


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_json(path):
    with Path(path).open(encoding="utf-8-sig") as handle:
        return json.load(handle)


def sha256(path):
    value = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1048576), b""):
            value.update(chunk)
    return value.hexdigest()


def integer(value, label, minimum=0):
    require(type(value) is int and value >= minimum, f"invalid integer {label}")
    return value


def number(value, label):
    require(type(value) in (int, float) and math.isfinite(value) and value >= 0,
            f"invalid finite nonnegative number {label}")
    return float(value)


def same_number(actual, expected, label):
    require(math.isclose(actual, expected, rel_tol=1e-12, abs_tol=1e-8),
            f"aggregate mismatch {label}: {actual} != {expected}")


def canonical_id(value):
    require(type(value) in (str, int), "record ID must be a string or integer")
    require(not isinstance(value, str) or bool(value), "empty record ID")
    return json.dumps(value, ensure_ascii=False, allow_nan=False)


def validate_protocol(protocol):
    require(protocol.get("stage") == "P123", "wrong protocol stage")
    require(tuple(protocol["arms"]) == ARMS, "arms changed")
    require(tuple(protocol["seeds"]) == SEEDS, "training seeds changed")
    settings = protocol["statistics"]
    require(settings["bootstrap_replicates"] == REPLICATES, "replicate count changed")
    require(settings["bootstrap_seed"] == BOOTSTRAP_SEED, "bootstrap seed changed")
    require(settings["comparisons"] == [f"morph vs {a}" for a in CONTROLS],
            "comparison family changed")
    require(len(settings["quantiles"]) == 2 and all(
        math.isclose(a, b, rel_tol=0, abs_tol=1e-15)
        for a, b in zip(settings["quantiles"], QUANTILES)), "quantiles changed")
    require(protocol["evaluation"]["min_groups_for_directional_gate"] == MIN_GROUPS,
            "minimum group count changed")


def expected_records(data):
    """Validate frozen input manifest without importing a tokenizer or model."""
    require(isinstance(data, list) and bool(data), "empty evaluation manifest")
    expected = {}
    for row in data:
        require(isinstance(row, dict), "non-object evaluation manifest row")
        dataset = row["dataset"]
        require(dataset in DATASETS, f"unknown manifest dataset {dataset}")
        key = (dataset, canonical_id(row["id"]))
        require(key not in expected, f"duplicate manifest dataset/ID {key}")
        require(isinstance(row["group"], str) and bool(row["group"].strip()),
                f"invalid manifest group {key}")
        require(isinstance(row["text"], str) and isinstance(row["ids"], list),
                f"invalid manifest text/token IDs {key}")
        require(all(type(token) is int and token >= 0 for token in row["ids"]),
                f"invalid manifest token ID {key}")
        byte_count, tokens = len(row["text"].encode("utf-8")), len(row["ids"])
        require((byte_count == 0) == (tokens == 0), f"empty manifest content mismatch {key}")
        expected[key] = dict(id=row["id"], dataset=dataset, group=row["group"],
                             content_bytes=byte_count, content_tokens=tokens)
    require({key[0] for key in expected} == set(DATASETS), "missing manifest wiki/TQuAD dataset")
    return expected


def validate_records(evaluation, arm, seed):
    label = f"{arm}-{seed}"
    require(evaluation["arm"] == arm and type(evaluation["seed"]) is int
            and evaluation["seed"] == seed, f"wrong arm/seed {label}")
    if "status" in evaluation:
        require(evaluation["status"] == "PASS", f"non-PASS evaluation {label}")
    if "auxiliary_head_calls" in evaluation:
        require(evaluation["auxiliary_head_calls"] == 0,
                f"auxiliary inference calls {label}")
    rows = evaluation["records"]
    require(isinstance(rows, list) and bool(rows), f"empty records {label}")
    records = {}
    for row in rows:
        require(isinstance(row, dict), f"non-object record {label}")
        dataset = row["dataset"]
        require(dataset in DATASETS, f"unknown dataset {label}:{dataset}")
        key = (dataset, canonical_id(row["id"]))
        require(key not in records, f"duplicate dataset/ID {label}:{key}")
        group = row["group"]
        require(isinstance(group, str) and bool(group.strip()), f"invalid group {label}:{key}")
        count_bytes = integer(row["content_bytes"], f"{label}:{key}:bytes")
        tokens = integer(row["content_tokens"], f"{label}:{key}:tokens")
        correct = integer(row["content_correct"], f"{label}:{key}:correct")
        require(correct <= tokens, f"top1 overflow {label}:{key}")
        nll = number(row["content_nll"], f"{label}:{key}:NLL")
        eos = number(row["eos_nll"], f"{label}:{key}:EOS NLL")
        require(tokens > 0 or nll == 0, f"content NLL without targets {label}:{key}")
        require((count_bytes == 0) == (tokens == 0), f"empty content mismatch {label}:{key}")
        records[key] = dict(id=row["id"], dataset=dataset, group=group,
                            content_bytes=count_bytes, content_tokens=tokens,
                            content_correct=correct, content_nll=nll, eos_nll=eos)
    require({k[0] for k in records} == set(DATASETS), f"missing wiki/TQuAD dataset {label}")
    return records


def verify_identities(records, reference, label):
    require(set(records) == set(reference), f"missing/extra evaluation IDs {label}")
    fields = ("id", "dataset", "group", "content_bytes", "content_tokens")
    for key, row in records.items():
        require(all(row[field] == reference[key][field] for field in fields),
                f"record identity/count mismatch {label}:{key}")


def aggregate(records, dataset, seed):
    rows = [records[key] for key in sorted(records) if key[0] == dataset]
    byte_count = sum(row["content_bytes"] for row in rows)
    tokens = sum(row["content_tokens"] for row in rows)
    nll = math.fsum(row["content_nll"] for row in rows)
    eos = math.fsum(row["eos_nll"] for row in rows)
    correct = sum(row["content_correct"] for row in rows)
    require(byte_count > 0 and tokens > 0 and nll > 0, f"zero aggregate {dataset}/{seed}")
    return dict(seed=seed, documents=len(rows), content_bytes=byte_count,
                content_tokens=tokens, content_nll=nll, eos_nll=eos,
                content_correct=correct, content_bits_per_byte=nll / math.log(2) / byte_count,
                content_top1_accuracy=correct / tokens)


def linear_quantile(ordered, q):
    index = (len(ordered) - 1) * q
    lower, upper = math.floor(index), math.ceil(index)
    return ordered[lower] + (ordered[upper] - ordered[lower]) * (index - lower)


def dataset_statistics(all_records, reference, dataset, primary):
    arms = {}
    for arm in (*ARMS, "base"):
        seeds = (0,) if arm == "base" else SEEDS
        values = [aggregate(all_records[arm][seed], dataset, seed) for seed in seeds]
        arms[arm] = dict(per_seed=values,
                         mean_content_nll=statistics.fmean(x["content_nll"] for x in values),
                         mean_content_bits_per_byte=statistics.fmean(x["content_bits_per_byte"] for x in values),
                         mean_content_top1_accuracy=statistics.fmean(x["content_top1_accuracy"] for x in values),
                         mean_eos_nll=statistics.fmean(x["eos_nll"] for x in values),
                         fixed_unadapted_reference=(arm == "base"))
    grouped = {}
    for key, row in reference.items():
        if key[0] == dataset:
            grouped.setdefault(row["group"], []).append(key)
    group_rows = []
    for group in sorted(grouped):
        keys = sorted(grouped[group])
        byte_count = sum(reference[k]["content_bytes"] for k in keys)
        tokens = sum(reference[k]["content_tokens"] for k in keys)
        require(byte_count > 0 and tokens > 0, f"empty group {dataset}:{group}")
        losses = {}
        for arm in (*ARMS, "base"):
            seeds = (0,) if arm == "base" else SEEDS
            losses[arm] = statistics.fmean(math.fsum(all_records[arm][s][k]["content_nll"]
                                                    for k in keys) for s in seeds)
        require(all(losses[a] > 0 for a in CONTROLS), f"zero control group NLL {dataset}:{group}")
        group_rows.append(dict(group=group, documents=len(keys), content_bytes=byte_count,
                               content_tokens=tokens, seed_mean_content_nll=losses))
    nll_by_group = {a: [g["seed_mean_content_nll"][a] for g in group_rows]
                    for a in (*ARMS, "base")}
    for arm, values in nll_by_group.items():
        same_number(math.fsum(values), arms[arm]["mean_content_nll"], f"group sum {dataset}:{arm}")
    samples = {a: [] for a in CONTROLS}
    if primary:
        rng = random.Random(BOOTSTRAP_SEED)
        population = range(len(group_rows))
        # One shared draw per replicate for all arms and seeds, including fixed base.
        # Identical byte denominators cancel in each paired relative BPB reduction.
        for _ in range(REPLICATES):
            indices = rng.choices(population, k=len(group_rows))
            sums = {a: math.fsum(nll_by_group[a][i] for i in indices)
                    for a in (*ARMS, "base")}
            for arm in CONTROLS:
                samples[arm].append((sums[arm] - sums["morph"]) / sums[arm])
    enough_groups = len(group_rows) >= MIN_GROUPS
    comparisons = {}
    for arm in CONTROLS:
        baseline = arms[arm]["mean_content_nll"]
        point = (baseline - arms["morph"]["mean_content_nll"]) / baseline
        interval = [linear_quantile(sorted(samples[arm]), q) for q in QUANTILES] if primary else None
        seed_gains = []
        for index, seed in enumerate(SEEDS):
            base_value = arms[arm]["per_seed"][0 if arm == "base" else index]
            morph_value = arms["morph"]["per_seed"][index]
            require(morph_value["seed"] == seed and base_value["seed"] == (0 if arm == "base" else seed),
                    "unpaired training seed")
            seed_gains.append(dict(seed=seed, control_seed=base_value["seed"],
                                   relative_bpb_reduction=(base_value["content_nll"] - morph_value["content_nll"])
                                   / base_value["content_nll"]))
        positive = all(x["relative_bpb_reduction"] > 0 for x in seed_gains)
        threshold = 0.0 if arm == "base" else 0.01
        lower_pass = interval[0] > threshold if primary else None
        comparisons[f"morph_vs_{arm}"] = dict(
            relative_bpb_reduction=point, bootstrap_ci=interval,
            individual_seed_reductions=seed_gains,
            all_three_seed_directions_positive=positive,
            minimum_relative_gain=threshold, ci_lower_exceeds_threshold=lower_pass,
            meaningful_gate_passed=(enough_groups and positive and lower_pass) if primary else None,
            primary=primary)
    representative = arms["plain"]["per_seed"][0]
    return dict(dataset=dataset, primary=primary,
                evaluation=dict(documents=representative["documents"], title_groups=len(group_rows),
                                content_bytes=representative["content_bytes"],
                                content_tokens=representative["content_tokens"],
                                minimum_group_count=MIN_GROUPS,
                                minimum_group_gate_passed=enough_groups,
                                metric="total content NLL / ln(2) / exact original UTF-8 bytes; EOS excluded"),
                arms=arms, comparisons=comparisons, title_aggregates=group_rows,
                meaningful_gate_passed=all(x["meaningful_gate_passed"] for x in comparisons.values()) if primary else None,
                interpretation="primary preregistered comparison" if primary else
                "previously used TQuAD regression; descriptive only, no acceptance gate or new independent claim")


def run(base=None):
    base = Path(base).resolve() if base is not None else PYBASE
    output = base / "results" / "quality-summary.json"
    require(not output.exists(), f"output already exists: {output}")
    protocol_path = base / "controls" / "protocol.json"
    protocol = read_json(protocol_path)
    validate_protocol(protocol)
    inputs = {"controls/protocol.json": sha256(protocol_path)}
    manifest_path = base / "data" / "eval.json"
    data_hash = sha256(manifest_path)
    reference = expected_records(read_json(manifest_path))
    inputs["data/eval.json"] = data_hash
    all_records = {a: {} for a in (*ARMS, "base")}
    provenance, optional_metadata = {}, []
    for arm in (*ARMS, "base"):
        for seed in ((0,) if arm == "base" else SEEDS):
            path = base / "results" / f"eval-{arm}-{seed}.json"
            evaluation = read_json(path)
            inputs[path.relative_to(base).as_posix()] = sha256(path)
            records = validate_records(evaluation, arm, seed)
            require(evaluation.get("data_sha256") == data_hash,
                    f"evaluation data hash differs from frozen manifest {arm}-{seed}")
            verify_identities(records, reference, f"{arm}-{seed}")
            all_records[arm][seed] = records
            meta = {k: evaluation[k] for k in ("data_sha256", "precision", "device",
                                               "checkpoint", "checkpoint_sha256",
                                               "auxiliary_head_calls", "config") if k in evaluation}
            has_checkpoint = "checkpoint" in meta or "checkpoint_sha256" in meta
            require(has_checkpoint or arm == "base", f"missing trained checkpoint provenance {arm}-{seed}")
            if has_checkpoint:
                require("checkpoint" in meta and "checkpoint_sha256" in meta,
                        f"incomplete checkpoint provenance {arm}-{seed}")
                checkpoint = Path(meta["checkpoint"])
                if not checkpoint.is_absolute():
                    checkpoint = base / checkpoint
                require(checkpoint.is_file() and sha256(checkpoint) == meta["checkpoint_sha256"],
                        f"checkpoint hash mismatch {arm}-{seed}")
            provenance[f"{arm}-{seed}"] = {**meta, "evaluation_sha256": inputs[path.relative_to(base).as_posix()]}
            optional_metadata.append(meta)
    # If evaluator metadata is provided, all 13 outputs must provide it consistently.
    for field in ("data_sha256", "precision"):
        present = [field in x for x in optional_metadata]
        if any(present):
            require(all(present), f"partial {field} metadata")
            first = optional_metadata[0][field]
            require(all(x[field] == first for x in optional_metadata), f"inconsistent {field}")
    wiki = dataset_statistics(all_records, reference, "wiki", True)
    tquad = dataset_statistics(all_records, reference, "tquad", False)
    passed = wiki["meaningful_gate_passed"]
    result = dict(stage="P123", status="PASS", meaningful_gate_passed=passed,
                  decision="pre_registered_mechanism_gate_passed" if passed else "pre_registered_mechanism_gate_not_demonstrated",
                  primary_dataset="wiki", evaluation=wiki["evaluation"], arms=wiki["arms"],
                  comparisons=wiki["comparisons"], title_aggregates=wiki["title_aggregates"],
                  secondary={"tquad": tquad},
                  statistics=dict(replicates=REPLICATES, seed=BOOTSTRAP_SEED,
                                  generator="Python random.Random (MT19937), choices with replacement",
                                  unit="document/title group paired across all arms and seeds",
                                  training_seeds=list(SEEDS), training_seed_resampling=False,
                                  conditional_on_fixed_training_seeds=True,
                                  seed_aggregation="arithmetic mean NLL before group resampling; fixed base evaluated once",
                                  ci_percent=98.75, quantiles=list(QUANTILES), family_size=4,
                                  nominal_bonferroni_family_confidence=0.95,
                                  quantile_method="linear interpolation at (replicates-1)*q",
                                  thresholds={a: 0.0 if a == "base" else 0.01 for a in CONTROLS},
                                  primary_family_only=True),
                  validation=dict(evaluation_files=13, identical_id_group_byte_token_records=True,
                                  raw_aggregates_recomputed=True, separate_primary_and_regression=True,
                                  external_source_manifest_verified=True,
                                  data_hash_identical_and_verified=True,
                                  checkpoint_hashes_verified_when_present=True,
                                  trained_checkpoint_hashes_verified=True,
                                  source_record_validation_scope="All 13 outputs match frozen data/eval.json by dataset, ID, group, exact UTF-8 byte length and input token count; tokenizer is not rerun"),
                  input_sha256=inputs, model_provenance=provenance,
                  general_bpe_superiority_demonstrated=False,
                  claim_scope="Fixed Qwen base/LoRA/data-budget auxiliary-training pilot; original BPE retained at inference",
                  limits=["Intervals are approximate group-bootstrap intervals conditional on three training seeds.",
                          "Wiki was held out from this adaptation; absence from model pretraining is not established.",
                          "Previously used TQuAD is regression only and cannot rescue the primary gate.",
                          "Equal dimensions and event masks do not guarantee equal auxiliary task difficulty or label density.",
                          "Teacher features and any synthetic probes are not independent human morphological gold.",
                          "No inference tokenizer reduction, general Turkish understanding, or 12B/27B equivalence follows."])
    # Refuse to overwrite any previous result, including in a concurrent invocation.
    serialized = json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    with output.open("x", encoding="utf-8") as handle:
        handle.write(serialized)
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", type=Path)
    args = parser.parse_args(argv)
    result = run(args.base)
    print(json.dumps({"status": result["status"], "meaningful_gate_passed": result["meaningful_gate_passed"],
                      "groups": result["evaluation"]["title_groups"],
                      "comparisons": result["comparisons"]}, ensure_ascii=False, allow_nan=False), flush=True)
    return result


if __name__ == "__main__":
    main()
