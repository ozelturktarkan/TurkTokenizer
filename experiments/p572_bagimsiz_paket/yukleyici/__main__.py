"""Komut satırında bir cümle veya standart girdinin tamamı."""
import argparse
import json
import sys
from . import load, __version__

def main():
    parser = argparse.ArgumentParser(description="TürkTokenizer P571")
    parser.add_argument("--version", action="version", version=__version__)
    parser.add_argument("text", nargs="?")
    args = parser.parse_args()
    text = args.text if args.text is not None else sys.stdin.read()
    engine = load()
    result = engine.analyze_sentence(text)
    print(json.dumps(dict(input_ids=result["input_ids"],
                          decoded=engine.decode(result["input_ids"]),
                          spans=[{k: s[k] for k in ("start", "end", "route", "input_ids")}
                                 for s in result["spans"]]), ensure_ascii=False))

if __name__ == "__main__":
    main()
