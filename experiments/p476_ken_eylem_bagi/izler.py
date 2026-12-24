"""Önce adaylar ve bağlar çıkarılır. Beklentiler ölçümde açılır."""
import json
from context_p21 import prepare_text, MORPH_KINDS
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from experiments.p453_arac_adi.izler import load
from .hazirla import HERE, RUN468, RUN470, A1, read, lines, require
from .dosya import atomic
from .bag import evaluate, successor


def scan(out,lock,tick):
    require(lock["a1_contract_id"]==A1,"P21")
    rules = Rules()
    data = read(HERE/"ek.json")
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
    prior = {v["position"]:v for v in lines(RUN470/"izler.jsonl") if v.get("control_468")}
    base = list(lines(RUN468/"birimler.jsonl"))
    require(len(base)==153 and len(prior)==2768,"P468 ve P470")
    for n,x in enumerate(base,1):
        sid,seq = x["code"],x["units"]
        extra = book.get(successor(sid),[])
        for i,u in enumerate(seq):
            k = u["address"]
            old = prior[k]
            require(k not in rules.controls and old["kept"]==u["keys"] and old["raw"]==u["raw"],k)
            here,full = evaluate(seq,i,old,extra,rules)
            traces.append(dict(position=k,raw=u["raw"],old=old,local=here,full=full))
        if n%40==0 or n==len(base):
            tick(f"Zaman bağı ve eylemler · {n}/{len(base)} cümle")
    for name,rows in (("birimler",base+docs),("izler",traces)):
        atomic(out/(name+".jsonl"),"".join(json.dumps(r,ensure_ascii=False)+"\n" for r in rows))
