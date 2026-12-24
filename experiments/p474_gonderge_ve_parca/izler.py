"""Önce adaylar ve bağlar çıkarılır. Beklentiler ölçümde açılır."""
import json
from context_p21 import prepare_text, MORPH_KINDS
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from experiments.p453_arac_adi.izler import load
from .hazirla import HERE, RUN, A1, read, lines, require
from .dosya import atomic
from .bag import inspect, window
from .koruma import extend


def scan(out,lock,tick):
    require(lock["a1_contract_id"]==A1,"P21")
    rules = Rules()
    data = read(HERE/"girdiler.json")
    plans = {sid:prepare_text(" ".join(words)) for sid,words in data.items()}
    forms = {p.text[u.start:u.end] for p in plans.values() for u in p.units if u.kind in MORPH_KINDS}
    bank = load(forms,lock,tick)
    traces, docs = [], []
    book = {}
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
        book[sid] = seq
        history = list(window(book,sid))
        for i in range(len(seq)):
            v = inspect(seq,i,history,rules)
            base = inspect(seq,i,[],rules) if history else v.copy()
            v["local"] = {field:base[field] for field in ("branch","kind","anchor","bridge","supported")}
            traces.append(v)
        if n%25==0 or n==len(data):
            tick(f"Gönderge ve parça · {n}/{len(data)} kayıt")
    tick("P473 · çatı yolları ve ek bağlam")
    old = {v["position"]:v for v in lines(RUN/"izler.jsonl") if not v.get("control_472")}
    for x in lines(RUN/"birimler.jsonl"):
        for i,u in enumerate(x["units"]):
            v = old[u["address"]]
            traces.append(dict(extend(x["units"],i,v),control_473=True))
    for name,rows in (("birimler",docs),("izler",traces)):
        atomic(out/(name+".jsonl"),"".join(json.dumps(r,ensure_ascii=False)+"\n" for r in rows))
