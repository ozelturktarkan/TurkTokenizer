"""P481 kararlarını etiketler olmadan, aynı paket ve cümle birimleriyle karşılaştır."""
import json
from hashlib import sha256
from .hazirla import HERE,RUN,BANK,A1,P416,lines,require,read
from .dosya import atomic
from .bag import evaluate,nominal_root
from .tanik import collect


def baseline():
    previous = {(v["package"],v["position"]):v for v in lines(RUN/"izler.jsonl")}
    entries = {}
    for v in lines(RUN/"birimler.jsonl"):
        for r in v["entries"]:
            key = r["package"],r["position"]
            prior = previous[key]
            require(prior["branch"]==r["branch"] and prior["raw"]==r["raw"],key)
            entries[key] = r,prior["full"],prior["review"]
    require(len(entries)==len(previous)==6834,"P481 kapsamı")
    return entries


def scan(out,lock,tick):
    require(lock["a1_contract_id"]==A1,"P21")
    entries = baseline()
    records = []
    queries = {}
    for n in range(466,475):
        for doc in lines(BANK[n]/"birimler.jsonl"):
            seq = doc["units"]
            for w in seq:
                key = n,w["address"]
                if key not in entries:
                    continue
                r,old,risk = entries[key]
                root = nominal_root(r["branch"],old)
                if root and not risk:
                    queries[key] = root,tuple(x["raw"] for x in seq)
    excluded = {r["position"] for key in ("yazim","aday_eksigi")
                for r in read(P416/("kontrol_"+key+".json"))["rows"]}
    tick("P15 ham TRAIN sözcükleri ve P424 tamlamaları · dış belge tanıkları")
    proofs = collect(queries,excluded,read(HERE/"preparation.json")["inventory"]["cache"],tick)
    for n in range(466,475):
        for doc in lines(BANK[n]/"birimler.jsonl"):
            seq = doc["units"]
            text = sha256(json.dumps([u["raw"] for u in seq],ensure_ascii=False).encode("utf8")).hexdigest()
            for i,u in enumerate(seq):
                k = u["address"]
                if (n,k) not in entries:
                    require(n==466 and not u["word"],k)
                    continue
                r,old,risk = entries.pop((n,k))
                require(r["context"]==[text,i] and u["raw"]==r["raw"] and u["keys"]==r["keys"]
                        and r["complete"]==u["complete"],k)
                v = evaluate(seq,i,r["branch"],old,proofs.get((n,k),{}),risk)
                records.append(dict(v,position=k,package=n,raw=u["raw"],branch=r["branch"]))
        tick(f"P{n} dahil {len(records)} iz")
    require(not entries and len(records)==6834,"İzler")
    atomic(out/"birimler.jsonl",(RUN/"birimler.jsonl").read_bytes())
    atomic(out/"izler.jsonl","".join(json.dumps(v,ensure_ascii=False)+"\n" for v in records))
