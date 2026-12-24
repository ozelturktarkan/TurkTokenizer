"""Hedef listesi ve etiketler açılmadan tüm sözcükleri kaydet."""
import json
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from .hazirla import BASE,HERE,RUN,A1,exclusions,read,lines,require
from .bag import sentence
from .dosya import atomic


def scan(out,lock,tick):
    require(lock["a1_contract_id"]==A1,"P21")
    data=read(HERE/"girdiler.json")
    records=list(lines(BASE))
    old={v["position"]:v for v in lines(RUN/"izler.jsonl")}
    rules=Rules()
    blocked=exclusions()|set(rules.controls)
    require(len(blocked)==109 and len(records)==len(data)==84 and len(old)==1220,"Kapsam")
    buf=[]
    for n,row in enumerate(records,1):
        units=row["units"]
        require(data[row["sid"]]==" ".join(u["raw"]for u in units),row["sid"])
        found=sentence(units,blocked,rules)
        for u in units:
            if not u["word"]:
                continue
            k=u["address"]
            prior=old[k]
            require(prior["kept"]==u["keys"] and not prior["applied"],k)
            v=dict(position=k,raw=u["raw"],kept=u["keys"],applied=False,relation=found.get(k),
                   scope=prior["scope"],outer=prior["outer"],prior_common=prior["prior_common"],
                   assessment=prior["assessment"],context=prior["context"])
            buf.append(json.dumps(v,ensure_ascii=False)+"\n")
        if n%20==0 or n==len(records):
            tick(f"K18.2 · {n}/{len(records)} cümle kaydı")
    require(len(buf)==len(old),"Sözcük sayısı")
    atomic(out/"izler.jsonl","".join(buf))
