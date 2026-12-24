"""Önce salt P451 bağlantıları ve P21 yolları. Kaynak tercihleri ölçümde eklenir."""
from collections import defaultdict
import json
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from .hazirla import HERE,CACHE,DELTA,LEDGER,A1,lines,read,require
from .bag import (lower,project,roots_for,split_path,pairable,classify,decide,
                  allowed,independent)


def bank_for(words,roots,sizes,tick):
    bank={}
    parent=set()
    for origin,file in (("parent",CACHE),("delta",DELTA)):
        count=0
        for row in lines(file):
            count+=1
            word=row["raw"]
            if origin=="parent":
                parent.add(word)
            elif word not in parent:
                continue
            if word in words or any(p["root"] in roots for p in row["paths"]):
                bank[word]=dict(origin=origin,complete=row["search_complete"],paths=row["paths"],
                                keys=sorted({p["key"] for p in row["paths"]}))
            else:
                bank.pop(word,None)
        require(count==sizes[origin],origin)
        tick(f"{origin} · {count} kayıt")
    return bank


def attest(bank,targets,rules,sizes,tick):
    excluded=set(targets)|set(rules.controls)
    spellings={lower(u["raw"]) for u in targets.values()}
    contexts=defaultdict(list)
    signatures={}
    n=0
    for row in lines(LEDGER):
        n+=1
        pos,raw=row["address"],row["raw"]
        if pos in targets:
            require(row["document"]==targets[pos]["doc"] and raw==targets[pos]["raw"] and
                    row["signature"] and pos not in signatures,pos)
            signatures[pos]=row["signature"]
        if raw in bank and bank[raw]["complete"] and allowed(row,excluded,spellings):
            contexts[raw].append({k:row[k] for k in ("address","document","signature")})
    require(n==sizes["tokens"] and signatures.keys()==targets.keys(),"TRAIN konumları")
    tick(f"TRAIN · {n} konumdan {len(contexts)} farklı akraba yazım adayı")
    return signatures,contexts


def family(bank,contexts,u,signature,branches):
    roots=roots_for(branches)
    evidence={}
    votes=[]
    for raw,records in sorted(contexts.items()):
        hits=[r for r in records if independent(r,u["doc"],signature)]
        if not hits:
            continue
        info=classify(bank[raw]["keys"],roots)
        if not info["matches"]:
            continue
        evidence[raw]=dict(**info,records=hits)
        if info["exclusive"]:
            votes.extend(dict(raw=raw,doc=r["document"],signature=r["signature"],**info["exclusive"])
                         for r in hits)
    return evidence,votes


def scan(out,lock,tick):
    require(lock["a1_contract_id"]==A1,"P21")
    inputs=read(HERE/"girdiler.json")
    sizes=read(HERE/"preparation.json")["inventory"]["cache"]
    rules=Rules()
    require(len(rules.controls)==sum(sizes["controls"].values()),"Ayrı kontroller")
    traces={pos:project(rules,pos,u) for pos,u in inputs.items()}
    targets={p:inputs[p] for p,t in traces.items() if t["active"]}
    roots={r for t in traces.values() for group in roots_for(t["branches"]).values() for r in group}
    words={u["raw"] for u in targets.values()}
    bank=bank_for(words,roots,sizes,tick)
    signatures,contexts=attest(bank,targets,rules,sizes,tick)
    with (out/"izler.jsonl").open("w",encoding="utf8",newline="\n") as f:
        for pos,t in traces.items():
            u=inputs[pos]
            raw=u["raw"]
            if t["active"]:
                hit=bank[raw]
                require(hit["complete"] and hit["keys"]==sorted(u["keys"]) and hit["origin"]==u["origin"],pos)
                parts=[split_path(p,raw) for p in hit["paths"] if p["key"] in u["supported"]]
                require({p["key"] for p in parts}==set(u["supported"]),pos)
                paired=pairable(t["branches"],parts)
                evidence,votes=family(bank,contexts,u,signatures[pos],t["branches"])
                t.update(parts=parts,paired=paired,evidence=evidence,signature=signatures[pos],
                         blind=decide(t["branches"],paired,votes),
                         shared=sum(bool(v["shared"]) for v in evidence.values()))
            f.write(json.dumps(dict(position=pos,raw=raw,**t),ensure_ascii=False)+"\n")
    tick(f"{len(traces)} P451 izi · {len(targets)} işlem adı bağlantısı")
