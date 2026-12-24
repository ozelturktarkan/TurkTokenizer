"""60 adres için karar girdisini hazırla. Eski kararları yalnız ölçüm katmanı açar."""
import json
from experiments.p424_train_kapsam.tarama import load_cache
from experiments.p490_varlik_hareket.ek import aligned
from .hazirla import A1,HERE,RUN,read,lines,require
from .dosya import atomic
from .bag import evaluate,target

FIELDS=("raw","group","word","complete","keys")


def scan(out,lock,tick):
    require(lock["a1_contract_id"]==A1,"P21")
    addresses={}
    for doc in lines(RUN/"birimler.jsonl"):
        units=doc["units"]
        for i,u in enumerate(units):
            if not target(u):
                continue
            seq=[{k:w[k] for k in FIELDS} for w in units]
            record=dict(position=u["address"],index=i,units=seq)
            require(addresses.setdefault(u["address"],record)==record,u["address"])
    require(len(addresses)==7,"Yedi adres")
    tick("P490 kayıtlarından 53 ek cümle için P21 önbelleği")
    cache,_=load_cache(read(HERE/"preparation.json")["inventory"]["cache"],tick)
    for r in read(RUN/"ek_train.json")["rows"]:
        pos=r["position"]
        seq=aligned(r["words"],cache)
        i=int(pos.rsplit("/",1)[1])
        require(pos not in addresses and target(seq[i]) and seq[i]["raw"]==r["raw"],pos)
        addresses[pos]=dict(position=pos,index=i,units=seq)
    require(len(addresses)==60,"60 adres")
    traces=[]
    for row in addresses.values():
        seq,i=row["units"],row["index"]
        proposal=evaluate(seq,i)
        traces.append(dict(position=row["position"],raw=seq[i]["raw"],probe=proposal,applied=False))
    for name,items in (("birimler.jsonl",addresses.values()),("izler.jsonl",traces)):
        atomic(out/name,"".join(json.dumps(r,ensure_ascii=False)+"\n" for r in items))
