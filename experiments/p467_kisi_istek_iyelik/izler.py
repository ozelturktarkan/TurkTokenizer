"""P444'teki önceden çıkarılmış çiftler ile ham metinler. Hedef kayıtlarını açmaz."""
import json
from context_p21 import prepare_text, MORPH_KINDS
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from experiments.p453_arac_adi.izler import load
from .hazirla import HERE, BANK, RUN, A1, read, lines, require
from .dosya import atomic
from .bag import inspect
from .arayuz import compare


def scan(out,lock,tick):
    require(lock["a1_contract_id"]==A1,"P21")
    rules = Rules()
    data = read(HERE/"girdiler.json")
    old = {r["id"]:r for r in lines(BANK)}
    plans = {sid:prepare_text(" ".join(words)) for sid,words in data.items() if sid not in old}
    words = {p.text[u.start:u.end] for p in plans.values() for u in p.units if u.kind in MORPH_KINDS}
    bank = load(words,lock,tick)
    traces, docs = [], []
    for n,(sid,words) in enumerate(data.items(),1):
        cached = old.get(sid)
        pairs = cached["trace"]["modes"]["context"] if cached else []
        if cached:
            require(words==cached["words"] and cached["aligned"],sid)
        else:
            p = plans[sid]
            aligned = {(u.start,u.end):u for u in p.units if u.kind!="LAYOUT"}
        seq, start = [], 0
        for j,w in enumerate(words):
            k = ("P444/" if cached else "")+sid+"/"+str(j)
            if cached:
                u = cached["units"][j]
                unit = dict(u,group=0,word=True,aligned=True)
            else:
                token = aligned.get((start,start+len(w)))
                if token and token.kind in MORPH_KINDS:
                    origin,row = bank[w]
                    unit = dict(group=token.group,word=True,aligned=True,origin=origin,
                                complete=row["search_complete"],keys=sorted({x["key"] for x in row["paths"]}))
                else:
                    unit = dict(group=token.group if token else None,word=False,aligned=token is not None,
                                origin=None,complete=False,keys=[])
            if k in rules.controls:
                unit["group"] = None
            seq.append(dict(unit,raw=w,address=k))
            start += len(w)+1
        docs.append(dict(code=sid,units=seq,pairs=pairs))
        traces.extend(inspect(seq,i,pairs,rules) for i in range(len(seq)))
        if n%10==0 or n==len(data):
            tick(f"Kişi ve görev · {n}/{len(data)} kayıt")
    tick("P466 · önceki 20 kayıtta iki değişiklik ve koruma")
    prev = {r["position"]:r for r in lines(RUN/"izler.jsonl")}
    for row in lines(RUN/"birimler.jsonl"):
        seq = row["units"]
        for i,u in enumerate(seq):
            if u["word"]:
                z = compare(seq,i,prev[u["address"]],rules)
                traces.append(dict(z,control_466=True))
    for name,rows in (("birimler",docs),("izler",traces)):
        atomic(out/(name+".jsonl"),"".join(json.dumps(r,ensure_ascii=False)+"\n" for r in rows))
