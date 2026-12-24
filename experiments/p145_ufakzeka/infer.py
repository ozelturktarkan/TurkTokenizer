"""Ask a new question locally with an explicitly selected saved adapter."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

from features import BASE, make_prompt
from train import verify_inputs


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--text", required=True)
    parser.add_argument("--question", required=True)
    parser.add_argument("--arm", choices=["C0", "C1", "C2", "C3"], required=True)
    parser.add_argument("--adapter", type=Path, help="Directory written by train.py; omit to run original model")
    parser.add_argument("--p21-python", default="C:/Program Files/Python311/python.exe")
    args = parser.parse_args()
    verify_inputs()
    child = subprocess.run([args.p21_python, "-X", "utf8", str(BASE / "prepare_input.py"), "--text", args.text],
                           capture_output=True, encoding="utf8", check=True,
                           creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0)
    observation = json.loads(child.stdout)
    import torch
    from peft import PeftModel
    from transformers import AutoModelForCausalLM, AutoTokenizer
    torch.set_num_threads(4)
    tokenizer = AutoTokenizer.from_pretrained(BASE / "model", local_files_only=True)
    model = AutoModelForCausalLM.from_pretrained(BASE / "model", local_files_only=True, trust_remote_code=False,
                                                torch_dtype=torch.bfloat16, attn_implementation="sdpa").to("cuda")
    if args.adapter:
        adapter = args.adapter.resolve()
        # Arms are input interfaces. Loading the wrong arm's adapter is an explicit mismatch.
        if adapter.name != "adapter" or adapter.parent.name != args.arm:
            raise ValueError("Adapter directory must match the selected arm")
        model = PeftModel.from_pretrained(model, adapter, local_files_only=True)
    model.eval()
    prompt = make_prompt(args.text, args.question, observation["evidence"][args.arm])
    input_ids = tokenizer.apply_chat_template([{"role": "user", "content": prompt}],
                                              add_generation_prompt=True, return_tensors="pt").to("cuda")
    if input_ids.shape[1] + 32 > 512:
        raise ValueError("Input exceeds the P145 training window; no truncation was applied")
    with torch.inference_mode():
        output = model.generate(input_ids=input_ids, attention_mask=torch.ones_like(input_ids),
                                do_sample=False, temperature=1.0, top_p=1.0, top_k=50,
                                max_new_tokens=32, eos_token_id=[40946, 40944],
                                pad_token_id=tokenizer.pad_token_id, repetition_penalty=1.0)
    print(json.dumps({"answer": tokenizer.decode(output[0, input_ids.shape[1]:], skip_special_tokens=True),
                      "arm": args.arm, "adapter": str(args.adapter) if args.adapter else None,
                      "input_tokens": input_ids.shape[1], "role_status": observation["semantics"]["status"],
                      "a1_contract_id": observation["a1_contract_id"]}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
