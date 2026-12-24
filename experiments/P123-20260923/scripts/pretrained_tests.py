"""P123 real HF/PEFT tiny tests and local GPU smoke; wrapper invocation only."""
import argparse
import json
import math
from pathlib import Path
import time
import torch
from torch.nn import functional as F
from pretrained_model import tiny_model, load_pretrained, verify_versions


def fixture(device, special=46, k=7):
    x = torch.tensor([[special, 2, 5, 7, special, special],
                      [special, 3, 9, special, special, special]], device=device)
    attention = torch.tensor([[1, 1, 1, 1, 1, 0],
                              [1, 1, 1, 1, 0, 0]], dtype=torch.bool, device=device)
    y = torch.tensor([[2, 5, 7, special, -100, -100],
                      [3, 9, special, -100, -100, -100]], device=device)
    aux = torch.zeros((2, 6, k), device=device)
    mask = torch.zeros_like(attention)
    aux[0, 2, [0, 1]] = 1
    aux[1, 1, [2]] = 1
    mask[0, 2] = mask[1, 1] = True
    return x, attention, y, aux, mask


def assert_gradient_contract(model):
    count = 0
    nonzero_lora_b = 0
    for name, parameter in model.named_parameters():
        if parameter.requires_grad:
            assert parameter.grad is not None, name
            assert torch.isfinite(parameter.grad).all(), name
            assert parameter.dtype == torch.float32, name
            count += 1
            if ".lora_B." in name and parameter.grad.abs().sum() > 0:
                nonzero_lora_b += 1
        else:
            assert parameter.grad is None, name
    # A starts with zero gradient when B is zero: not itself a failure.
    assert nonzero_lora_b > 0
    assert model.aux_head.weight.grad.abs().sum() > 0
    return count


