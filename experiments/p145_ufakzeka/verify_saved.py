"""Verify the completed comparison and reproduce C3 predictions from saved safetensors."""
import argparse
from pathlib import Path
from train import BASE, evaluate, read, rows, save, sha, verify_inputs


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--run", required=True, type=Path)
    args = parser.parse_args()
    summary = read(args.run / "summary.json")
    assert summary["status"] == "COMPLETE"
    assert set(summary["results"]) == {"C0", "C1", "C2", "C3"}
    arms = list(summary["results"].values())
    for field in ("initial_adapter_sha256", "trainable_parameters", "supervised_train_tokens", "padded_train_positions"):
        assert len({a[field] for a in arms}) == 1, field
    assert all(a["frozen_base_verified"] for a in arms)
    verify_inputs()
    import torch
    from peft import PeftModel
    from transformers import AutoModelForCausalLM, AutoTokenizer
    torch.set_num_threads(4)
    tokenizer = AutoTokenizer.from_pretrained(BASE / "model", local_files_only=True)
    base = AutoModelForCausalLM.from_pretrained(BASE / "model", local_files_only=True, trust_remote_code=False,
                                               torch_dtype=torch.bfloat16, attn_implementation="sdpa").to("cuda")
    model = PeftModel.from_pretrained(base, args.run / "C3/adapter", local_files_only=True)
    model.eval()
    expected = read(args.run / "C3/after.json")["predictions"][:2]
    all_rows = {r["id"]: r for r in rows(BASE / "data/dev.jsonl")}
    observed = evaluate(model, tokenizer, [all_rows[r["id"]] for r in expected], "C3")["predictions"]
    assert [(r["id"], r["answer"]) for r in expected] == [(r["id"], r["answer"]) for r in observed]
    record = {"status": "PASS", "same_adapter_initialization": True, "same_supervised_tokens": True,
              "same_padded_positions": True, "same_trainable_parameters": True, "p21_and_base_verified": True,
              "reloaded_adapter": "C3", "exact_prediction_reproductions": len(expected),
              "adapter_sha256": sha(args.run / "C3/adapter/adapter_model.safetensors")}
    save(args.run / "verification.json", record)
    print(record)


if __name__ == "__main__":
    main()
