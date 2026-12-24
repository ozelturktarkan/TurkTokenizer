"""Önce adaylar ve bağlar çıkarılır. Beklentiler ölçümde açılır."""
import json
from context_p21 import prepare_text, MORPH_KINDS
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from experiments.p453_arac_adi.izler import load
from .hazirla import HERE, RUN, EARLIER, A1, read, lines, require
from .dosya import atomic
from .bag import inspect
from .koruma import repair_event, repair_time


def scan(out,lock,tick):
    require(lock["a1_contract_id"]==A1,"P21")
    rules = Rules()
    data = read(HERE/"girdiler.json")
    plans = {sid:prepare_text(" ".join(words)) for sid,words in data.items()}
    forms = {p.text[u.start:u.end] for p in plans.values() for u in p.units if u.kind in MORPH_KINDS}
    bank = load(forms,lock,tick)
    traces, docs = [], []
    for n,(sid,words) in enumerate(data.items(),1):
        plan = plans[sid]
        aligned = {(w.start,w.end):w for w in plan.units if w.kind!="LAYOUT"}
        seq, start = [], 0
        for j,w in enumerate(words):
            k = sid+"/"+str(j)
            token = aligned.get((start,start+len(w)))
            if token and token.kind in MORPH_KINDS:
                origin,row = bank[w]
                require(w==row["raw"] and type(row["search_complete"]) is bool,w)
                unit = dict(group=token.group,word=True,aligned=True,origin=origin,
                            complete=row["search_complete"],keys=sorted({x["key"] for x in row["paths"]}))
            else:
                unit = dict(group=token.group if token else None,word=False,aligned=token is not None,
                            origin=None,complete=False,keys=[])
            require(k not in rules.controls,k)
            seq.append(dict(unit,raw=w,address=k))
            start += len(w)+1
        docs.append(dict(code=sid,units=seq))
        traces.extend(inspect(seq,i,rules) for i in range(len(seq)))
        if n%25==0 or n==len(data):
            tick(f"Koşul ve birleşik yüklem · {n}/{len(data)} kayıt")
    tick("P469 ve P468 · önceki bağlar ve eylem yolları")
    latest, prior = {}, {}
    for v in lines(RUN/"izler.jsonl"):
        (prior if v.pop("control_468",False) else latest)[v["position"]] = v
    for x in lines(RUN/"birimler.jsonl"):
        for i,u in enumerate(x["units"]):
            v = repair_event(x["units"],i,latest[u["address"]],rules)
            traces.append(dict(v,control_469=True))
    for x in lines(EARLIER/"birimler.jsonl"):
        for i,u in enumerate(x["units"]):
            v = repair_time(x["units"],i,prior[u["address"]])
            traces.append(dict(v,control_468=True))
    for name,rows in (("birimler",docs),("izler",traces)):
        atomic(out/(name+".jsonl"),"".join(json.dumps(r,ensure_ascii=False)+"\n" for r in rows))