def run_tiny(device="cpu"):
    versions = verify_versions()
    torch.set_num_threads(1)
    torch.set_float32_matmul_precision("highest")
    torch.backends.cuda.matmul.allow_tf32 = False
    model = tiny_model(device=device).eval()
    twin = tiny_model(device=device).eval()
    assert model.parameter_counts() == twin.parameter_counts()
    initial = model.trainable_state_dict()
    assert all(torch.equal(v, twin.trainable_state_dict()[k]) for k, v in initial.items())
    x, attention, y, aux, mask = fixture(device)
    with torch.no_grad():
        hidden = model.hidden_states(x, attention)
        logits = model.output_layer(hidden)
        changed = x.clone()
        changed[0, 3] = 13
        changed_hidden = model.hidden_states(changed, attention)
        torch.testing.assert_close(hidden[0, :3], changed_hidden[0, :3],
                                   atol=2e-6, rtol=1e-5)
        prefix = model.hidden_states(x[:1, :3], attention[:1, :3])
        torch.testing.assert_close(hidden[:1, :3], prefix, atol=2e-6, rtol=1e-5)
        assert hidden[~attention].count_nonzero().item() == 0
        # Tokens that share the EOS/PAD ID are not automatically hidden.
        assert attention[0, 0] and attention[0, 4] and not attention[0, 5]
        terms = model.loss_terms(hidden, y, aux, mask, ce_chunk_size=2)
        assert terms["ce_count"].item() == 7
        assert y.eq(46).sum().item() == 2
        assert terms["aux_count"].item() == 14
        score = model.token_scores(hidden, y, chunk_size=2)
        dense = F.cross_entropy(logits.float().reshape(-1, 47), y.reshape(-1),
                                ignore_index=-100, reduction="none").reshape_as(y)
        torch.testing.assert_close(score["nll"], dense, atol=2e-6, rtol=1e-5)
        torch.testing.assert_close(terms["ce_sum"], dense.sum(), atol=2e-6, rtol=1e-5)
        assert score["nll"][y.eq(46)].sum() > 0
        assert score["nll"][y.eq(-100)].sum() == 0
        alternative = model.loss_terms(hidden, y, 1 - aux, mask, ce_chunk_size=3)
        assert not torch.equal(terms["aux_sum"], alternative["aux_sum"])
        torch.testing.assert_close(model.hidden_states(x, attention), hidden, atol=0, rtol=0)

    # Chunked checkpoint loss equals dense CE and yields the same gradients.
    model.train()
    twin.train()
    model.zero_grad(set_to_none=True)
    twin.zero_grad(set_to_none=True)
    hidden = model.hidden_states(x, attention)
    terms = model.loss_terms(hidden, y, aux, mask, ce_chunk_size=2, checkpoint_ce=True)
    loss = terms["ce_mean"] + terms["aux_mean"]
    loss.backward()
    twin_h = twin.hidden_states(x, attention)
    dense_logits = twin.output_layer(twin_h)
    valid = y.ne(-100)
    dense_ce = F.cross_entropy(dense_logits[valid].float(), y[valid], reduction="mean")
    dense_aux = F.binary_cross_entropy_with_logits(twin.aux_head(twin_h[mask].float()),
                                                  aux[mask], reduction="mean")
    dense_loss = dense_ce + dense_aux
    dense_loss.backward()
    torch.testing.assert_close(loss, dense_loss, atol=3e-6, rtol=3e-5)
    count = assert_gradient_contract(model)
    assert_gradient_contract(twin)
    worst = 0.0
    twin_parameters = dict(twin.named_parameters())
    frozen = {}
    for name, parameter in model.named_parameters():
        if parameter.requires_grad:
            reference = twin_parameters[name].grad
            torch.testing.assert_close(parameter.grad, reference, atol=4e-6, rtol=5e-5,
                                       msg=lambda msg: f"{name}: {msg}")
            worst = max(worst, float((parameter.grad - reference).abs().max()))
        else:
            frozen[name] = parameter.detach().clone()
    # One full logical objective versus unequal-length microbatches. No
    # dropout/batch normalization is present; global denominators are mandatory.
    micro = tiny_model(device=device).train()
    micro.zero_grad(set_to_none=True)
    micro_loss_value = 0.0
    for row_index in range(x.shape[0]):
        length = int(attention[row_index].sum())
        micro_h = micro.hidden_states(x[row_index:row_index + 1, :length],
                                      attention[row_index:row_index + 1, :length])
        micro_terms = micro.loss_terms(
            micro_h, y[row_index:row_index + 1, :length],
            aux[row_index:row_index + 1, :length],
            mask[row_index:row_index + 1, :length], ce_chunk_size=2)
        micro_loss = micro_terms["ce_sum"] / 7 + micro_terms["aux_sum"] / 14
        micro_loss.backward()
        micro_loss_value += float(micro_loss.detach())
    assert_gradient_contract(micro)
    assert math.isclose(micro_loss_value, float(dense_loss.detach()),
                        abs_tol=4e-6, rel_tol=5e-5)
    micro_parameters = dict(micro.named_parameters())
    micro_worst = 0.0
    for name, parameter in twin.named_parameters():
        if parameter.requires_grad:
            actual = micro_parameters[name].grad
            torch.testing.assert_close(actual, parameter.grad, atol=4e-6, rtol=5e-5,
                                       msg=lambda msg: f"microbatch {name}: {msg}")
            micro_worst = max(micro_worst, float((actual - parameter.grad).abs().max()))
    optimizer = torch.optim.AdamW((p for p in model.parameters() if p.requires_grad), lr=1e-4)
    optimizer.step()
    assert any(not torch.equal(initial[n], value) for n, value in model.trainable_state_dict().items())
    for name, parameter in model.named_parameters():
        if name in frozen:
            assert torch.equal(parameter, frozen[name]), name

    # Verify direct body access retains active LoRA after a nonzero update.
    model.eval()
    with torch.no_grad():
        body_h = model.hidden_states(x, attention)
        positions = (attention.long().cumsum(-1) - 1).clamp_min(0)
        hf = model.peft_model(input_ids=x, attention_mask=attention,
                             position_ids=positions, use_cache=False, return_dict=True).logits
        torch.testing.assert_close(model.output_layer(body_h)[attention], hf[attention],
                                   atol=3e-6, rtol=2e-5)
        calls = [0]
        def hook(module, inputs, output):
            calls[0] += 1
        handle = model.aux_head.register_forward_hook(hook)
        model.token_scores(body_h, y, chunk_size=2)
        handle.remove()
        assert calls[0] == 0
    model.load_trainable_state_dict(initial)
    assert all(torch.equal(v, initial[n]) for n, v in model.trainable_state_dict().items())

    # Decoder-layer checkpointing with a frozen embedding must still propagate
    # gradients to adapters. Use a fresh same-seed tiny model.
    checked = tiny_model(device=device, gradient_checkpointing=True).train()
    checked_h = checked.hidden_states(x, attention)
    checked_terms = checked.loss_terms(checked_h, y, aux, mask, ce_chunk_size=2)
    (checked_terms["ce_mean"] + checked_terms["aux_mean"]).backward()
    assert_gradient_contract(checked)
    return {
        "status": "PASS", "mode": "tiny", "device": device, "versions": versions,
        "parameter_counts": model.parameter_counts(),
        "trainable_parameter_tensors_with_finite_gradients": count,
        "max_dense_vs_checkpoint_gradient_error": worst,
        "max_full_vs_micro_gradient_error": micro_worst,
        "microbatch_lengths": [5, 4],
        "full_vs_micro_gradient_tolerance": {"atol": 4e-6, "rtol": 5e-5},
        "checks": ["causality", "prefix_invariance", "explicit_padding_with_shared_EOS",
                   "EOS_targets_scored", "teacher_labels_only_in_loss",
                   "dense_vs_chunked_CE_and_gradients", "frozen_base_unchanged",
                   "FP32_LoRA_and_aux", "same_seed", "trainable_state_roundtrip",
                   "active_LoRA_direct_body_matches_HF", "aux_free_inference",
                   "decoder_gradient_checkpointing", "full_vs_microbatch_global_denominators"],
    }


