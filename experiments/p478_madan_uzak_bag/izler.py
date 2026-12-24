"""P470 ana izlerini koru. Ek cümlelerde yalnız yeni uzak bağ önerisini izle."""
import json
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from .hazirla import BANK, A1, documents, lines, require
from .bag import evaluate
from .dosya import atomic


def scan(out, lock, tick):
    require(lock["a1_contract_id"]==A1,"P21")
    rules = Rules()
    docs = documents()
    prior = {r["position"]:r for r in lines(BANK[470]/"izler.jsonl") if r.get("control_469")}
    traces = []
    for n,doc in enumerate(docs,1):
        seq = doc["units"]
        for i,u in enumerate(seq):
            k = u["address"]
            if doc["probe"]:
                old = dict(position=k,raw=u["raw"],kept=u["keys"],applied=False,branch=None,
                           anchor=None,anchor_keys=[],event=None,event_keys=[],supported=[],frame=None,
                           reason="yalnız uzak bağ denetimi",signals=[])
            else:
                old = prior[k]
            require(k not in rules.controls and old["kept"]==u["keys"] and old["raw"]==u["raw"],k)
            local,full = evaluate(seq,i,old,rules)
            traces.append(dict(position=k,raw=u["raw"],probe=doc["probe"],old=old,local=local,full=full))
        if n==24 or n==len(docs):
            tick(f"Uzak bağ ve öbek sınırı · {n}/{len(docs)} kayıt")
    for name,rows in (("birimler",docs),("izler",traces)):
        atomic(out/(name+".jsonl"),"".join(json.dumps(r,ensure_ascii=False)+"\n" for r in rows))
