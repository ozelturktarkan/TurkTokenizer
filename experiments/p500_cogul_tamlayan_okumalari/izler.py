"""P435 adaylarından ve P499 çiftlerinden etiketsiz alternatifler."""
import json
from experiments.p499_tamlayan_ve_sayi.izler import candidates
from .hazirla import HERE,A1,RUN,read,lines,require
from .dosya import atomic
from .bag import expand


def scan(out,lock,tick):
    require(lock["a1_contract_id"]==A1,"P21")
    excluded=set(read(HERE/"hedefler.json")["excluded"])
    pool=dict(candidates())
    records=[]
    for r in lines(RUN/"baglar.jsonl"):
        ids=r["positions"]
        raw,left,right=pool[tuple(ids)]
        require(raw==r["raw"] and not set(ids).intersection(excluded) and not r["applied"]
                and all(a in left and b in right for a,b in r["pairs"]),ids)
        focus=r["detail"] is not None
        extra=expand(r["pairs"],left,right) if focus else None
        records.append(dict(positions=ids,raw=raw,pairs=r["pairs"],extra=extra,applied=False))
    require(len(records)==3532 and sum(r["extra"] is not None for r in records)==423,"Bağ envanteri")
    atomic(out/"baglar.jsonl","".join(json.dumps(v,ensure_ascii=False)+"\n" for v in records))
    atomic(out/"izler.jsonl",(RUN/"izler.jsonl").read_bytes())
    tick("423 bağlantı incelendi. 3.109 bağlantı ve 13 kontrol aktarıldı")
