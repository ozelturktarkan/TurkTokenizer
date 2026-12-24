"""Sözlük maddesi kanıtını P503'ün eksik fiziksel yollarından ayrı tut."""
from collections import Counter,defaultdict
import gzip
import json
from .bag import fold,parts
from .hazirla import HERE,RUN,S04,read,require

POS={"isim":"NOUN","sıfat":"ADJ","özel isim":"PROPN","zarf":"ADV","edat":"ADP",
     "ünlem":"INTJ","bağlaç":"CONJ","zamir":"PRON"}


def evidence(records):
    by=defaultdict(list)
    for source,rows in records:
        for row in rows:
            by[fold(row["query"])].append((source,row))
    return by


def assess(index,word,pos):
    key=fold(word)
    seen=index.get(key,[])
    found=[]
    for source,row in seen:
        for h in row["headwords"]:
            if fold(h["headword"])==key:
                found.append((source,h))
    types=sorted({POS[t] for _,h in found for t in h["tags"] if t in POS})
    if not seen:
        state="sorgulanmadı"
    elif not found:
        state="sonuç yok" if all(r["status"]=="NO_RESULT" for _,r in seen) else "yazım farklı"
    elif pos not in POS.values() or not types:
        state="eşleme yok"
    elif pos in types:
        state="tür destekli"
    else:
        state="tür farklı"
    return dict(state=state,types=" | ".join(types),heads=" | ".join(sorted({h["headword"] for _,h in found})),
                ids=" | ".join(sorted({str(h["id"]) for _,h in found})),
                source=" | ".join(sorted({s for s,_ in seen})),
                urls=" | ".join(sorted({row["url"] for _,row in seen})))


def inventory():
    goal=read(HERE/"hedefler.json")
    index=evidence([("S04",read(S04)["entries"]),("TDK",read(HERE/"tdk.json")["entries"])])
    by=defaultdict(list)
    others=[]
    inner={}
    hist=Counter()
    with gzip.open(RUN/"izler.jsonl.gz","rb") as stream:
        for line in stream:
            v=json.loads(line)
            address=v["address"]
            require(address not in inner,address)
            inner[address]=v["surface"]
            if v["surface"]!="new" or not v["comparable"]:
                continue
            hist["fresh"]+=1
            if v["selector"]!="absent":
                continue
            kind=v["lexicon"]
            hist[kind]+=1
            require(not v["control"] and v["status"] in ("empty","path_gap","pos_gap","root_gap")
                    and parts(v["gold_key"])[:2]==(v["root"],v["pos"]),address)
            old=parts(v["proposal_key"]) if v["proposal_key"] else None
            item=dict(address=address,document=v["document"],raw=v["raw"],root=v["root"],pos=v["pos"],
                      lexicon=kind,status=v["status"],old_root=old[0] if old else "",
                      old_pos=old[1] if old else "",target=v["gold_key"],previous=v["proposal_key"] or "")
            if kind=="typed":
                others.append(item)
            else:
                require(kind in ("missing","other_pos"),kind)
                by[(v["root"],v["pos"])].append(item)
    summary=[]
    positions=[]
    for (root,pos),batch in by.items():
        verdict=assess(index,root,pos)
        require(len({v["lexicon"] for v in batch})==1,root)
        summary.append(dict(root=root,pos=pos,lexicon=batch[0]["lexicon"],**verdict,
            count=len(batch),docs=len({v["document"] for v in batch}),forms=len({v["raw"] for v in batch}),
            example=batch[0]["raw"],address=batch[0]["address"],proper=pos=="PROPN"))
        positions.extend(dict(v,state=verdict["state"],ids=verdict["ids"]) for v in batch)
    summary.sort(key=lambda r:(r["proper"],-r["docs"],-r["count"],r["root"],r["pos"]))
    hist.update(dict(positions=len(inner),main=len(positions),pairs=len(by),roots=len({k[0] for k in by}),
                     documents=len({v["document"] for v in positions})))
    require(all(goal["expected"][k]==v for k,v in hist.items()) and len(others)==132 and len(positions)==635,
            "P503 sözlük grupları")
    return summary,positions,others,inner
