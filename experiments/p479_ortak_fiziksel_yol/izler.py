"""Referansları açmadan dokuz paketin son kararlarını aynı metin ve adreste buluştur."""
from collections import defaultdict
from hashlib import sha256
import json

from .hazirla import A1, BANK, RUN, P416, read, lines, require
from .dosya import atomic
from .bag import combine


def final_trace(n):
    if n in (468,469):
        folder = BANK[477] if n==468 else RUN
        return (r["full"] for r in lines(folder/"izler.jsonl") if not r.get("probe"))
    if n==474:
        return (r for r in lines(BANK[n]/"izler.jsonl") if not r.get("control_473"))
    return (r for r in lines(BANK[n+1]/"izler.jsonl") if r.get("control_"+str(n)))


def records(n):
    units = {}
    for doc in lines(BANK[n]/"birimler.jsonl"):
        seq = doc["units"]
        context = sha256(json.dumps([u["raw"] for u in seq],ensure_ascii=False).encode("utf8")).hexdigest()
        for i,u in enumerate(seq):
            k = u["address"]
            require(k not in units,k)
            units[k] = (context,i,u)
    for v in final_trace(n):
        k = v["position"]
        context,i,u = units.pop(k)
        info = (v["after"] or {}) if n==466 else v
        require(not v["applied"] and u["raw"]==v.get("raw",u["raw"]) and u["keys"]==v.get("kept",u["keys"]),k)
        yield dict(package=n,position=k,raw=u["raw"],context=[context,i],complete=u["complete"],keys=u["keys"],
                   branch=info.get("branch"),paths=v["supported"],anchor=info.get("anchor"),anchors=info.get("anchors",[]))
    require(not units or (n==466 and len(units)==27 and not any(t[2]["word"] for t in units.values())),
            "Birim kapsamı")


def scan(out,lock,tick):
    require(lock["a1_contract_id"]==A1,"P21")
    excluded = {r["position"] for field in ("yazim","aday_eksigi")
                for r in read(P416/("kontrol_"+field+".json"))["rows"]}
    bank = defaultdict(list)
    for n in range(466,475):
        for row in records(n):
            require(row["position"] not in excluded,row["position"])
            bank[row["position"]].append(row)
        tick(f"P{n} dahil {len(bank)} ayrı adres")
    require(len(bank)==5913 and sum(map(len,bank.values()))==6834,"İz kapsamı")
    records_out = [dict(position=k,entries=rows) for k,rows in bank.items()]
    decisions = [combine(rows) for rows in bank.values()]
    for name,rows in (("birimler",records_out),("izler",decisions)):
        atomic(out/(name+".jsonl"),"".join(json.dumps(r,ensure_ascii=False)+"\n" for r in rows))
