"""P491'de saklanan 60 cümlenin yalnız ham birim ve P21 adaylarını kullan."""
import json
from .hazirla import A1,RUN,lines,require
from .dosya import atomic
from .bag import evaluate


def scan(out,lock,tick):
    require(lock["a1_contract_id"]==A1,"P21")
    source=RUN/"birimler.jsonl"
    traces=[]
    for row in lines(source):
        seq,i=row["units"],row["index"]
        require(all(set(u)=={"group","word","complete","keys","raw"} for u in seq),"Girdi alanları")
        probe=evaluate(seq,i)
        traces.append(dict(position=row["position"],raw=seq[i]["raw"],probe=probe,applied=False))
    require(len(traces)==len({r["position"] for r in traces})==60,"60 adres")
    atomic(out/"birimler.jsonl",source.read_bytes())
    atomic(out/"izler.jsonl","".join(json.dumps(r,ensure_ascii=False)+"\n" for r in traces))
    tick("60 bağlam kapandı. P491 önerileriyle karşılaştırma")
