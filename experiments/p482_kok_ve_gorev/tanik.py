"""Yalnız TRAIN ham biçimleri ile makbuzlu P424 tamlama izlerinden dış belge tanığı."""
from collections import defaultdict
import gzip
import json
from itertools import zip_longest
from experiments.p468_zaman_eylem_zinciri.bag import lower
from .hazirla import RAW, EDGES, require, lines


def norm(words):
    return tuple(lower(w) for w in words)


def cues(words,edges,roots):
    signals = set()
    for e in edges:
        if e.get("ek")!="hypothesis":
            continue
        for field in ("gen","heads"):
            vals = e[field]
            if len(vals)==1 and vals[0] in roots:
                signals.add((vals[0],"NOUN"))
    for i,w in enumerate(words):
        if w in roots and ((i>0 and words[i-1] in {"çok","daha","en","pek"}) or
                           (i+1<len(words) and words[i+1]=="bir")):
            signals.add((w,"ADJ"))
    return signals


def outside(rows,doc,current):
    # Bir belge bir oy verir. Aynı cümle farklı belgelerde tekrarlansa da tek kanıt.
    counts = {}
    for tag in ("NOUN","ADJ"):
        seen = set()
        docs = {}
        for kind,other,sid,text in rows:
            if kind!=tag or doc==other or text==current or text in seen or other in docs:
                continue
            docs[other]=sid
            seen.add(text)
        counts[tag] = list(docs.values())
    return counts


def collect(queries,excluded,cache,tick):
    if not queries:
        return {}
    roots = {root for root,text in queries.values()}
    needed = {addr.rsplit("/",1)[0] for n,addr in queries}
    blocked = {addr.rsplit("/",1)[0] for addr in excluded}
    evidence = defaultdict(list)
    origin = {}
    sentences = words_seen = 0
    with gzip.open(RAW,"rb") as f:
        for line,row in zip_longest(f,lines(EDGES)):
            require(line is not None and row is not None,"P15 ve P424 satır sayısı")
            data = json.loads(line)
            sid,doc = row["sid"],row["document"]
            raw = tuple(t["raw"] for t in data["tokens"])
            require(data["id"]==sid and data["document"]==doc and len(raw)==row["tokens"],sid)
            sentences += 1
            words_seen += len(raw)
            if sid in needed:
                origin[sid] = doc,raw
            if sid in blocked:
                continue
            words = norm(raw)
            for root,kind in cues(words,row["edges"],roots):
                evidence[root].append((kind,doc,sid,words))
    require(sentences==cache["sentences"] and words_seen==cache["tokens"],"TRAIN boyutu")
    result = {}
    for key,(root,words) in queries.items():
        sid = key[1].rsplit("/",1)[0]
        if sid in origin and origin[sid][1]==words:
            result[key]=outside(evidence[root],origin[sid][0],norm(words))
    tick(f"{sentences} TRAIN cümlesi · {len(result)}/{len(queries)} kök sorgusu hizalandı")
    return result
