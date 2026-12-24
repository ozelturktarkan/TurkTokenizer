"""Preserve the original CoNLL17 Wikipedia article group, including across shards."""
from concurrent.futures import ProcessPoolExecutor
import gzip
import lzma
from pathlib import Path
import sys
import unicodedata

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.p177_document_train.sources import MAT, compact, conllu_rows, sentence_key


def scan(file):
    out = MAT/"evidence"/(file.stem+".jsonl.gz")
    tmp = out.with_suffix(".part")
    n = 0
    with lzma.open(file,"rt",encoding="utf8") as stream, gzip.open(tmp,"wt",encoding="utf8",compresslevel=1) as dest:
        doc = text = ""
        lines = []
        for line_no,line in enumerate(stream,1):
            line = line.rstrip("\r\n")
            if line.startswith("# newdoc"):
                title = line.partition("=")[2].strip()
                doc = "wiki:"+sentence_key(unicodedata.normalize("NFC",title.replace("_"," "))) if title else ""
            elif line.startswith("# text ="):
                text = line.partition("=")[2].strip()
                sid = f"{file.name}/{line_no}"
            elif line and line[0].isdigit():
                lines.append(line)
            elif not line:
                if doc and text:
                    for row in conllu_rows(text,sid,lines,doc):
                        dest.write(compact(row)+"\n")
                        n += 1
                text = ""
                lines.clear()
        if doc and text:
            for row in conllu_rows(text,sid,lines,doc):
                dest.write(compact(row)+"\n")
                n += 1
    tmp.replace(out)
    return (file.name,n)


if __name__ == "__main__":
    files = [f for f in sorted(MAT.glob("tr-*wiki*.conllu.xz")) if not (MAT/"evidence"/(f.stem+".jsonl.gz")).exists()]
    with ProcessPoolExecutor(max_workers=4) as pool:
        for result in pool.map(scan,files):
            print(*result,flush=True)