def run_real(local_model, device="cuda", aux_labels=90):
    if not str(device).startswith("cuda"):
        raise ValueError("Real smoke requires CUDA")
    if aux_labels < 3:
        raise ValueError("Smoke fixture requires at least three auxiliary labels")
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.set_float32_matmul_precision("highest")
    torch.cuda.reset_peak_memory_stats()
    before = torch.cuda.mem_get_info()
    start = time.perf_counter()
    model = load_pretrained(local_model, seed=12317, aux_labels=aux_labels,
                            device=device, dtype=torch.bfloat16,
                            gradient_checkpointing=True).train()
    special = model.config.eos_token_id
    if not isinstance(special, int):
        raise ValueError("Expected a single EOS token in fixed model config")
    x, attention, y, aux, mask = fixture(device, special, aux_labels)
    initial = model.trainable_state_dict()
    hidden = model.hidden_states(x, attention)
    terms = model.loss_terms(hidden, y, aux, mask, ce_chunk_size=2, checkpoint_ce=True)
    loss = terms["ce_mean"] + terms["aux_mean"]
    assert torch.isfinite(loss)
    loss.backward()
    count = assert_gradient_contract(model)
    full_gradient = {name: p.grad.detach().float().cpu().clone()
                     for name, p in model.named_parameters() if p.requires_grad}
    full_loss_value = float(loss.detach())
    model.zero_grad(set_to_none=True)
    micro_loss_value = 0.0
    for row_index in range(x.shape[0]):
        length = int(attention[row_index].sum())
        micro_h = model.hidden_states(x[row_index:row_index + 1, :length],
                                      attention[row_index:row_index + 1, :length])
        micro_terms = model.loss_terms(
            micro_h, y[row_index:row_index + 1, :length],
            aux[row_index:row_index + 1, :length],
            mask[row_index:row_index + 1, :length], ce_chunk_size=2)
        micro_loss = (micro_terms["ce_sum"] / 7
                      + micro_terms["aux_sum"] / (2 * aux_labels))
        micro_loss.backward()
        micro_loss_value += float(micro_loss.detach())
    assert_gradient_contract(model)
    # BF16 matmuls can round differently when the batch shape changes. The
    # strict FP32 tiny test establishes the math; this is a predeclared numeric
    # smoke tolerance, never an accuracy/equivalence margin for real outcomes.
    squared_error = squared_reference = 0.0
    largest_absolute = 0.0
    for name, parameter in model.named_parameters():
        if parameter.requires_grad:
            reference = full_gradient[name]
            delta = parameter.grad.detach().float().cpu() - reference
            squared_error += float(delta.double().square().sum())
            squared_reference += float(reference.double().square().sum())
            largest_absolute = max(largest_absolute, float(delta.abs().max()))
    assert squared_reference > 0
    relative_l2 = math.sqrt(squared_error / squared_reference)
    assert relative_l2 <= 0.05, ("BF16 full/micro gradient relative L2", relative_l2)
    assert math.isclose(full_loss_value, micro_loss_value, abs_tol=0.03, rel_tol=0.005)
    torch.nn.utils.clip_grad_norm_((p for p in model.parameters() if p.requires_grad), 1.0,
                                  error_if_nonfinite=True)
    optimizer = torch.optim.AdamW((p for p in model.parameters() if p.requires_grad), lr=1e-4)
    optimizer.step()
    assert any(not torch.equal(initial[n], value) for n, value in model.trainable_state_dict().items())
    assert all(p.dtype == torch.bfloat16 for p in model.peft_model.parameters()
               if not p.requires_grad)
    model.eval()
    with torch.no_grad():
        states = model.hidden_states(x, attention)
        scores = model.token_scores(states, y, chunk_size=2)
        assert torch.isfinite(scores["nll"]).all()
        assert scores["valid"].sum().item() == 7
        assert y.eq(special).sum().item() == 2
    torch.cuda.synchronize()
    model.assert_parameter_contract()
    return {
        "status": "PASS", "mode": "real", "device": torch.cuda.get_device_name(),
        "local_model": str(Path(local_model).resolve()), "versions": verify_versions(),
        "parameter_counts": model.parameter_counts(),
        "trainable_parameter_tensors_with_finite_gradients": count,
        "frozen_base_dtype": "bfloat16", "trainable_dtype": "float32",
        "smoke_targets": 7, "smoke_optimizer_steps": 1,
        "loss_before_smoke_step": float(loss.detach()),
        "full_vs_microbatch": {
            "full_objective": full_loss_value, "micro_objective": micro_loss_value,
            "gradient_relative_l2": relative_l2,
            "max_absolute_gradient_difference": largest_absolute,
            "gradient_relative_l2_limit": 0.05,
            "objective_tolerance": {"atol": 0.03, "rtol": 0.005},
            "note": "BF16 numeric smoke; strict objective-gradient test is FP32 tiny",
        },
        "seconds": time.perf_counter() - start,
        "cuda_mem_free_total_before": list(before),
        "cuda_mem_free_total_after": list(torch.cuda.mem_get_info()),
        "peak_cuda_allocated_bytes": torch.cuda.max_memory_allocated(),
        "peak_cuda_reserved_bytes": torch.cuda.max_memory_reserved(),
        "scope": "synthetic-token framework smoke; no quality evaluation or saved model",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["tiny", "real"], default="tiny")
    parser.add_argument("--device", default="cpu")
    parser.add_argument("--local-model", type=Path)
    parser.add_argument("--aux-labels", type=int, default=90)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(args.output)
    if args.mode == "real" and args.local_model is None:
        parser.error("--local-model is required for real smoke")
    result = (run_tiny(args.device) if args.mode == "tiny"
              else run_real(args.local_model, args.device, args.aux_labels))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf8") as handle:
        json.dump(result, handle, indent=2, allow_nan=False)
        handle.write("\n")
    print(json.dumps(result, allow_nan=False), flush=True)
