"""Kaynak etiketleri açılmadan P497 ve P465 izlerinin birleştirilmesi."""
import json
from .hazirla import A1,HERE,RUN,P416,SOURCES,read,lines,require
from .dosya import atomic
from .bag import align,project


def specifications():
    return {r["id"]+"."+str(i):b["match"] for r in read(P416/"kurallar.json")["rules"]
            for i,b in enumerate(r.get("branches",[]),1) if r["id"] in ("K03","K08")}


def scan(out,lock,tick):
    require(lock["a1_contract_id"]==A1,"P21")
    goal=read(HERE/"hedefler.json")
    excluded=set(goal["excluded"])
    focus=set(goal["focus"])
    specs=specifications()
    words={u["address"]:u for s in lines(SOURCES[453]/"izler.jsonl") for u in s["units"]}
    prior={r["position"]:r["compound"]["ortak"] for r in lines(SOURCES[465]/"izler.jsonl")
           if r["position"] in focus}
    require(set(prior)==focus,"P465 kayıtları")
    rows=[]
    for row in lines(RUN/"izler.jsonl"):
        pos=row["position"]
        require(not row["applied"] and pos not in excluded and row["anchor"] not in excluded,pos)
        if row["package"]==465:
            require(pos in focus and set(row["branches"])=={"K08.2"},pos)
            record=align(row,prior[pos],words,specs,excluded)
            row=project(row,record,specs)
        rows.append(row)
    require(len(rows)==393 and sum("detail" in r for r in rows)==5,"Tarama")
    atomic(out/"izler.jsonl","".join(json.dumps(r,ensure_ascii=False)+"\n" for r in rows))
    atomic(out/"baglar.jsonl",(RUN/"baglar.jsonl").read_bytes())
    tick("Beş öbek kaydedildi. Diğer 388 iz ve 3.532 bağlantı aktarıldı")
