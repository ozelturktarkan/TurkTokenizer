"""Karar aşamasında grup adresi, kaynak etiketi, eski model kararı ve ajan notu yok."""
from collections import defaultdict
import gzip
import json
from experiments.p510_kok_siniri_cekim.bag import key
from .hazirla import A1,HERE,RUN,CACHE,TRAIN,read,require
from .dosya import save
from .kisi import paired,zone,inspect


def stream(file):
    with gzip.open(file,"rb") as fp:
        for line in fp:
            yield json.loads(line)


def scan(out,lock,tick):
    require(lock["a1_contract_id"]==A1,"P21")
    samples=read(HERE/"hedefler.json")["samples"]
    forms=read(RUN/"girdiler.json")["forms"]
    old={x["address"]:x for x in stream(RUN/"izler.jsonl.gz")}
    require(old.keys()==samples.keys() and set(samples.values())==set(forms),"P510 kayıtları")
    wanted=defaultdict(list)
    for a in samples:
        sid,j=a.rsplit("/",1)
        wanted[sid].append((a,int(j)))
    texts={}
    neighbors=set()
    for doc in stream(TRAIN):
        if doc["id"] not in wanted:
            continue
        words=[t["raw"] for t in doc["tokens"]]
        for a,j in wanted.pop(doc["id"]):
            context=" ".join(words[:j]+["["+words[j]+"]"]+words[j+1:])
            require(words[j]==samples[a]==old[a]["raw"] and old[a]["context"]==context
                    and doc["document"]==old[a]["document"],a)
            texts[a]=(j,words)
            neighbors.update(words[max(0,j-5):j])
        if not wanted:
            break
    require(not wanted,"Eksik cümle")
    tick("Sabit komşu adayları ve P510 kişi çiftleri")
    lex={row["raw"]:row["keys"] for row in stream(CACHE) if row["raw"] in neighbors and row["complete"]}
    require(all(lex.get(w)==f["keys"] for w,f in forms.items() if w in neighbors),
            "Komşu ve hedef adayı")
    decisions={w:paired(f["views"]) for w,f in forms.items()}
    with gzip.open(out/"izler.jsonl.gz","wt",encoding="utf8",newline="\n") as dst:
        for a,raw in samples.items():
            i,words=texts[a]
            pairs=decisions[raw]
            previous={k:old[a][k] for k in ("cue","suggest","evidence")}
            r=inspect(words,i,pairs,lex,previous)
            dst.write(key(dict(address=a,raw=raw,group=zone(pairs),before=previous,**r))+"\n")
    save(out/"girdiler.json",dict(phase="P511",source_run=RUN.name,pairs=decisions,forms=len(forms),
         positions=len(texts),neighbors=len(neighbors),cached=len(lex),applied=False))
