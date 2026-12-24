"""P498 bağlantılarını ve 13 kontrolü ölçümden önce sabitle."""
import json
from .hazirla import A1,HERE,RUN,P416,EDGES,NUMBER,PERSON,require,read,lines
from .bag import inspect,number,fits
from .dosya import atomic


def specifications():
    rules=next(v for v in read(P416/"kurallar.json")["rules"] if v["id"]=="K05")
    return {"K05."+str(i):b["match"] for i,b in enumerate(rules["branches"],1)}


def candidates():
    # P435 karma kaydından karar işlevine yalnız iki uçtaki adayları aç.
    for v in lines(EDGES):
        a,b=v["left"],v["right"]
        require(a["complete"] and b["complete"] and [a["address"],b["address"]]==v["addresses"],"P435")
        yield tuple(v["addresses"]),([a["raw"],b["raw"]],a["keys"],b["keys"])


def scan(out,lock,tick):
    require(lock["a1_contract_id"]==A1,"P21")
    goal=read(HERE/"hedefler.json")
    excluded=set(goal["excluded"])
    specs=specifications()
    pool=dict(candidates())
    data=[]
    for v in lines(RUN/"baglar.jsonl"):
        ids=v["positions"]
        raw,left,right=pool[tuple(ids)]
        pairs=v["valid"]
        require(raw==v["raw"] and not excluded.intersection(ids) and not v["applied"] and
                all(a in left and b in right for a,b in pairs),ids)
        detail=inspect(pairs,left,right,specs)
        ix=detail["modes"]["ilgi"] if detail else []
        require([pairs[i] for i in ix]==v["plural"],ids)
        data.append(dict(positions=ids,raw=raw,gate=v["gate"],pairs=pairs,detail=detail,applied=False))
    require(len(data)==len(pool)==3532 and sum(bool(v["detail"]) for v in data)==423,"Bağlantılar")
    def write(name,rows):
        atomic(out/name,"".join(json.dumps(r,ensure_ascii=False)+"\n" for r in rows))
    write("baglar.jsonl",data)
    tick("423 çoğul ilgi varsayımı ve 3.109 karşılaştırma bağlantısı kaydedildi")
    controls=[]
    for r in lines(NUMBER/"izler.jsonl"):
        pos=r["position"]
        if pos in goal["numbers"]:
            require(pos not in excluded and not r["applied"],pos)
            detail=number(r["kept"],list(r["paths"].values()),r["holder"],specs)
            controls.append(dict(package=457,position=pos,raw=r["raw"],anchor=None,applied=False,**detail))
    for r in lines(PERSON/"izler.jsonl"):
        if r.get("branch")!="K05.5":
            continue
        pos=r["position"]
        require(pos in goal["persons"] and pos not in excluded and not r["applied"],pos)
        paths=sorted(k for k in r["supported"] if k in r["kept"] and fits(k,"K05.5",specs))
        controls.append(dict(package=467,position=pos,raw=r["raw"],anchor=r["anchor"],paths=paths,applied=False))
    require(len(controls)==len({v["position"] for v in controls})==13,"Kontroller")
    write("izler.jsonl",controls)
    tick("Yedi sayı ve altı ikinci kişi kontrolü kaydedildi")
