"""Reproduce all 160 P180 disagreements from the frozen candidates and logits."""
from collections import Counter
import json
from math import isclose
from pathlib import Path

from a23.runtime import Tokenizer
from context_p21 import prepare_text
from experiments.p180_bulk_admission.model import BASE as PARENT, inputs, probability
from experiments.p180_bulk_admission.run import P21, records, read, save
from stable_p21 import digest

BASE = Path(__file__).resolve().parent
P180 = PARENT/"results"
NAMES = ("yüzey ve yol", "kök ve tür", "ek zinciri", "ek zinciri ve aday sayısı")


def main():
    file=P180/"P180-yanlis-kabuller.jsonl"
    if digest(file)!=read(P180/"canli-kontrol.json")["mismatch_file_sha256"]:
        raise ValueError("P180 uyuşmazlık listesi değişmiş")
    queue=[json.loads(s) for s in file.read_text(encoding="utf8").splitlines()]
    by_id={(r["id"],r["token"]):r for r in queue}
    raw={(r["id"],r["token"]):r for r in records(P21/"dev-aligned-source.jsonl.gz") if (r["id"],r["token"]) in by_id}
    old=Tokenizer()
    m=read(P180/"model.json")
    result=[]
    for i,x in enumerate(queue,1):
        r=raw[x["id"],x["token"]]
        d=r["decision"]
        plan=prepare_text(r["text"])
        u=plan.units[r["unit"]]
        words=plan.words(u)
        native=old.analyzer.candidates(x["word"])
        keys=sorted({p["key"] for p in native["paths"]})
        sc=old.scorer.score(words,u.index,keys)
        ordered=sorted(range(len(keys)),key=lambda j:(-sc.total[j],keys[j]))
        top=ordered[0]
        gold=x["reference_path"]
        if not (native["search_complete"] and keys[top]==x["selected_path"]==d["path"]["key"]
                and (gold in keys)==r["reachable"] and r["reachable"]==(x["category"]=="secim_uyusmaz")):
            raise ValueError("A1/A3 uyuşmuyor "+str(i))
        p=old.gate.decide(x["word"],d,True,r["encodable"])
        features=inputs(x["word"],d,m["tables"])
        terms=dict(zip(NAMES,[v*w for v,w in zip(features,m["weights"],strict=True)],strict=True))
        prob=probability(p["risk_score"],features,m["weights"])
        if not (isclose(prob,x["P180_score"],abs_tol=1e-10) and prob>=m["threshold"]
                and p["accepted"]==x["P21_accept"] and isclose(p["risk_score"],x["P21_score"],abs_tol=1e-10)):
            raise ValueError("A2 uyuşmuyor "+str(i))
        delta=None
        if gold in keys:
            j=keys.index(gold)
            delta=dict(rank=ordered.index(j)+1,local=sc.local[top]-sc.local[j],
                       context=sc.context[top]-sc.context[j],total=sc.total[top]-sc.total[j])
        result.append(dict(number=i,**x,reference_rank=delta,search_complete=True,
                     candidates=[dict(key=keys[j],total=sc.total[j],local=sc.local[j],context=sc.context[j]) for j in ordered],
                     a2_logit_contributions=terms,a2_threshold=m["threshold"]))
    if len(result)!=len(by_id) or len(result)!=160:raise ValueError("Eksik hedef")
    save(BASE/"puanlar-160.json",result)
    for r in result[:24]:
        v=r["reference_rank"]
        print(r["number"],r["word"],len(r["candidates"]),
              (v["rank"],round(v["local"],2),round(v["context"],2)) if v else "-",
              {k:round(t,3) for k,t in r["a2_logit_contributions"].items()})


if __name__=="__main__":main()
