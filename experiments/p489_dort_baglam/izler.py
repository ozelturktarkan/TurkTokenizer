"""Öneri izi kapanana kadar P488 kararları ve kaynak anahtarları okunmaz."""
import json
from experiments.p474_gonderge_ve_parca.bag import window as prior_records
from .hazirla import BANK,A1,require,lines
from .dosya import atomic
from .bag import evaluate


def clean(units):
    return [{field:w[field] for field in ("raw","group","word","complete","keys")} for w in units]


def history_for(code,book):
    if code not in book or not code.rpartition(".")[2].isdecimal():
        return []
    return list(prior_records(book,code))


def scan(out,lock,tick):
    require(lock["a1_contract_id"]==A1,"P21")
    records=[]
    inputs=[]
    book={v["code"]:clean(v["units"]) for v in lines(BANK[474]/"birimler.jsonl")}
    for n in range(466,475):
        for doc in lines(BANK[n]/"birimler.jsonl"):
            units=doc["units"]
            code=units[0]["address"].rsplit("/",1)[0]
            seq=clean(units)
            past=history_for(code,book)
            inputs.append(dict(package=n,units=units))
            for i,w in enumerate(units):
                if n==466 and not w["word"]:
                    continue
                probes=evaluate(seq,i,past)
                records.append(dict(package=n,position=w["address"],raw=w["raw"],probes=probes,
                                    available=len(past),applied=False))
        tick(f"P{n} dahil {len(records)} iz")
    require(len(records)==6834 and len({(r["package"],r["position"]) for r in records})==6834,"İz kapsamı")
    for f,rows in (("birimler.jsonl",inputs),("izler.jsonl",records)):
        atomic(out/f,"".join(json.dumps(v,ensure_ascii=False)+"\n" for v in rows))
