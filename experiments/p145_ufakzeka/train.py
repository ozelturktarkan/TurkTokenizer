"""Four independently initialized LoRA arms with native BPE and answer-only loss."""
import argparse
from collections import Counter, defaultdict
import gc
import hashlib
import importlib.metadata
import json
import math
import os
from pathlib import Path
import random
import time

from features import BASE, PROJECT, make_prompt

os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"
os.environ["TOKENIZERS_PARALLELISM"] = "false"
os.environ["HF_HOME"] = str(BASE / ".hf-cache")


def sha(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def read(path):
    return json.loads(Path(path).read_text(encoding="utf8"))


def save(path, value):
    with Path(path).open("x", encoding="utf8") as f:
        json.dump(value, f, ensure_ascii=False, indent=2)


def rows(path):
    return [json.loads(line) for line in Path(path).read_text(encoding="utf8").splitlines() if line.strip()]


def normalize(text):
    return " ".join(text.strip().strip('.!?" ').replace("İ", "i").replace("I", "ı").lower().split())


def verify_inputs():
    from stable_p21 import verify_lock, DIRECTORY
    lock = verify_lock()
    data = read(BASE / "data/manifest.json")
    assert sha(DIRECTORY / "lock.json") == data["p21_lock_sha256"]
    assert sha(BASE / "protocol.json") == data["protocol_sha256"]
    for name, expected in data["source_sha256"].items():
        assert sha(BASE / name) == expected, name
    assert sha(BASE / "p143_resolver.py") == data["resolver_sha256"]
    for name, expected in data["files_sha256"].items():
        assert sha(BASE / "data" / name) == expected, name
    model_receipt = read(BASE / "model/receipt.json")
    protocol = read(BASE / "protocol.json")
    assert model_receipt["revision"] == protocol["model_revision"]
    for name, record in model_receipt["files"].items():
        assert sha(BASE / "model" / name) == record["sha256"], name
    return lock, model_receipt, data


def encode_example(tokenizer, row, arm, evidence=None):
    evidence = row["evidence"][arm] if evidence is None else evidence
    prompt = make_prompt(row["text"], row["question"], evidence)
    prefix = tokenizer.apply_chat_template([{"role": "user", "content": prompt}],
                                           tokenize=False, add_generation_prompt=True)
    prefix_ids = tokenizer.encode(prefix, add_special_tokens=False)
    target_ids = tokenizer.encode(row["answer"] + "<|im_end|>", add_special_tokens=False)
    # A separate answer encoding is safe only when the boundary really is a token boundary.
    assert tokenizer.encode(prefix + row["answer"] + "<|im_end|>", add_special_tokens=False) == prefix_ids + target_ids
    return {"id": row["id"], "prompt_ids": prefix_ids, "target_ids": target_ids,
            "input_ids": prefix_ids + target_ids, "labels": [-100] * len(prefix_ids) + target_ids}


def collate(encoded, pad_id, length, device):
    import torch
    if any(len(x["input_ids"]) > length for x in encoded):
        raise ValueError("No silent truncation: raise the common length for ALL arms in a new protocol.")
    ids, labels, mask = [], [], []
    for row in encoded:
        n = len(row["input_ids"])
        ids.append(row["input_ids"] + [pad_id] * (length - n))
        labels.append(row["labels"] + [-100] * (length - n))
        mask.append([1] * n + [0] * (length - n))
    return {"input_ids": torch.tensor(ids, device=device),
            "attention_mask": torch.tensor(mask, device=device),
            "labels": torch.tensor(labels, device=device)}


def answer_loss(logits, labels):
    import torch.nn.functional as F
    shifted_labels = labels[:, 1:]
    losses = F.cross_entropy(logits[:, :-1].float().reshape(-1, logits.shape[-1]),
                             shifted_labels.reshape(-1), ignore_index=-100, reduction="none")
    losses = losses.reshape(shifted_labels.shape)
    return (losses.sum(1) / (shifted_labels != -100).sum(1).clamp(min=1)).mean()


def example_order(n, count, seed):
    rng = random.Random(seed)
    result = []
    while len(result) < count:
        epoch = list(range(n))
        rng.shuffle(epoch)
        result.extend(epoch)
    return result[:count]


def evaluate(model, tokenizer, examples, arm, variant="normal"):
    import torch
    model.eval()
    predictions = []
    donors = {}
    unique = list(dict.fromkeys(r["context_id"] for r in examples))
    by_context = {r["context_id"]: r for r in examples}
    if variant == "shuffled" and len(unique) < 2:
        raise ValueError("Shuffling requires distinct contexts")
    for i, cid in enumerate(unique):
        donors[cid] = unique[(i + 1) % len(unique)]
    started = time.perf_counter()
    with torch.inference_mode():
        for row in examples:
            evidence = row["evidence"][arm]
            if variant == "removed":
                evidence = ""
            elif variant == "shuffled":
                evidence = by_context[donors[row["context_id"]]]["evidence"][arm]
            encoded = encode_example(tokenizer, row, arm, evidence)
            ids = torch.tensor([encoded["prompt_ids"]], device="cuda")
            output = model.generate(input_ids=ids, attention_mask=torch.ones_like(ids),
                                    do_sample=False, max_new_tokens=32, use_cache=True,
                                    eos_token_id=[40946, 40944], pad_token_id=tokenizer.pad_token_id,
                                    repetition_penalty=1.0)
            generated = output[0, ids.shape[1]:].tolist()
            answer = tokenizer.decode(generated, skip_special_tokens=True)
            predictions.append({"id": row["id"], "context_id": row["context_id"], "family": row["family"],
                                "field": row["field"], "reference": row["answer"], "answer": answer,
                                "correct": normalize(answer) == normalize(row["answer"]),
                                "finished": bool(generated and generated[-1] in (40946, 40944)),
                                "input_tokens": ids.shape[1], "output_tokens": len(generated),
                                "evidence_donor": donors[row["context_id"]] if variant == "shuffled" else None})
    by_field, by_context, by_family = defaultdict(list), defaultdict(list), defaultdict(list)
    for row in predictions:
        by_field[row["field"]].append(row["correct"])
        by_context[row["context_id"]].append(row["correct"])
        by_family[row["family"]].append(row["correct"])
    recipients = {r["context_id"]: normalize(r["answer"]) for r in examples if r["field"] == "recipient"}
    owners = [r for r in predictions if r["field"] == "owner"]
    ambiguous = [r for r in owners if " veya " in r["reference"]]
    unstated = [r for r in owners if r["reference"] == "Belirtilmedi"]
    metrics = {"count": len(predictions), "exact": sum(r["correct"] for r in predictions),
               "by_field": {k: {"exact": sum(v), "n": len(v)} for k, v in by_field.items()},
               "all_correct_contexts": sum(all(v) for v in by_context.values()), "contexts": len(by_context),
               "all_correct_families": sum(all(v) for v in by_family.values()), "families": len(by_family),
               "owner_as_recipient_errors": sum(normalize(r["answer"]) == recipients.get(r["context_id"])
                                                and not r["correct"] for r in owners),
               "ambiguous_owner": {"exact": sum(r["correct"] for r in ambiguous), "n": len(ambiguous)},
               "unstated_owner": {"exact": sum(r["correct"] for r in unstated), "n": len(unstated)},
               "truncated": sum(not r["finished"] for r in predictions), "seconds": time.perf_counter() - started}
    return {"variant": variant, "metrics": metrics, "predictions": predictions}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-name", required=True)
    parser.add_argument("--smoke", action="store_true", help="Four steps per arm and small development subset; functionality only")
    parser.add_argument("--steps", type=int)
    parser.add_argument("--seed", type=int, default=145)
    parser.add_argument("--arms", nargs="+", choices=["C0", "C1", "C2", "C3"], default=["C0", "C1", "C2", "C3"])
    args = parser.parse_args()
    if not args.run_name or Path(args.run_name).name != args.run_name or args.run_name in (".", ".."):
        raise ValueError("Run name must be a single directory name")
    if len(args.arms) != len(set(args.arms)):
        raise ValueError("Duplicate arm")
    cfg = read(BASE / "protocol.json")["training"]
    steps = args.steps if args.steps is not None else (4 if args.smoke else cfg["pilot_steps"])
    if steps <= 0:
        raise ValueError("steps must be positive")
    output_dir = BASE / "runs" / args.run_name
    output_dir.mkdir(parents=True, exist_ok=False)
    lock, model_receipt, data_manifest = verify_inputs()
    import numpy as np
    import torch
    from peft import LoraConfig, get_peft_model
    from transformers import AutoModelForCausalLM, AutoTokenizer
    if not torch.cuda.is_available() or not torch.cuda.is_bf16_supported():
        raise RuntimeError("CUDA with BF16 is required for this protocol")
    torch.set_num_threads(4)
    tokenizer = AutoTokenizer.from_pretrained(BASE / "model", local_files_only=True, trust_remote_code=False)
    assert len(tokenizer) == 40960
    assert tokenizer.convert_tokens_to_ids("<|im_end|>") == 40946
    assert tokenizer.decode(tokenizer.encode("Senin telefonunu Ece'ye verdim. İı\n", add_special_tokens=False)) == "Senin telefonunu Ece'ye verdim. İı\n"
    train_rows = rows(BASE / "data/train.jsonl")
    dev_rows = rows(BASE / "data/dev.jsonl")
    if args.smoke:
        # Include every target type, all questions from each chosen context.
        chosen = list(dict.fromkeys(r["context_id"] for r in dev_rows))
        selected = {chosen[0], chosen[1], chosen[2], chosen[-1]}
        dev_rows = [r for r in dev_rows if r["context_id"] in selected]
    encoded = {arm: [encode_example(tokenizer, row, arm) for row in train_rows] for arm in args.arms}
    lengths = {arm: {"max": max(len(x["input_ids"]) for x in values),
                     "mean": sum(len(x["input_ids"]) for x in values) / len(values)} for arm, values in encoded.items()}
    for arm in args.arms:
        all_examples = encoded[arm] + [encode_example(tokenizer, row, arm) for row in dev_rows]
        if max(len(x["input_ids"]) for x in all_examples) > cfg["max_length"]:
            raise ValueError(f"{arm}: sequence exceeds common length; nothing was truncated")
    reference_arm = args.arms[0]
    assert all(encoded[a][i]["target_ids"] == encoded[reference_arm][i]["target_ids"]
               for a in args.arms for i in range(len(train_rows)))
    batch, accum = cfg["micro_batch"], cfg["gradient_accumulation"]
    order = example_order(len(train_rows), steps * batch * accum, args.seed)
    versions = {p: importlib.metadata.version(p) for p in ("torch", "transformers", "peft", "numpy", "tokenizers", "safetensors")}
    receipt = {"status": "RUNNING", "purpose": "FUNCTIONAL_SMOKE_ONLY" if args.smoke else "SYNTHETIC_DEVELOPMENT_PILOT",
               "seed": args.seed, "steps_per_arm": steps, "arms": args.arms, "versions": versions,
               "gpu": torch.cuda.get_device_name(), "cuda": torch.version.cuda, "config": cfg,
               "train_order_sha256": hashlib.sha256(json.dumps(order).encode()).hexdigest(),
               "train_script_sha256": sha(Path(__file__)), "data_manifest_sha256": sha(BASE / "data/manifest.json"),
               "model_receipt_sha256": sha(BASE / "model/receipt.json"), "lengths": lengths,
               "evaluated_ids": [r["id"] for r in dev_rows], "p21_verified_files": len(lock["files_sha256"])}
    save(output_dir / "started.json", receipt)
    results = {}
    initial_hashes = []
    for arm in args.arms:
        arm_dir = output_dir / arm
        arm_dir.mkdir()
        random.seed(args.seed); np.random.seed(args.seed); torch.manual_seed(args.seed); torch.cuda.manual_seed_all(args.seed)
        model = AutoModelForCausalLM.from_pretrained(BASE / "model", local_files_only=True, trust_remote_code=False,
                                                    torch_dtype=torch.bfloat16, attn_implementation="sdpa").to("cuda")
        assert model.config.rope_theta == 100000.0
        assert model.get_input_embeddings().num_embeddings == 40960
        actual_parameters = sum(p.numel() for p in model.parameters())
        assert actual_parameters == 182492928, actual_parameters
        model = get_peft_model(model, LoraConfig(r=cfg["rank"], lora_alpha=cfg["alpha"], lora_dropout=cfg["dropout"],
                                              target_modules=cfg["target_modules"], bias="none", task_type="CAUSAL_LM"))
        parameters = [p for p in model.parameters() if p.requires_grad]
        initial_hash = hashlib.sha256(b"".join(p.detach().float().cpu().numpy().tobytes() for p in parameters)).hexdigest()
        initial_hashes.append(initial_hash)
        assert len(set(initial_hashes)) == 1
        # Frozen base is fingerprinted on GPU->CPU before and after this arm, not just on disk.
        def frozen_hash():
            h = hashlib.sha256()
            for name, value in model.named_parameters():
                if not value.requires_grad:
                    h.update(name.encode()); h.update(value.detach().cpu().view(torch.uint8).numpy().tobytes())
            return h.hexdigest()
        base_hash = frozen_hash()
        before = evaluate(model, tokenizer, dev_rows, arm)
        save(arm_dir / "before.json", before)
        optimizer = torch.optim.AdamW(parameters, lr=cfg["learning_rate"], weight_decay=cfg["weight_decay"])
        model.train(); model.config.use_cache = False
        torch.cuda.reset_peak_memory_stats(); torch.cuda.synchronize()
        started = time.perf_counter()
        losses = []
        active_tokens = supervised_tokens = 0
        with (arm_dir / "losses.jsonl").open("x", encoding="utf8") as log:
            for step in range(steps):
                optimizer.zero_grad(set_to_none=True)
                step_loss = 0.0
                for micro in range(accum):
                    offset = (step * accum + micro) * batch
                    examples = [encoded[arm][idx] for idx in order[offset:offset + batch]]
                    data = collate(examples, tokenizer.pad_token_id, cfg["max_length"], "cuda")
                    labels = data.pop("labels")
                    active_tokens += int(data["attention_mask"].sum())
                    supervised_tokens += int((labels != -100).sum())
                    with torch.autocast("cuda", dtype=torch.bfloat16):
                        logits = model(**data, use_cache=False).logits
                        loss = answer_loss(logits, labels)
                    if not torch.isfinite(loss):
                        raise RuntimeError("Non-finite training loss")
                    (loss / accum).backward()
                    step_loss += loss.detach().float().item() / accum
                    del logits, loss, data, labels
                grad = torch.nn.utils.clip_grad_norm_(parameters, cfg["max_grad_norm"])
                if not torch.isfinite(grad) or grad.item() == 0:
                    raise RuntimeError("Missing or non-finite training gradient")
                optimizer.step()
                losses.append(step_loss)
                log.write(json.dumps({"step": step + 1, "loss": step_loss, "gradient_norm": grad.item()}) + "\n")
                log.flush()
                if step == 0 or (step + 1) % 16 == 0 or step + 1 == steps:
                    print(arm, "step", step + 1, "loss", round(step_loss, 4), flush=True)
        torch.cuda.synchronize()
        training_seconds = time.perf_counter() - started
        peak_memory = torch.cuda.max_memory_allocated()
        assert frozen_hash() == base_hash, "Frozen base weights changed"
        final_hash = hashlib.sha256(b"".join(p.detach().float().cpu().numpy().tobytes() for p in parameters)).hexdigest()
        assert final_hash != initial_hash
        model.save_pretrained(arm_dir / "adapter", safe_serialization=True)
        normal = evaluate(model, tokenizer, dev_rows, arm)
        save(arm_dir / "after.json", normal)
        diagnostics = {}
        if arm != "C0":
            for variant in ("removed", "shuffled"):
                result = evaluate(model, tokenizer, dev_rows, arm, variant)
                save(arm_dir / (variant + ".json"), result)
                diagnostics[variant] = result["metrics"]
        result = {"trainable_parameters": sum(p.numel() for p in parameters), "base_parameters": actual_parameters,
                  "initial_adapter_sha256": initial_hash, "final_adapter_sha256": final_hash,
                  "frozen_base_verified": True, "before": before["metrics"], "after": normal["metrics"],
                  "diagnostics": diagnostics, "training_seconds": training_seconds,
                  "peak_allocated_GiB": peak_memory / 2**30, "active_train_tokens": active_tokens,
                  "supervised_train_tokens": supervised_tokens,
                  "padded_train_positions": steps * batch * accum * cfg["max_length"],
                  "loss_first": losses[0], "loss_last": losses[-1]}
        save(arm_dir / "summary.json", result)
        results[arm] = result
        print(arm, "complete", round(training_seconds, 1), "seconds", round(peak_memory / 2**30, 2), "GiB", flush=True)
        del model, optimizer, parameters
        gc.collect(); torch.cuda.empty_cache()
    from stable_p21 import verify_lock
    verify_lock()
    verify_inputs()
    save(output_dir / "summary.json", dict(receipt, status="COMPLETE", results=results,
                                            p21_verified_after=True, tokenizer_unchanged=True))
    print("COMPLETE", output_dir, flush=True)


if __name__ == "__main__":
    main()
