"""Okuma aşamasında yalnız kayıtlı ham metin ve P453'ün etiketsiz izleri kullanılır."""
import json
from .hazirla import HERE,RUN,A1,read,lines,require
from .bag import anchors,evaluate


def scan(out,lock,tick):
    require(lock["a1_contract_id"]==A1,"P21")
    texts=read(HERE/"girdiler.json")
    records=list(lines(RUN/"izler.jsonl"))
    bank=[]
    for rec in records:
        units=rec["units"]
        text=texts[rec["sid"]]
        require(" ".join(u["raw"] for u in units)==text,rec["sid"])
        old={t["position"]:t for t in rec["traces"]}
        bank.extend(anchors(units,old,text))
    # Yeni öneriler bu sabit kümeye geri beslenmez.
    tick(f"P453 · {len(bank)} bağlam dayanağı, {len(records)} cümle kaydı")
    with (out/"izler.jsonl").open("w",encoding="utf8",newline="\n") as f:
        for n,rec in enumerate(records,1):
            sid=rec["sid"]
            units=rec["units"]
            old={t["position"]:t for t in rec["traces"]}
            for i,u in enumerate(units):
                if not u["word"]:
                    continue
                prev=old[u["address"]]
                require(prev["kept"]==u["keys"] and not prev["applied"],u["address"])
                result=evaluate(texts[sid],units,i,prev,bank)
                f.write(json.dumps(result,ensure_ascii=False)+"\n")
            if n%20==0 or n==len(records):
                tick(f"Ad sınırı ve bağlam · {n}/{len(records)} kayıt")
