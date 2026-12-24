"""Komut satırında bağımsız metin çözümleme. Karşılaştırma başlatmaz."""
import argparse
import json
from pathlib import Path
from . import load_p571

def main():
    parser=argparse.ArgumentParser(description="P571 · TürkTokenizer araştırma motoru")
    g=parser.add_mutually_exclusive_group(required=True)
    g.add_argument("--text",help="Çözümlenecek metin")
    g.add_argument("--file",type=Path,help="UTF-8 metin dosyası")
    args=parser.parse_args()
    text=args.text if args.text is not None else args.file.read_bytes().decode("utf8")
    engine=load_p571()
    res=engine.analyze_sentence(text)
    print(json.dumps(dict(raw=res["raw"],input_ids=res["input_ids"],layers=res["layers"],
          spans=[{k:v for k,v in s.items() if k in ("start","end","raw","input_ids","route","reason","p571")}
                 | {"chosen":s["accepted_path"]["key"] if s["accepted_path"] else None} for s in res["spans"]]),
          ensure_ascii=False,indent=2))

if __name__=="__main__":
    main()
