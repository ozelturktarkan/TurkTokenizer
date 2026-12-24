"""Aynı donmuş cümlelerde bütün sözcükleri etiketsiz tara."""
import json
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from .hazirla import HERE,BASE,A1,lines,read,require
from .bag import evaluate


def scan(out,lock,tick):
    require(lock["a1_contract_id"]==A1,"P21")
    data=read(HERE/"girdiler.json")
    rules=Rules()
    require(len(rules.controls)==55,"Ayrı kontroller")
    with (out/"izler.jsonl").open("w",encoding="utf8",newline="\n") as stream:
        for n,r in enumerate(lines(BASE),1):
            sid,units=r["sid"],r["units"]
            require(data[sid]==" ".join(u["raw"] for u in units),sid)
            for i,u in enumerate(units):
                if u["word"]:
                    tr=evaluate(rules,units,i)
                    stream.write(json.dumps(tr,ensure_ascii=False)+"\n")
            if n%20==0 or n==len(data):
                tick(f"K04.1, K04.2 ve K04.3 · {n}/{len(data)} cümle kaydı")
