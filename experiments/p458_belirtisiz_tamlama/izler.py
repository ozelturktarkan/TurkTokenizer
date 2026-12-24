"""P453 birimlerinde K03.3 taraması. Eski öneri ve kaynak yolu kullanılmaz."""
import json
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from .hazirla import HERE, BASE, A1, PREVIOUS_RUN, lines, read, require
from .bag import inspect_pair, sentence_id, build_index, decide


def scan(out, lock, tick):
    require(lock["a1_contract_id"]==A1,"P21")
    data=read(HERE/"girdiler.json")
    rules=Rules()
    # Yalnız önceden ayrılmış iki adresi tanık havuzundan çıkar.
    excluded=set(read(PREVIOUS_RUN/"kontroller.json")["separate"])
    require(len(excluded)==2 and len(rules.controls)==55, "Kontroller")
    sentences=[]
    for row in lines(BASE):
        units=row["units"]
        require(data[row["sid"]]==" ".join(u["raw"] for u in units),row["sid"])
        traces=[inspect_pair(units,i,rules.controls) for i,v in enumerate(units) if v["word"]]
        sentences.append((sentence_id(units),traces))
    require(len(sentences)==len(data)==84,"Kapsam")
    index=build_index(sentences,excluded)
    with (out/"izler.jsonl").open("w",encoding="utf8",newline="\n") as f:
        for n,(content,traces) in enumerate(sentences,1):
            for t in traces:
                f.write(json.dumps(decide(rules,t,content,index),ensure_ascii=False)+"\n")
            if n%20==0 or n==len(sentences):
                tick(f"K03.3 · {n}/{len(sentences)} cümle kaydı")
