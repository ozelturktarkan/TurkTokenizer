"""389 soruyu ve geçmiş öneri dosyalarını açmadan ortak öneri izlerini üret."""
import json
from experiments.p474_gonderge_ve_parca.bag import window as preceding
from .hazirla import A1,BANK,RUN,PANEL,lines,require
from .dosya import atomic
from .bag import decide

FIELDS=("raw","group","word","complete","keys")


def clean(units):
    return [{key:w[key] for key in FIELDS} for w in units]


def adjacent(code,pool):
    doc,_,n=code.rpartition(".")
    return pool.get(doc+"."+str(int(n)+1),[]) if doc and n.isdecimal() else []


def contexts():
    # Aynı menü cümlesinin üç görevini sakla, ek sette tekrar sayma.
    existing=set()
    for r in lines(PANEL/"birimler.jsonl"):
        units=r["units"]
        existing.update(u["address"] for u in units)
        yield dict(package=r["package"],code=units[0]["address"].rsplit("/",1)[0],
                   positions=[u["address"] for u in units],units=clean(units),only=None)
    for r in lines(RUN/"birimler.jsonl"):
        if r["position"] in existing:
            continue
        code=r["position"].rsplit("/",1)[0]
        n=r["index"]
        yield dict(package="ek",code=code,positions=[code+"/"+str(j) for j in range(len(r["units"]))],
                   units=clean(r["units"]),only=n)


def scan(out,lock,tick):
    require(lock["a1_contract_id"]==A1,"P21")
    history={v["code"]:clean(v["units"]) for v in lines(BANK[474]/"birimler.jsonl")}
    later={v["code"]:clean(v["units"]) for v in lines(BANK[477]/"birimler.jsonl")}
    docs=list(contexts())
    records=[]
    for doc in docs:
        n,code,seq,only=(doc[k] for k in ("package","code","units","only"))
        past=list(preceding(history,code)) if code in history and code.rpartition(".")[2].isdecimal() else []
        right=adjacent(code,later)
        for i,u in enumerate(seq):
            if (only is not None and i!=only) or (n==466 and not u["word"]):
                continue
            choice=decide(seq,i,past,right)
            records.append(dict(package=n,position=doc["positions"][i],raw=u["raw"],probe=choice,applied=False))
    require(len(docs)==503 and len(records)==len({(r["package"],r["position"]) for r in records})==6887,"İzler")
    for name,items in (("birimler.jsonl",docs),("izler.jsonl",records)):
        atomic(out/name,"".join(json.dumps(v,ensure_ascii=False)+"\n" for v in items))
    tick("Ortak kararlar kapandı. Önceki öneriler yalnız karşılaştırma için açılıyor")
