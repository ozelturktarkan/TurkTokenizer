"""P494 fiil görünümünü koru. Kaynak etiketleri ölçüm aşamasında açılır."""
from collections import defaultdict
import json
from experiments.p494_ken_son_etiket.izler import load
from .bag import pair,views
from .dosya import atomic,save
from .hazirla import A1,HERE,RUN,read,lines,require


def scan(out,lock,tick):
    require(lock["a1_contract_id"]==A1,"P21")
    rows=[]
    wanted=defaultdict(set)
    for row in lines(RUN/"izler.jsonl"):
        keys=row["modes"]["verb"]
        raw=row["raw"]
        if pair(keys):
            wanted[raw].update(keys)
        rows.append((row["package"],row["position"],raw,keys))
    require(len(rows)==6887 and wanted,"P494 kapsamı")
    cache=load(wanted,read(HERE/"preparation.json")["inventory"]["cache"],tick)
    save(out/"fizik.json",cache)
    traces=[]
    for package,pos,raw,keys in rows:
        choice=views(raw,keys,cache.get(raw))
        traces.append(dict(package=package,position=pos,raw=raw,**choice,applied=False))
    atomic(out/"izler.jsonl","".join(json.dumps(v,ensure_ascii=False)+"\n" for v in traces))
    tick(f"{len(wanted)} yazım ve 6.887 iz sabitlendi")
