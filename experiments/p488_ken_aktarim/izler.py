"""P477 havuzundan yalnız aynı belgede bir sonraki kaydı bağla."""
import json
from .hazirla import BANK,A1,require,lines
from .dosya import atomic
from .bag import evaluate


def clean(units):
    return [{field:w[field] for field in ("raw","group","word","complete","keys")} for w in units]


def following(code,pool):
    document,dot,number=code.rpartition(".")
    if not dot or not document or not number.isdecimal():
        return []
    return pool.get(document+"."+str(int(number)+1),[])


def scan(out,lock,tick):
    require(lock["a1_contract_id"]==A1,"P21")
    records=[]
    inputs=[]
    pool={row["code"]:row["units"] for row in lines(BANK[477]/"birimler.jsonl")}
    require(len(pool)==182 and all(w["address"]==code+"/"+str(i) for code,units in pool.items()
            for i,w in enumerate(units)),"P477 bağlam adresleri")
    for n in range(466,475):
        for doc in lines(BANK[n]/"birimler.jsonl"):
            units=doc["units"]
            code=units[0]["address"].rsplit("/",1)[0]
            adjacent=following(code,pool)
            seq,later=clean(units),clean(adjacent)
            inputs.append(dict(package=n,units=units))
            for i,w in enumerate(units):
                if n==466 and not w["word"]:
                    continue
                outcome,proof=evaluate(seq,i,later)
                if proof:
                    at=units if proof["scope"]=="aynı" else adjacent
                    head=at[proof["index"]]
                    require(proof["head_keys"] and set(proof["head_keys"])<=set(head["keys"]),w["address"])
                    proof=dict(proof,head=head["address"],head_raw=head["raw"])
                records.append(dict(package=n,position=w["address"],raw=w["raw"],modes=outcome,
                                    proof=proof,applied=False))
        tick(f"P{n} dahil {len(records)} iz")
    require(len(records)==6834 and len({(r["package"],r["position"]) for r in records})==6834,"İz kapsamı")
    for f,rows in (("birimler.jsonl",inputs),("izler.jsonl",records)):
        atomic(out/f,"".join(json.dumps(v,ensure_ascii=False)+"\n" for v in rows))
