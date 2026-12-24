"""Karar sırasında yalnız ham birim ve dondurulmuş adaylar görünür."""
import json
from .hazirla import BANK,A1,require,lines,HERE,read,P416
from .dosya import atomic,save
from .bag import evaluate,paths,parse
from .ek import survey


def scan(out,lock,tick):
    require(lock["a1_contract_id"]==A1,"P21")
    records=[]
    inputs=[]
    for n in range(466,475):
        for doc in lines(BANK[n]/"birimler.jsonl"):
            units=doc["units"]
            seq=[{f:w[f] for f in ("raw","group","word","complete","keys")} for w in units]
            inputs.append(dict(package=n,units=units))
            for i,w in enumerate(units):
                if n==466 and not w["word"]:
                    continue
                decision=evaluate(seq,i)
                related=any(parse(k)[0] in {"var","yok"} for k in paths(seq[i]))
                records.append(dict(package=n,position=w["address"],raw=w["raw"],probe=decision,
                                    related=related,applied=False))
    require(len(records)==6834 and len({(r["package"],r["position"]) for r in records})==6834,"İzler")
    for f,rows in (("birimler.jsonl",inputs),("izler.jsonl",records)):
        atomic(out/f,"".join(json.dumps(v,ensure_ascii=False)+"\n" for v in rows))
    tick("6.834 iz kapandı. Ayrı TRAIN belgeleri ve aday önbelleği")
    excluded={r["position"] for label in ("yazim","aday_eksigi")
              for r in read(P416/("kontrol_"+label+".json"))["rows"]}
    require(len(excluded)==55,"Ayrı kontroller")
    save(out/"ek_train.json",survey(inputs,excluded,read(HERE/"preparation.json")["inventory"]["cache"],tick))
