"""P482 tanıklarını denetle. Her belge ve aynı cümle her türde en çok bir kez sayılır."""
from collections import defaultdict
import gzip
from itertools import zip_longest
import json

from experiments.p424_train_kapsam.tarama import load_cache
from experiments.p482_kok_ve_gorev.tanik import cues, norm
from .hazirla import RAW, EDGES, require, lines
from .bag import check_use


def keys_for(raw,cache):
    item = cache.get(raw)
    return item["candidate_keys"] if item and item["search_complete"] else ()


def select(records,doc,text,prior):
    filtered,expanded = [],[]
    docs = set()
    texts = set()
    seen = set()
    checks = []
    for r in records:
        sid,other,words,i,j,k,reason = r
        if other==doc or text==words:
            continue
        existing = sid in prior
        chosen = bool(k and other not in docs and words not in texts)
        if chosen:
            expanded.append(sid)
            docs.add(other)
            texts.add(words)
        if existing:
            seen.add(sid)
            if k:
                filtered.append(sid)
        if existing or chosen:
            checks.append(dict(sid=sid,document=other,previous=existing,valid=bool(k),selected=chosen,
                               word=i,head=j,key=k,reason=reason))
    require(set(prior)==seen and len(seen)==len(prior),"Önceki tanık eksik")
    return sorted(filtered),sorted(expanded),checks


def collect(queries,excluded,expected,tick):
    roots = {root for root,_,_,_ in queries.values()}
    roots.update(r for _,_,_,others in queries.values() for r in others)
    needed = {pos.rsplit("/",1)[0] for n,pos in queries}
    blocked = {pos.rsplit("/",1)[0] for pos in excluded}
    cache,_ = load_cache(expected,tick)
    evidence = defaultdict(list)
    origin = {}
    sentences = words_seen = 0
    with gzip.open(RAW,"rb") as f:
        for line,row in zip_longest(f,lines(EDGES)):
            require(line is not None and row is not None,"P15 ve P424 satır sayısı")
            item = json.loads(line)
            sid,doc = item["id"],item["document"]
            raw = tuple(t["raw"] for t in item["tokens"])
            require(sid==row["sid"] and doc==row["document"] and len(raw)==row["tokens"],sid)
            sentences += 1
            words_seen += len(raw)
            if sid in needed:
                origin[sid] = doc,raw
            if sid in blocked:
                continue
            words = norm(raw)
            hits = cues(words,row["edges"],roots)
            if not hits:
                continue
            keys = [keys_for(w,cache) for w in raw]
            for root,kind in sorted(hits):
                result = check_use(words,row["edges"],keys,root,kind)
                evidence[root,kind].append((sid,doc,words,*result))
    require(sentences==expected["sentences"] and words_seen==expected["tokens"],"TRAIN boyutu")
    proofs = {}
    for key,(root,text,prior,others) in queries.items():
        sid = key[1].rsplit("/",1)[0]
        doc,raw = origin[sid]
        require(raw==text,sid)
        proof = dict(root=root,document=doc,previous=prior,filtered={},expanded={},other_nouns={},records=[])
        for kind in ("NOUN","ADJ"):
            kept,all_docs,checks = select(evidence[root,kind],doc,norm(raw),prior[kind])
            proof["filtered"][kind] = kept
            proof["expanded"][kind] = all_docs
            proof["records"].extend(dict(q,kind=kind,root=root) for q in checks)
        for other in sorted(others):
            _,all_docs,checks = select(evidence[other,"NOUN"],doc,norm(raw),[])
            if all_docs:
                proof["other_nouns"][other] = all_docs
                proof["records"].extend(dict(q,kind="NOUN",root=other) for q in checks)
        proofs[key] = proof
    tick(f"{sentences} TRAIN cümlesi · {len(proofs)} kök sorgusu")
    return proofs
