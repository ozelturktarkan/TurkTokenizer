"""Sadece aynı üç yazımı içeren ek TRAIN cümlelerinden etiketsiz karşılaştırma."""
from collections import Counter
import gzip
import json
from context_p21 import prepare_text,MORPH_KINDS
from experiments.p424_train_kapsam.tarama import load_cache
from experiments.p489_dort_baglam.bag import inflection
from experiments.p485_baglam_kaniti.bag import window
from .hazirla import RAW,require
from .bag import lower,paths,evaluate,FORMS


def norm(words):
    return tuple(lower(w) for w in words)


def exclusion(doc,words,seen_docs,seen_texts,used):
    if doc in seen_docs:
        return "belge"
    if words in seen_texts:
        return "metin"
    if words in used:
        return "tekrar"
    return None


def aligned(raw,cache):
    plan=prepare_text(" ".join(raw))
    slots={(w.start,w.end):w for w in plan.units if w.kind!="LAYOUT"}
    start=0
    seq=[]
    for w in raw:
        unit=slots.get((start,start+len(w)))
        word=bool(unit and unit.kind in MORPH_KINDS)
        row=cache.get(w) if word else None
        seq.append(dict(raw=w,group=unit.group if unit else None,word=word,
                        complete=bool(row and row["search_complete"]),keys=list(row["candidate_keys"]) if row else []))
        start+=len(w)+1
    return seq


def survey(inputs,excluded,expected,tick):
    known_docs=set()
    known_texts=set()
    for doc in inputs:
        units=doc["units"]
        sid=units[0]["address"].rsplit("/",1)[0]
        known_docs.add(sid.rpartition(".")[0])
        known_texts.add(norm([u["raw"] for u in units]))
    blocked={k.rsplit("/",1)[0] for k in excluded}
    cache,_=load_cache(expected,tick)
    selected=[]
    used=set()
    counts=Counter()
    with gzip.open(RAW,"rb") as stream:
        for line in stream:
            row=json.loads(line)
            raw=[t["raw"] for t in row["tokens"]]
            counts["sentences"]+=1
            counts["tokens"]+=len(raw)
            indices=[i for i,w in enumerate(raw) if lower(w) in FORMS]
            if not indices:
                continue
            sid,doc=row["id"],row["document"]
            words=norm(raw)
            counts["hits"]+=len(indices)
            why="kontrol" if sid in blocked else exclusion(doc,words,known_docs,known_texts,used)
            if why:
                counts[why]+=len(indices)
                continue
            used.add(words)
            seq=aligned(raw,cache)
            for i in indices:
                keys=paths(seq[i])
                old=inflection(keys,list(window(seq,i,-1,3)),list(window(seq,i,1,6))) if len(keys)>1 else None
                selected.append(dict(position=sid+"/"+str(i),document=doc,raw=raw[i],words=raw,keys=list(keys),
                                     prior=old,probe=evaluate(seq,i),applied=False))
    require(counts["sentences"]==expected["sentences"] and counts["tokens"]==expected["tokens"],"TRAIN")
    require(counts["hits"]==sum(counts[k] for k in ("kontrol","belge","metin","tekrar"))+len(selected),"Ek kapsam")
    tick(f"{len(selected)} ek TRAIN konumu · {len(used)} ayrı cümle")
    return dict(counts=dict(counts),rows=selected,applied=False)
