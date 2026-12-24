"""Yalnız kapatılmış P493 önerileri ve dondurulmuş aday kayıtları."""
from collections import defaultdict
import gzip
import json
from .bag import family,project
from .dosya import atomic,save
from .hazirla import A1,HERE,RUN,PARENT,DELTA,read,lines,require


def load(wanted,expected,tick):
    cache={}
    for name,path in (("parent",PARENT),("delta",DELTA)):
        seen=set()
        with gzip.open(path,"rb") as fp:
            for line in fp:
                row=json.loads(line)
                raw=row["raw"]
                require(raw not in seen,raw)
                seen.add(raw)
                if raw not in wanted:
                    continue
                paths=defaultdict(list)
                for item in row["paths"]:
                    if item["key"] in wanted[raw]:
                        paths[item["key"]].append(item)
                cache[raw]=dict(source=name,complete=row["search_complete"],paths=dict(paths))
        require(len(seen)==expected[name],name)
        tick(f"{name} · {len(seen)} kayıt")
    return cache


def scan(out,lock,tick):
    require(lock["a1_contract_id"]==A1,"P21")
    source=[]
    wanted=defaultdict(set)
    for v in lines(RUN/"izler.jsonl"):
        keys=v["probe"]["decision"]["paths"]
        source.append((v["package"],v["position"],v["raw"],keys))
        for k in keys:
            if family(k):
                wanted[v["raw"]].add(k)
    require(len(source)==6887 and wanted,"P493 izleri")
    cache=load(wanted,read(HERE/"preparation.json")["inventory"]["cache"],tick)
    save(out/"fizik.json",cache)
    records=[]
    for package,pos,raw,keys in source:
        row=project(raw,keys,cache.get(raw))
        records.append(dict(package=package,position=pos,raw=raw,**row,applied=False))
    atomic(out/"izler.jsonl","".join(json.dumps(r,ensure_ascii=False)+"\n" for r in records))
    tick(f"{len(wanted)} yazım, 6.887 iz ve dört görünüm kapandı")
