"""Arşivdeki hedefleri açmadan cümleleri tek geçişte tara."""
import json
from context_p21 import prepare_text, MORPH_KINDS
from experiments.p453_arac_adi.izler import load
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from .hazirla import HERE, A1, read, require
from .dosya import atomic
from .bag import inspect


def scan(out, lock, tick):
    require(lock["a1_contract_id"]==A1,"P21")
    data = read(HERE/"girdiler.json")
    plans = {sid:prepare_text(text) for sid,text in data.items()}
    words = {p.text[u.start:u.end] for p in plans.values() for u in p.units if u.kind in MORPH_KINDS}
    bank = load(words,lock,tick)
    rules = Rules()
    require(len(rules.controls)==55 and len(plans)==20,"Kapsam")
    traces, docs = [], []
    for n,(sid,p) in enumerate(plans.items(),1):
        units = []
        for u in p.units:
            if u.kind=="LAYOUT":
                continue
            raw = p.text[u.start:u.end]
            word = u.kind in MORPH_KINDS
            origin, rec = bank[raw] if word else (None,None)
            if word:
                require(rec["raw"]==raw and isinstance(rec["search_complete"],bool),raw)
            keys = sorted({z["key"] for z in rec["paths"]}) if word else []
            addr = sid+"/"+str(len(units))
            require(addr not in rules.controls,addr)
            units.append(dict(address=addr,start=u.start,end=u.end,raw=raw,word=word,group=u.group,
                              complete=word and rec["search_complete"],keys=keys,origin=origin))
        require(data[sid]==p.text==" ".join(v["raw"] for v in units),sid)
        docs.append(dict(sid=sid,units=units))
        traces.extend(inspect(units,i,rules) for i,u in enumerate(units) if u["word"])
        if n%5==0:
            tick(f"K07.1–4 · {n}/{len(plans)} cümle kaydı")
    for name, rows in (("birimler",docs),("izler",traces)):
        atomic(out/(name+".jsonl"),"".join(json.dumps(v,ensure_ascii=False)+"\n" for v in rows))
