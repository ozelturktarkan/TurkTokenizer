"""Kapanmış P495 izleri, P493 birimleri ve etiketsiz tanık kayıtları."""
import json
from .bag import views
from .dosya import atomic,save
from .hazirla import A1,RUN,QUESTIONS,PANEL,WITNESSES,lines,require


def evidence():
    pool={}
    for row in lines(WITNESSES):
        p=row.get("proof")
        if not p:
            continue
        root,doc=p["root"],p["document"]
        data={}
        for field in ("filtered","expanded"):
            data[field]={}
            for kind,ids in p[field].items():
                docs={sid.rpartition(".")[0] for sid in ids}
                require(doc not in docs and all(docs),"Belge çakışması")
                data[field][kind]=sorted(docs)
        current=pool.setdefault(doc,{}).setdefault(root,data)
        require(current==data,"Aynı kök ve belge için çelişen tanık")
    return pool


def scan(out,lock,tick):
    require(lock["a1_contract_id"]==A1,"P21")
    history=list(lines(RUN/"izler.jsonl"))
    focus={(r["package"],r["position"]) for r in history if len(r["modes"]["adj"])>1}
    units={}
    for doc in lines(PANEL/"birimler.jsonl"):
        for i,pos in enumerate(doc["positions"]):
            key=doc["package"],pos
            if key in focus:
                units[key]=(doc["units"],i,doc["code"].rpartition(".")[0])
    require(len(focus)==13 and units.keys()==focus,"Çoklu izler")
    pool=evidence()
    verified={}
    for row in lines(QUESTIONS/"izler.jsonl"):
        k=row["package"],row["position"]
        if k in focus:
            verified[k]={p["keys"]["COP_WHILE"]:p["keys"]["CONV_KEN"] for p in row["pairs"]
                         if p["verified"] and p["kind"]=="durum"}
    require(verified.keys()==focus,"P494 kayıtları")
    save(out/"taniklar.json",pool)
    result=[]
    for r in history:
        key=r["package"],r["position"]
        keys=r["modes"]["adj"]
        seq,i,doc=units.get(key,([],0,""))
        if key in focus:
            require(seq[i]["raw"]==r["raw"] and set(keys)<=set(seq[i]["keys"]),key)
        v=views(seq,i,keys,pool.get(doc,{}),verified.get(key,{}))
        result.append(dict(package=key[0],position=key[1],raw=r["raw"],**v,applied=False))
    require(len(result)==6887,"İz sayısı")
    atomic(out/"izler.jsonl","".join(json.dumps(r,ensure_ascii=False)+"\n" for r in result))
    tick("6.887 iz ve beş görünüm kapandı")
