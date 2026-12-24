"""Explicit S03-N1 experimental CLI; the default S02 entry point is unchanged."""
import argparse
import json
from pathlib import Path
import bootstrap
from bootstrap import ROOT, UPSTREAM
from runtime_s02 import S02Runtime, read
from context_s03 import S03Selector

def make_runtime():
    runtime = S02Runtime()
    runtime.context_selector = S03Selector(json.loads(read(UPSTREAM / "models/view-counts.json")),
        runtime.analyzer.rows, json.loads(read(ROOT / "models/context-ranker.json")))
    return runtime

def main():
    parser = argparse.ArgumentParser(description="S03-N1 deneysel anlam seçimi; varsayılan sürüm S02'dir")
    parser.add_argument("text", nargs="?")
    parser.add_argument("--file", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if (args.text is not None) == (args.file is not None):
        parser.error("Metin veya --file seçeneklerinden tam birini verin.")
    result = make_runtime().analyze_sentence(read(args.file) if args.file else args.text)
    result["experiment"] = {"id": "S03-N1", "status": "EXPERIMENTAL_NOT_DEFAULT", "baseline": "S02-v0.1.0"}
    payload = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(payload, encoding="utf-8")
    else:
        print(payload, end="")

if __name__ == "__main__":
    main()
