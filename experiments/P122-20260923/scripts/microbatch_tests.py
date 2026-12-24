"""P122 independent accumulation equivalence test; run only via wrapper."""
import argparse
import json
import math
from pathlib import Path
import torch
from lm_model import LMConfig, build_model, lm_losses


def run_tests(device="cpu"):
    torch.set_num_threads(1)
    torch.set_float32_matmul_precision("highest")
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    config = LMConfig(vocab_size=41, aux_labels=7, bos_id=38, eos_id=39,
                      pad_id=40, max_length=16, d_model=24, n_layers=2,
                      n_heads=4, d_ff=48, dropout=0.0)
    sequences = [[38, 3, 4, 5, 7, 9, 10, 11, 12, 39],
                 [38, 6, 8, 13, 15, 39], [38, 14, 39]]
    # Different positive-label counts, different numbers of selected rows.
    # The last microbatch has no auxiliary rows at all.
    auxiliary = [{2: [1], 6: [0, 2, 4, 6]}, {3: [2, 3]}, {}]
    rows = [{"x": seq[:-1], "y": seq[1:], "aux": aux}
            for seq, aux in zip(sequences, auxiliary)]
    global_tokens = sum(len(row["y"]) for row in rows)
    global_aux_rows = sum(len(row["aux"]) for row in rows)
    global_aux_count = global_aux_rows * config.aux_labels

    def pack(selected):
        length = max(len(row["x"]) for row in selected)
        padded = min(config.max_length, ((length + 7) // 8) * 8)
        b = len(selected)
        x = torch.full((b, padded), config.pad_id, dtype=torch.long, device=device)
        y = torch.full_like(x, -100)
        aux = torch.zeros((b, padded, config.aux_labels), device=device)
        mask = torch.zeros((b, padded), dtype=torch.bool, device=device)
        for i, row in enumerate(selected):
            n = len(row["x"])
            x[i, :n] = torch.tensor(row["x"], device=device)
            y[i, :n] = torch.tensor(row["y"], device=device)
            for pos, positive in row["aux"].items():
                aux[i, pos, positive] = 1
                mask[i, pos] = True
        return x, y, aux, mask

    checks = []
    for weight in (0.0, 1.0):
        full_model = build_model(config, 12217).to(device).train()
        micro_model = build_model(config, 12217).to(device).train()
        assert all(torch.equal(value, micro_model.state_dict()[name])
                   for name, value in full_model.state_dict().items())
        full_model.zero_grad(set_to_none=True)
        micro_model.zero_grad(set_to_none=True)
        x, y, aux, mask = pack(rows)
        full_output = full_model(x, return_aux=True)
        full = lm_losses(full_output["logits"], y, full_output["aux_logits"],
                         aux, mask, weight)
        assert full["ce_count"].item() == global_tokens
        assert full["aux_count"].item() == global_aux_count
        full["total"].backward()

        observed_tokens = observed_aux = 0
        accumulated_loss = 0.0
        for row in rows:
            x, y, aux, mask = pack([row])
            output = micro_model(x, return_aux=True)
            losses = lm_losses(output["logits"], y, output["aux_logits"],
                               aux, mask, 0.0)
            loss = (losses["ce_sum"] / global_tokens
                    + weight * losses["aux_sum"] / global_aux_count)
            loss.backward()
            observed_tokens += int(losses["ce_count"].item())
            observed_aux += int(losses["aux_count"].item())
            accumulated_loss += float(loss.detach())
        assert observed_tokens == global_tokens
        assert observed_aux == global_aux_count
        assert math.isclose(float(full["total"].detach()), accumulated_loss,
                            rel_tol=3e-6, abs_tol=3e-6)
        worst = 0.0
        parameter_errors = {}
        micro_parameters = dict(micro_model.named_parameters())
        for name, parameter in full_model.named_parameters():
            actual = micro_parameters[name]
            assert parameter.grad is not None and actual.grad is not None, name
            assert torch.isfinite(parameter.grad).all(), name
            assert torch.isfinite(actual.grad).all(), name
            torch.testing.assert_close(
                actual.grad, parameter.grad, atol=3e-6, rtol=3e-5,
                msg=lambda message: f"{name}: {message}")
            error = float((actual.grad - parameter.grad).abs().max())
            parameter_errors[name] = error
            worst = max(worst, error)
        checks.append({
            "aux_weight": weight, "full_loss": float(full["total"].detach()),
            "accumulated_loss": accumulated_loss,
            "max_absolute_gradient_error": worst,
            "parameter_gradient_errors": parameter_errors,
            "parameter_tensors_checked": len(parameter_errors),
        })
    return {
        "status": "PASS", "device": device, "torch_version": torch.__version__,
        "dropout": 0.0, "dtype": "float32", "tf32": False,
        "document_input_lengths": [len(row["x"]) for row in rows],
        "auxiliary_rows_per_document": [len(row["aux"]) for row in rows],
        "positive_labels_per_selected_row": [len(p) for aux in auxiliary for p in aux.values()],
        "target_tokens": global_tokens, "auxiliary_label_count": global_aux_count,
        "gradient_tolerance": {"atol": 3e-6, "rtol": 3e-5},
        "checks": checks,
        "scope": "same full logical objective and gradients; no optimizer step or training",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--device", default="cpu")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(args.output)
    result = run_tests(args.device)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf8") as handle:
        json.dump(result, handle, indent=2, allow_nan=False)
        handle.write("\n")
    print(json.dumps(result, allow_nan=False), flush=True)
