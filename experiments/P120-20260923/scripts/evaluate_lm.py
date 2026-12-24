"""P120 causal LM evaluation; auxiliary head is excluded from inference.

Each content token and EOS is scored exactly once. Nonoverlapping chunks reset
the context at their boundary. This is a fixed-window evaluation protocol, not
a full-document sliding-window likelihood.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import time

import torch
from torch.nn import functional as F
from lm_model import LMConfig, CausalLM


def file_sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def document_chunks(ids, config):
    """Yield (inputs, targets, target_positions) with an audited partition.

    Position 1..N is content and N+1 is EOS in [BOS]+ids+[EOS].
    Keeping absolute target positions prevents special IDs or padding from
    silently changing the content/EOS accounting.
    """
    if any(type(i) is not int or not 0 <= i < config.vocab_size for i in ids):
        raise ValueError("document IDs must be integers inside the vocabulary")
    if any(i in (config.bos_id, config.eos_id, config.pad_id) for i in ids):
        raise ValueError("content IDs may not contain reserved BOS/EOS/PAD")
    seq = [config.bos_id] + ids + [config.eos_id]
    next_position = 1
    target_count = 0
    for start in range(0, len(seq) - 1, config.max_length):
        stop = min(start + config.max_length, len(seq) - 1)
        inputs = seq[start:stop]
        targets = seq[start + 1:stop + 1]
        positions = list(range(start + 1, stop + 1))
        assert 1 <= len(inputs) == len(targets) == len(positions) <= config.max_length
        assert positions[0] == next_position
        assert targets == [seq[p] for p in positions]
        next_position = positions[-1] + 1
        target_count += len(targets)
        yield inputs, targets, positions
    assert target_count == len(ids) + 1
    assert next_position == len(seq)


def chunking_self_checks(config):
    # Pure integer checks, independent of model predictions or evaluation data.
    # Include empty documents and both sides of exact window boundaries.
    usable = next(i for i in range(config.vocab_size)
                  if i not in (config.bos_id, config.eos_id, config.pad_id))
    lengths = sorted(set((0, 1, config.max_length - 1, config.max_length,
                          config.max_length + 1, 2 * config.max_length - 1,
                          2 * config.max_length, 2 * config.max_length + 1)))
    for n in lengths:
        ids = [usable] * n
        chunks = list(document_chunks(ids, config))
        positions = [p for _, _, pp in chunks for p in pp]
        targets = [t for _, tt, _ in chunks for t in tt]
        assert positions == list(range(1, n + 2))
        assert targets == ids + [config.eos_id]
        assert sum(p <= n for p in positions) == n
        assert sum(p == n + 1 for p in positions) == 1
    return lengths


def evaluate(checkpoint, data, batch_size=16, device=None):
    if type(batch_size) is not int or batch_size <= 0:
        raise ValueError("batch_size must be a positive integer")
    checkpoint = Path(checkpoint)
    data = Path(data)
    actual_device = device or ("cuda" if torch.cuda.is_available() else "cpu")
    if str(actual_device).startswith("cuda") and not torch.cuda.is_available():
        raise RuntimeError("CUDA requested but unavailable")
    # Evaluation is float32 throughout; disable reduced-precision TF32 matmuls.
    torch.set_float32_matmul_precision("highest")
    if hasattr(torch.backends, "cuda"):
        torch.backends.cuda.matmul.allow_tf32 = False
    if hasattr(torch.backends, "cudnn"):
        torch.backends.cudnn.allow_tf32 = False

    saved = torch.load(checkpoint, map_location="cpu", weights_only=True)
    for key in ("config", "model", "seed", "arm"):
        if key not in saved:
            raise ValueError(f"checkpoint missing {key}")
    config = LMConfig(**saved["config"])
    if config.max_length > 256:
        raise ValueError("P120 evaluation windows may not exceed 256 tokens")
    chunk_cases = chunking_self_checks(config)
    model = CausalLM(config)
    model.load_state_dict(saved["model"], strict=True)
    assert model.lm_head.weight is model.token_embedding.weight
    model = model.to(device=actual_device, dtype=torch.float32).eval()

    # Prove the auxiliary head is not executed, even if a later model edit
    # accidentally changes return_aux=False behavior.
    aux_calls = [0]
    def count_aux_calls(module, inputs, output):
        aux_calls[0] += 1
    aux_hook = model.aux_head.register_forward_hook(count_aux_calls)

    with data.open(encoding="utf-8-sig") as handle:
        rows = json.load(handle)
    if not isinstance(rows, list) or not rows:
        raise ValueError("evaluation data must be a nonempty list")
    records = []
    chunks = []
    seen_ids = set()
    for i, row in enumerate(rows):
        if not isinstance(row, dict) or not all(k in row for k in ("id", "group", "text", "ids")):
            raise ValueError(f"invalid evaluation record {i}")
        if not isinstance(row["text"], str) or not isinstance(row["ids"], list):
            raise ValueError(f"invalid text/IDs for record {i}")
        serialized_id = json.dumps(row["id"], ensure_ascii=False, sort_keys=True)
        if serialized_id in seen_ids:
            raise ValueError(f"duplicate evaluation ID: {row['id']}")
        seen_ids.add(serialized_id)
        content_tokens = len(row["ids"])
        records.append({
            "id": row["id"], "group": row["group"],
            "bytes": len(row["text"].encode("utf-8")),
            "content_tokens": content_tokens,
            "content_nll_parts": [], "eos_nll_parts": [],
            "content_scored": 0, "eos_scored": 0,
            "content_top1_correct": 0,
        })
        for inputs, targets, positions in document_chunks(row["ids"], config):
            chunks.append((i, inputs, targets, positions))
    if sum(r["bytes"] for r in records) == 0:
        raise ValueError("content bits-per-byte requires nonzero UTF-8 bytes")

    if str(actual_device).startswith("cuda"):
        torch.cuda.synchronize()
    started = time.perf_counter()
    batches = 0
    target_count_observed = 0
    all_chunk_nll_parts = []
    with torch.no_grad():
        for at in range(0, len(chunks), batch_size):
            batch = chunks[at:at + batch_size]
            length = max(len(chunk[1]) for chunk in batch)
            padded_length = min(config.max_length, ((length + 7) // 8) * 8)
            tokens = torch.full((len(batch), padded_length), config.pad_id,
                                dtype=torch.long, device=actual_device)
            targets = torch.full_like(tokens, -100)
            observed = torch.zeros_like(tokens, dtype=torch.bool)
            for j, (_, inputs, target, _) in enumerate(batch):
                n = len(inputs)
                tokens[j, :n] = torch.tensor(inputs, dtype=torch.long,
                                             device=actual_device)
                targets[j, :n] = torch.tensor(target, dtype=torch.long,
                                              device=actual_device)
                observed[j, :n] = True
            output = model(tokens, attention_mask=observed, return_aux=False)
            assert output["aux_logits"] is None
            logits = output["logits"]
            if logits.dtype != torch.float32 or not torch.isfinite(logits).all():
                raise AssertionError("non-finite or non-float32 evaluation logits")
            nll = F.cross_entropy(
                logits.reshape(-1, config.vocab_size), targets.reshape(-1),
                ignore_index=-100, reduction="none",
            ).reshape(targets.shape)
            if not torch.isfinite(nll).all():
                raise AssertionError("non-finite evaluation NLL")
            predicted = logits.argmax(dim=-1)
            nll_cpu = nll.cpu()
            predicted_cpu = predicted.cpu()
            for j, (record_index, inputs, target, positions) in enumerate(batch):
                record = records[record_index]
                n = len(inputs)
                assert positions[-1] <= record["content_tokens"] + 1
                values = nll_cpu[j, :n].tolist()
                predictions = predicted_cpu[j, :n].tolist()
                all_chunk_nll_parts.extend(values)
                target_count_observed += n
                for pos, nll_value, prediction, expected in zip(
                        positions, values, predictions, target):
                    if not math.isfinite(nll_value) or nll_value < 0:
                        raise AssertionError("invalid token NLL")
                    if pos <= record["content_tokens"]:
                        record["content_nll_parts"].append(nll_value)
                        record["content_scored"] += 1
                        record["content_top1_correct"] += int(prediction == expected)
                    else:
                        assert pos == record["content_tokens"] + 1
                        assert expected == config.eos_id
                        record["eos_nll_parts"].append(nll_value)
                        record["eos_scored"] += 1
            batches += 1
    if str(actual_device).startswith("cuda"):
        torch.cuda.synchronize()
    elapsed = time.perf_counter() - started
    aux_hook.remove()
    assert aux_calls[0] == 0

    for record in records:
        assert record.pop("content_scored") == record["content_tokens"]
        assert record.pop("eos_scored") == 1
        record["content_nll"] = math.fsum(record.pop("content_nll_parts"))
        record["eos_nll"] = math.fsum(record.pop("eos_nll_parts"))
        assert 0 <= record["content_top1_correct"] <= record["content_tokens"]
        assert math.isfinite(record["content_nll"]) and math.isfinite(record["eos_nll"])
    content_tokens = sum(r["content_tokens"] for r in records)
    content_nll = math.fsum(r["content_nll"] for r in records)
    eos_nll = math.fsum(r["eos_nll"] for r in records)
    byte_count = sum(r["bytes"] for r in records)
    correct = sum(r["content_top1_correct"] for r in records)
    assert target_count_observed == content_tokens + len(records)
    assert math.isclose(math.fsum(all_chunk_nll_parts), content_nll + eos_nll,
                        rel_tol=1e-12, abs_tol=1e-8)
    bpb = content_nll / (byte_count * math.log(2))
    assert math.isfinite(bpb)
    return {
        "status": "PASS", "arm": saved["arm"], "seed": saved["seed"],
        "checkpoint": str(checkpoint.resolve()),
        "checkpoint_sha256": file_sha256(checkpoint),
        "data": str(data.resolve()), "data_sha256": file_sha256(data),
        "config": config.as_dict(), "device": str(actual_device),
        "torch_version": torch.__version__, "precision": "float32_no_tf32_no_autocast",
        "auxiliary_head_calls": aux_calls[0],
        "parameter_counts": model.parameter_counts(),
        "protocol": {
            "window": config.max_length,
            "context_resets_at_chunk_boundary": True,
            "content_targets_exactly_once": True,
            "eos_targets_per_document": 1,
            "primary_excludes_bos_eos_and_padding": True,
            "byte_denominator": "all original UTF-8 content bytes",
            "padding": "right; round up to multiple of 8, capped at window",
            "chunking_self_check_lengths": chunk_cases,
        },
        "summary": {
            "documents": len(records), "chunks": len(chunks), "batches": batches,
            "bytes": byte_count, "content_tokens": content_tokens,
            "content_nll": content_nll, "eos_nll": eos_nll,
            "eos_tokens": len(records),
            "total_target_tokens": target_count_observed,
            "total_nll_including_eos": content_nll + eos_nll,
            "content_bits_per_byte": bpb,
            "content_top1_correct": correct,
            "content_top1_accuracy": correct / content_tokens if content_tokens else None,
            "elapsed_seconds": elapsed,
        },
        "records": records,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--checkpoint", type=Path, required=True)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--batch-size", type=int, default=16)
    parser.add_argument("--device", default=None)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(args.output)
    result = evaluate(args.checkpoint, args.data, args.batch_size, args.device)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf-8") as handle:
        json.dump(result, handle, ensure_ascii=False, indent=2, allow_nan=False)
        handle.write("\n")
    print(json.dumps({"status": result["status"], "arm": result["arm"],
                      "seed": result["seed"], "summary": result["summary"]},
                     ensure_ascii=False, allow_nan=False), flush=True)
