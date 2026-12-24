"""403 kaybın kaynak, biçim ve bağlam denetimi. Yalnız öneriler kapandıktan sonra."""
from collections import Counter,defaultdict
from itertools import groupby
from .hazirla import PREV,RUN,LEDGER,TRAIN,require,stream,table
from .bag import identity,path
from experiments.p545_p185_kabul_denetimi.incele import write_table

CATEGORIES={"mixed":"Aynı iki sözcükte iki etiket","head_type":"Sağdaki adayın kaynak türü farklı",
            "relative":"Adı niteleme olasılığı","time":"Zaman veya koşul",
            "predicate":"Birleşik yüklem","relation":"İlişki veya ilgeç","open":"Yetersiz bağlam"}


def review_type(group,head_pos,mixed):
    if mixed:
        return "mixed"
    if group in ("time","predicate","relation"):
        return group
    if head_pos not in ("NOUN","PROPN"):
        return "head_type"
    return "relative" if group=="modifier" else "open"


def source_details(targets):
    from morphology_p21 import source_path
    # İkili karşıtlıklarını eski P547 incelemesiyle aynı yazım ve sıra tanımıyla ara.
    records={}
    contexts=defaultdict(list)
    by_sent=groupby(stream(LEDGER),key=lambda x:x["address"].rsplit("/",1)[0])
    for doc,(sid,items)in zip(stream(TRAIN),by_sent,strict=True):
        refs=list(items)
        require(sid==doc["id"] and len(refs)==len(doc["tokens"]),sid+" kaynak sayısı")
        for i,r in enumerate(refs):
            addr=r["address"]
            if addr in targets:
                tok=doc["tokens"][i]
                p=source_path(tok["gold"])
                require(p and p["key"]==r["gold_key"]==targets[addr]["first"] and
                        r["raw"]==tok["raw"]==targets[addr]["raw"] and
                        doc["document"]==r["document"]==targets[addr]["doc"],addr+" kaynak")
                records[addr]=(tok,refs[i+1]["raw"] if i+1<len(refs)else "",r["gold_key"])
            if i+1==len(refs) or r["status"] not in ("unique","multiple") or not r["gold_key"]:
                continue
            if "PART_DIK" not in r["gold_key"]:
                continue
            p=path(r["gold_key"])
            if len(p.chain)>=2 and p.chain[-2][0]=="PART_DIK" and p.tags[-1].startswith("POSS_") and p.end in ("ADJ","NOUN"):
                contexts[r["raw"],refs[i+1]["raw"]].append((addr,r["gold_key"]))
    require(records.keys()==targets.keys(),"403 kaynak adresi")
    return records,contexts


def review(out,obs,inner):
    records,contexts=source_details(obs)
    prior={w["address"]:w for w in table(RUN/"kayiplar.tsv")}
    heads={w["address"]:w for w in table(PREV/"kayip_403_inceleme.tsv")}
    require(len(obs)==403 and obs.keys()==prior.keys()==heads.keys(),"P547 kayıpları")
    results=[]
    for addr,w in sorted(obs.items()):
        src,nxt,key=records[addr]
        p=prior[addr]
        oldhead=heads[addr]
        require(key==p["reference"]==p["before"]==oldhead["previous"] and w["previous"]==p["after"] and
                w["original_ids"]==w["previous_ids"] and w["selected"] in (w["first"],w["previous"]),addr)
        peers=[(a,t)for a,t in contexts[w["raw"],nxt]if path(t).end!=path(key).end]
        tight=[a for a,t in peers if identity(t)==identity(key)]
        e=w["evidence"]
        kind=review_type(e["group"],oldhead["head_reference_pos"],bool(peers))
        overlap=inner.get(addr)
        if overlap:
            require(overlap["gold"]==key and overlap["role"]==p["role"],addr+" P543 kesişimi")
        results.append(dict(address=addr,document=p["document"],role=p["role"],raw=w["raw"],context=w["context"],
             category=kind,review=CATEGORIES[kind],source_tag=src["gold"],original_tag=src.get("original_gold"),
             quality=src.get("quality_status"),line=src.get("source_line"),reference=key,
             old_head=oldhead["head"],head_pos=oldhead["head_reference_pos"],right=nxt,
             opposite_neighbors=[a for a,t in peers],same_chain_opposites=tight,
             conflicting_pair=bool(peers),matching_chain=bool(tight),
             repeated_loss=w["selected"]!=key,signal=e["group"],why=e["why"],proposal=w["selected"],
             P543_overlap=bool(overlap),P543_A=overlap["A"] if overlap else "",
             source_changed=False))
    marked=[r for r in results if r["category"] in ("mixed","relative") or r["repeated_loss"]]
    fields=list(results[0])
    write_table(out/"kayip_403.tsv",results,fields)
    write_table(out/"etiket_inceleme.tsv",marked,fields)
    shared={r["address"]for r in results if r["conflicting_pair"]}
    history={t["address"]for t in table(PREV/"ayni_ikili.tsv") if t["loss_P547"]=="True"}
    require(shared==history,"Aynı ikilide karşıt tür kayıtları")
    return dict(n=len(results),flagged=len(marked),mixed=len(shared),
        tight=sum(v["matching_chain"]for v in results),categories=dict(Counter(v["category"] for v in results)),
        inner_overlap=sum(v["P543_overlap"] for v in results),signal=dict(Counter(v["signal"] for v in results)),
        repeat=sum(v["repeated_loss"]for v in results),unchanged=sum(not v["repeated_loss"]for v in results))
