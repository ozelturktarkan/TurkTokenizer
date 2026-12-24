"""Kayıtlı P458 sözcük izleriyle tüm uygun sol tür rakiplerini tara."""
import json
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from .hazirla import BASE,HERE,RUN,A1,lines,read,require
from .bag import context,decide


def scan(out,lock,tick):
    require(lock["a1_contract_id"]==A1,"P21")
    data=read(HERE/"girdiler.json")
    prior={t["position"]:t for t in lines(RUN/"izler.jsonl")}
    records=list(lines(BASE))
    side=read(RUN/"kontroller.json")
    separate={r["position"] for r in side["separate"]}
    excluded=separate|set(side["remaining"])|{side["genitive"]["position"]}
    rules=Rules()
    require(len(rules.controls)==55 and len(excluded)==54 and len(records)==len(data)==84 and len(prior)==1220,"Kapsam")
    blocked=set(rules.controls)|excluded
    index=context(records,prior,blocked)
    with (out/"izler.jsonl").open("w",encoding="utf8",newline="\n") as f:
        for n,row in enumerate(records,1):
            units=row["units"]
            require(data[row["sid"]]==" ".join(u["raw"] for u in units),row["sid"])
            for i,u in enumerate(units):
                if u["word"]:
                    t=decide(rules,units,i,prior,index,blocked)
                    f.write(json.dumps(t,ensure_ascii=False)+"\n")
            if n%20==0 or n==len(data):
                tick(f"K01.1 ve K03.3 · {n}/{len(data)} cümle kaydı")
