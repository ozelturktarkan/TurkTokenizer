"""P424 P21 önbelleğinde aday varlığı. Bir adayın varlığı kullanım etiketi değildir."""
from collections import defaultdict
import gzip
import json
from experiments.p424_train_kapsam.tarama import load_cache
from experiments.p482_kok_ve_gorev.tanik import norm
from experiments.p468_zaman_eylem_zinciri.bag import lower
from .hazirla import RAW,require
from .bag import family,IMP


def groups():
    return {"left":[],"right":[],"both":[]}


def outside(hits,doc,text,raw):
    data = groups()
    seen = set()
    texts = set()
    for sid,other,words,i,w,left,right in hits:
        if doc==other or text==words or lower(raw)==lower(w):
            continue
        side = "both" if left and right else "left" if left else "right"
        tag = other,lower(w),side
        if tag in seen or (words,lower(w),side) in texts:
            continue
        seen.add(tag)
        texts.add((words,lower(w),side))
        data[side].append(dict(sid=sid,document=other,position=f"{sid}/{i}",raw=w,
                               left=list(left),right=list(right)))
    return data


def collect(queries,excluded,expected,tick):
    specs = {s for s,_ in queries.values() if s[0]!=IMP}
    needed = {pos.rsplit("/",1)[0] for _,pos in queries}
    blocked = {k.rsplit("/",1)[0] for k in excluded}
    cache,_ = load_cache(expected,tick)
    hits,lookup,origin = defaultdict(list),{},{}
    sentences = tokens = 0
    with gzip.open(RAW,"rb") as f:
        for line in f:
            row=json.loads(line)
            sid,doc=row["id"],row["document"]
            raw=tuple(t["raw"] for t in row["tokens"])
            sentences+=1
            tokens+=len(raw)
            if sid in needed:
                origin[sid]=doc,raw
            if sid in blocked:
                continue
            words=None
            for i,w in enumerate(raw):
                if w not in lookup:
                    item=cache.get(w)
                    evidence=[]
                    if item and item["search_complete"] and item["candidate_keys"]:
                        for s in specs:
                            left,right=family(s,tuple(item["candidate_keys"]))
                            if left or right:
                                evidence.append((s,left,right))
                    lookup[w]=evidence
                for s,left,right in lookup[w]:
                    if words is None:
                        words=norm(raw)
                    hits[s].append((sid,doc,words,i,w,left,right))
    require(sentences==expected["sentences"] and tokens==expected["tokens"],"TRAIN boyutu")
    result={}
    for key,(spec,text) in queries.items():
        sid,idx=key[1].rsplit("/",1)
        doc,raw=origin[sid]
        require(raw==text,key)
        result[key]=outside(hits[spec],doc,norm(raw),raw[int(idx)])
    tick(f"{sentences} TRAIN cümlesi · {len(queries)} karşılaştırma")
    return result
