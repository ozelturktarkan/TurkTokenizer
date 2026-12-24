"""P120 model contract tests. Invoke only from the experiment wrapper."""
import argparse
import json
from pathlib import Path

import torch
from torch.nn import functional as F
from lm_model import LMConfig, build_model, lm_losses


def run_tests(device="cpu"):
    torch.set_num_threads(1)
    cfg = LMConfig(vocab_size=41, aux_labels=7, bos_id=38, eos_id=39,
                   pad_id=40, max_length=12, d_model=24, n_layers=2,
                   n_heads=4, d_ff=48, dropout=0.1)
    model = build_model(cfg, 12001).to(device).eval()
    assert model.lm_head.weight is model.token_embedding.weight
    counts = model.parameter_counts()
    assert counts["total"] == sum(p.numel() for p in model.parameters())
    assert counts["auxiliary"] == (cfg.d_model + 1) * cfg.aux_labels
    twin = build_model(cfg, 12001).to(device).eval()
    assert all(torch.equal(v, twin.state_dict()[k]) for k, v in model.state_dict().items())
    assert counts == twin.parameter_counts()

    tokens = torch.tensor([[38, 2, 5, 7, 11, 39]], device=device)
    changed = torch.tensor([[38, 2, 5, 19, 23, 39]], device=device)
    with torch.no_grad():
        original = model(tokens)
        future = model(changed)
        torch.testing.assert_close(original["logits"][:, :3], future["logits"][:, :3],
                                   rtol=1e-5, atol=2e-6)
        torch.testing.assert_close(original["aux_logits"][:, :3], future["aux_logits"][:, :3],
                                   rtol=1e-5, atol=2e-6)
        prefix = model(tokens[:, :3])
        torch.testing.assert_close(original["logits"][:, :3], prefix["logits"],
                                   rtol=1e-5, atol=2e-6)
        no_aux = model(tokens, return_aux=False)
        assert no_aux["aux_logits"] is None
        torch.testing.assert_close(original["logits"], no_aux["logits"], rtol=0, atol=0)

    padded = torch.tensor([[38, 2, 5, 40, 40, 40],
                           [40, 40, 40, 40, 40, 40]], device=device)
    left_padded = torch.tensor([[40, 40, 38, 2, 5, 40]], device=device)
    with torch.no_grad():
        out = model(padded)
        left = model(left_padded)
        assert torch.isfinite(out["logits"]).all()
        assert torch.isfinite(out["aux_logits"]).all()
        assert out["logits"][1].count_nonzero().item() == 0
        assert out["aux_logits"][1].count_nonzero().item() == 0
        torch.testing.assert_close(out["logits"][:1, :3], prefix["logits"],
                                   rtol=1e-5, atol=2e-6)
        torch.testing.assert_close(left["logits"][:, 2:5], prefix["logits"],
                                   rtol=1e-5, atol=2e-6)

    targets = torch.tensor([[2, 5, 7, 11, 39, -100]], device=device)
    aux_targets = torch.zeros((1, 6, cfg.aux_labels), device=device)
    aux_targets[:, 2, 1] = 1
    aux_targets[:, 4, 3] = 1
    aux_mask = torch.tensor([[False, False, True, False, True, False]], device=device)
    model.zero_grad(set_to_none=True)
    output = model(tokens)
    losses = lm_losses(output["logits"], targets, output["aux_logits"],
                       aux_targets, aux_mask, 0.2)
    assert losses["ce_count"].item() == 5
    assert losses["aux_rows"].item() == 2
    assert losses["aux_count"].item() == 2 * cfg.aux_labels
    expected_ce = F.cross_entropy(output["logits"].float()[0, :5], targets[0, :5],
                                  reduction="sum")
    torch.testing.assert_close(losses["ce_sum"], expected_ce)
    expected_aux = F.binary_cross_entropy_with_logits(
        output["aux_logits"][aux_mask].float(), aux_targets[aux_mask],
        reduction="sum")
    torch.testing.assert_close(losses["aux_sum"], expected_aux)
    losses["total"].backward()
    assert all(p.grad is not None and torch.isfinite(p.grad).all()
               for p in model.parameters())
    assert model.aux_head.weight.grad.abs().sum() > 0
    assert model.token_embedding.weight.grad.abs().sum() > 0

    # Labels only affect the loss; no labels are passed into forward.
    with torch.no_grad():
        after = model(tokens)
        alt_labels = 1 - aux_targets
        alternate = lm_losses(after["logits"], targets, after["aux_logits"],
                              alt_labels, aux_mask, 0.2)
        torch.testing.assert_close(after["logits"], output["logits"], rtol=0, atol=0)
        assert not torch.equal(losses["aux_sum"].detach(), alternate["aux_sum"])
        sentinel_targets = aux_targets.clone()
        sentinel_targets[~aux_mask] = float("nan")
        sentinel = lm_losses(after["logits"], targets, after["aux_logits"],
                             sentinel_targets, aux_mask, 0.2)
        torch.testing.assert_close(sentinel["aux_sum"], alternate["aux_sum"] * 0
                                   + losses["aux_sum"].detach())
        empty = lm_losses(after["logits"], torch.full_like(targets, -100),
                          after["aux_logits"], aux_targets,
                          torch.zeros_like(aux_mask), 0.2)
        assert empty["total"].item() == 0
        assert empty["ce_count"].item() == 0
        assert empty["aux_count"].item() == 0
        baseline = lm_losses(after["logits"], targets, after["aux_logits"])
        torch.testing.assert_close(baseline["total"], losses["ce_mean"].detach())

    # Padding targets may not contribute to the reported loss.
    with torch.no_grad():
        batch_targets = torch.tensor([[2, 5, 39, -100, -100, -100],
                                      [-100, -100, -100, -100, -100, -100]], device=device)
        batch_loss = lm_losses(out["logits"], batch_targets)
        one_loss = lm_losses(prefix["logits"], batch_targets[:1, :3])
        torch.testing.assert_close(batch_loss["ce_sum"], one_loss["ce_sum"],
                                   rtol=1e-5, atol=2e-6)
        assert batch_loss["ce_count"].item() == 3
    return {
        "status": "PASS", "device": device, "torch_version": torch.__version__,
        "parameter_counts": counts,
        "checks": ["future_tokens_do_not_change_past_logits",
                   "prefix_invariance", "labels_not_inputs", "shared_seed",
                   "tied_embedding", "equal_architecture_counts",
                   "finite_gradients", "right_left_all_padding",
                   "aux_masked_nan_sentinels_ignored",
                   "loss_sum_count_accounting", "empty_loss_is_zero"],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--device", default="cpu")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = run_tests(args.device)
    if args.output is not None:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("x", encoding="utf-8") as handle:
            json.dump(result, handle, indent=2)
            handle.write("\n")
    print(json.dumps(result, ensure_ascii=False), flush=True)
