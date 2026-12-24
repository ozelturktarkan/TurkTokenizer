"""Kararlar sabitlenene kadar P509 hedef, grup ve eski önerileri okunmaz."""
from collections import defaultdict
import gzip
import json
from experiments.p507_lik_yumusamasi.bag import catalog
from .hazirla import A1,HERE,TRAIN,CACHE,RUN,REGISTRY,read,require,table
from .dosya import save
from .bag import key,split_trace,dimensions
from .kisi import cue


def stream(path):
    with gzip.open(path,"rb") as f:
        for line in f:
            yield json.loads(line)


def scan(out,lock,tick):
    require(lock["a1_contract_id"]==A1,"P21")
    plan=read(HERE/"hedefler.json")
    inv=plan["expected"]
    samples=plan["samples"]
    pairs=catalog(read(REGISTRY)["records"])
    prev={r["raw"]:r for r in stream(RUN/"izler.jsonl.gz")}
    require(len(pairs)==8 and set(prev)==set(samples.values()),"Yazımlar ve ekler")
    edges=defaultdict(set)
    seen=set()
    paths=[]
    for t in table(RUN/"ek_izleri.tsv"):
        raw=t["raw"]
        orig=t["original"]
        require(t["enabled"] in ("True","False") and orig in prev[raw]["keys"]
                and prev[raw]["word"]==t["word"],raw)
        parsed=split_trace(raw,t,pairs)
        enabled=t["enabled"]=="True"
        if enabled:
            edges[raw].add((orig,t["candidate"]))
        seen.add(raw)
        paths.append(dict(raw=raw,analysis=t["analysis"],word=t["word"],enabled=enabled,
                          record=t["record"],partner=t["partner"],original=orig,view=t["candidate"],
                          rest=t["rest"],cut=int(t["cut"]),**parsed))
    require(len(paths)==inv["traces"] and seen==set(prev),"Fiziksel yollar")
    tick("Ham cümleler ve kayıtlı komşu adayları")
    by_id=defaultdict(list)
    for addr in samples:
        sid,position=addr.split("/")
        by_id[sid].append((addr,int(position)))
    texts={}
    wanted=set()
    for row in stream(TRAIN):
        sid=row["id"]
        if sid not in by_id:
            continue
        words=[v["raw"] for v in row["tokens"]]
        for a,i in by_id.pop(sid):
            require(words[i]==samples[a] and a not in texts,a)
            texts[a]=(words,i,row["document"])
            wanted.update(words[max(0,i-2):i+13])
        if not by_id:
            break
    require(not by_id and texts.keys()==samples.keys(),"Adres kapsamı")
    lex={}
    for r in stream(CACHE):
        if r["raw"] in wanted and r["complete"]:
            lex[r["raw"]]=r["keys"]
    require(all(lex.get(w)==p["keys"] for w,p in prev.items()) and
            sum(len(p["keys"]) for p in prev.values())==inv["keys"],"P508 ve P509 adayları")
    forms={}
    for raw,p in prev.items():
        variants=sorted({v for _,v in edges[raw]})
        forms[raw]=dict(word=p["word"],keys=p["keys"],edges=sorted(edges[raw]),
                        views=variants,dimensions=dimensions(variants))
    save(out/"girdiler.json",dict(phase="P510",source_run=RUN.name,forms=forms,paths=paths,applied=False))
    with gzip.open(out/"izler.jsonl.gz","wt",encoding="utf8",newline="\n") as f:
        for addr,raw in samples.items():
            words,i,doc=texts[addr]
            clue=cue(words,i,forms[raw]["views"],lex)
            context=" ".join(words[:i]+["["+raw+"]"]+words[i+1:])
            f.write(key(dict(address=addr,raw=raw,document=doc,context=context,**clue))+"\n")
    tick(f"{len(paths)} fiziksel iz ve {len(texts)} ham bağlam sabitlendi")
