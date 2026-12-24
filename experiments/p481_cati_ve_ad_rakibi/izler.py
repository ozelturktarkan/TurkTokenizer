"""P480 kararlarını etiketler olmadan, aynı paket ve cümle birimleriyle karşılaştır."""
import json
from hashlib import sha256
from .hazirla import RUN,BANK,A1,lines,require
from .dosya import atomic
from .bag import evaluate


def baseline():
    previous = {(v["package"],v["position"]):v for v in lines(RUN/"izler.jsonl")}
    entries = {}
    for v in lines(RUN/"birimler.jsonl"):
        for r in v["entries"]:
            key = r["package"],r["position"]
            prior = previous[key]
            require(prior["branch"]==r["branch"] and prior["raw"]==r["raw"],key)
            entries[key] = r,prior["full"]
    require(len(entries)==len(previous)==6834,"P480 kapsamı")
    return entries


def scan(out,lock,tick):
    require(lock["a1_contract_id"]==A1,"P21")
    entries = baseline()
    records = []
    for n in range(466,475):
        for doc in lines(BANK[n]/"birimler.jsonl"):
            seq = doc["units"]
            text = sha256(json.dumps([u["raw"] for u in seq],ensure_ascii=False).encode("utf8")).hexdigest()
            links = {}
            for j,x in enumerate(seq):
                if (n,x["address"]) in entries:
                    rec = entries[n,x["address"]][0]
                    links[j] = rec["branch"],rec["anchor"]
            for i,u in enumerate(seq):
                k = u["address"]
                if (n,k) not in entries:
                    require(n==466 and not u["word"],k)
                    continue
                r,old = entries.pop((n,k))
                require(r["context"]==[text,i] and u["raw"]==r["raw"] and u["keys"]==r["keys"]
                        and r["complete"]==u["complete"],k)
                v = evaluate(seq,i,r["branch"],old,links)
                records.append(dict(v,position=k,package=n,raw=u["raw"],branch=r["branch"]))
        tick(f"P{n} dahil {len(records)} iz")
    require(not entries and len(records)==6834,"İzler")
    atomic(out/"birimler.jsonl",(RUN/"birimler.jsonl").read_bytes())
    atomic(out/"izler.jsonl","".join(json.dumps(v,ensure_ascii=False)+"\n" for v in records))
