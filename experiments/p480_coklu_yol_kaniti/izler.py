"""P479 kararlarını etiketler olmadan, aynı paket ve cümle birimleriyle karşılaştır."""
import json
from hashlib import sha256
from .hazirla import RUN,BANK,A1,lines,require
from .dosya import atomic
from .bag import evaluate


def baseline():
    decisions = {v["position"]:v for v in lines(RUN/"izler.jsonl")}
    entries = {}
    for v in lines(RUN/"birimler.jsonl"):
        decision = decisions[v["position"]]
        for r in v["entries"]:
            keys = decision["common"] if r["package"] in decision["packages"] and decision["common"] else r["paths"]
            entries[r["package"],v["position"]] = (r,keys)
    require(len(entries)==6834 and len(decisions)==5913,"P479 kapsamı")
    return entries


def scan(out,lock,tick):
    require(lock["a1_contract_id"]==A1,"P21")
    entries = baseline()
    records = []
    for n in range(466,475):
        for doc in lines(BANK[n]/"birimler.jsonl"):
            seq = doc["units"]
            text = sha256(json.dumps([u["raw"] for u in seq],ensure_ascii=False).encode("utf8")).hexdigest()
            for i,u in enumerate(seq):
                k = u["address"]
                if (n,k) not in entries:
                    require(n==466 and not u["word"],k)
                    continue
                r,old = entries.pop((n,k))
                require(r["context"]==[text,i] and u["raw"]==r["raw"] and u["keys"]==r["keys"]
                        and r["complete"]==u["complete"],k)
                v = evaluate(seq,i,r["branch"],old)
                records.append(dict(v,position=k,package=n,raw=u["raw"],branch=r["branch"]))
        tick(f"P{n} dahil {len(records)} iz")
    require(not entries and len(records)==6834,"İzler")
    atomic(out/"birimler.jsonl",(RUN/"birimler.jsonl").read_bytes())
    atomic(out/"izler.jsonl","".join(json.dumps(v,ensure_ascii=False)+"\n" for v in records))
