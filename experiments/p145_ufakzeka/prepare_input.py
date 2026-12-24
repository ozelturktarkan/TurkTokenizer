"""Run with the existing P21 Python, output question-independent evidence as JSON."""
import argparse
import json
from features import inventory, context_views, load_resolver


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--text", required=True)
    args = parser.parse_args()
    from turktokenizer import load_selected
    observation = inventory(load_selected(), args.text)
    evidence, semantics = context_views(observation, load_resolver())
    print(json.dumps({"text": args.text, "evidence": evidence, "semantics": semantics,
                      "a1_contract_id": observation["a1_contract_id"], "roundtrip": True}, ensure_ascii=False))
