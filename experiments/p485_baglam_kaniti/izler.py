"""P466–474 ham birimleriyle üç görünüm. Eski kararlar yalnız sonraki ölçümde okunur."""
import json
from .hazirla import BANK,A1,require,lines
from .dosya import atomic
from .bag import evaluate


def scan(out,lock,tick):
    require(lock["a1_contract_id"]==A1,"P21")
    records=[]
    inputs=[]
    for n in range(466,475):
        for doc in lines(BANK[n]/"birimler.jsonl"):
            seq=[{field:w[field] for field in ("raw","group","word","complete","keys")} for w in doc["units"]]
            inputs.append(dict(package=n,units=doc["units"]))
            for i,w in enumerate(doc["units"]):
                if n==466 and not w["word"]:
                    continue
                outcome=evaluate(seq,i)
                records.append(dict(package=n,position=w["address"],raw=w["raw"],modes=outcome,applied=False))
        tick(f"P{n} dahil {len(records)} iz")
    require(len(records)==6834 and len({(r["package"],r["position"]) for r in records})==6834,"İz kapsamı")
    for f,rows in (("birimler.jsonl",inputs),("izler.jsonl",records)):
        atomic(out/f,"".join(json.dumps(v,ensure_ascii=False)+"\n" for v in rows))
