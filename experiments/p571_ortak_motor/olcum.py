"""Yalnız kapalı canlı izleri arşiv, kaynak ve tarihsel panelle karşılaştır."""
from collections import Counter,defaultdict
from experiments.p563_uc_sistem_dev_web.hazirla import sha
from experiments.p563_uc_sistem_dev_web.tarama import joined
from experiments.p563_uc_sistem_dev_web.karar import sentence,dev_one,web_one,archived_web
from experiments.p563_uc_sistem_dev_web.veri import dev_reference,web_reference
from experiments.p563_uc_sistem_dev_web.olcum import measure,write_table,LEVELS
from experiments.p564_kabul_ve_ret.denetim import records
from .hazirla import SETS,BASE,P568,P569,TABLES,require,pack,stream,read
from .izler import closed,predictions
from .motor import fingerprint,ARMS

def snapshot(r,k):
    return tuple(r[k+"_"+x] for x in ("route","ids","state","root"))

def record(r,prior,s,stages):
    a=r["address"]
    original=r["states"]["P185"]
    require((r["panel"],r["raw"],r["document"],r["reference"] or "",r["a1"],original["choice"] or "")==
            tuple(prior[k] for k in ("panel","raw","document","reference","a1","p185")),a+" P568 adresi")
    require(snapshot(prior,"P185")==(original["route"],pack(original["ids"]),original["state"],original["root"] or ""),
            a+" P185 tabanı")
    d={k:prior[k] for k in ("address","panel","document","raw","context","reference","a1","p185","previous",
        "subset","shadow","shadow_hit","expected_ids")}
    for arm in ("P185","p568"):
        for field in ("state","root","route","ids"):
            d[arm+"_"+field]=prior[arm+"_"+field]
    d.update(p571_state=s["state"],p571_root=s["root"] or "",p571_ids=pack(s["ids"]),
             p571_choice=s["choice"] or "",p571_route=s["route"],p571_reason=s["reason"],
             stages=pack(stages["routes"]) if stages else "",reasons=pack(stages["reasons"]) if stages else "")
    d["same"]=snapshot(d,"p568")==snapshot(d,"p571") and d["p185"]==d["p571_choice"]
    d["changed_vs_p185"]=snapshot(d,"P185")!=snapshot(d,"p571")
    return d

def groups(rows):
    correct=[r for r in rows if r["p568_state"]=="correct"]
    return dict(all=rows,correct=correct,
        blocks=[r for r in rows if r["P185_state"]=="wrong" and r["p568_state"]=="bpe"],
        panel=[r for r in rows if r["subset"]],gain=[r for r in rows if r["previous"]=="gained"],
        recovery=[r for r in rows if r["previous"]=="lost"],diff=[r for r in rows if not r["same"]],
        loss=[r for r in correct if not r["same"]],delta=[r for r in rows if r["changed_vs_p185"]])

def evaluate(out,tag,cfg,data,tick):
    closed(out,tag,data)
    old={r["address"]:r for r in records(P568/"kararlar.tsv.gz")}
    archived=stream(P569/"izler.jsonl.gz")
    rows=[]
    documents=[]
    totals=defaultdict(list)
    routes=Counter()
    for panel in SETS:
        tick(panel+" · canlı kimlikler, P568 ve kaynak yolları")
        if panel=="DEV":
            refs,web=dev_reference(),{}
        else:
            refs,web=web_reference()
        original=joined(BASE,panel,data[panel])
        for (item,pred),live in zip(original,predictions(out,panel,data[panel]),strict=True):
            sid=item["sentence"]
            ref=next(archived)
            require((panel,sid)==(ref["panel"],ref["sentence"]) and live["sentence"]==sid,"P569 iz sırası")
            spans=live["spans"]
            arm_ok={k:fingerprint(pred[k]["spans"])==live["arms"][k] for k in ARMS}
            full=sha([(s["start"],s["end"],s["route"],s["ids"]) for s in spans])==ref["output_hash"]
            documents.append(dict(panel=panel,sentence=sid,same_output=full,slots=len(live["stages"]),
                                  seconds=live["seconds"],tokens=live["tokens"],**arm_ok))
            where={}
            for j,d in live["stages"].items():
                s=spans[int(j)]
                where[s["start"],s["end"]]=d
                routes[tuple(d["routes"])]+=1
            compact=archived_web(spans) if panel=="P225" else None
            words=refs.pop(sid)
            reference=sentence(panel,item,pred,words,web.pop(sid,None))
            for w,r in zip(words,reference,strict=True):
                if panel=="DEV":
                    s=dev_one(w,spans,"p571")
                else:
                    s,_=web_one(w,spans,compact,"p571")
                r["states"]["p571"]=s
                totals[panel].append(r)
                rows.append(record(r,old.pop(r["address"]),s,where.get((r["start"],r["end"]))))
        require(not refs and not web,panel+" kaynak kapsamı")
    require(not old and next(archived,None) is None and len(documents)==2497 and sum(routes.values())==28065,
            "Cümle ve konum kapsamı")
    levels={}
    before=read(P569/"sonuclar.json")["evaluation"]["levels"]
    for panel,level in LEVELS:
        key=panel+"_"+level
        levels[key]={"p568":before[key]}
        for arm in ("P185","p571"):
            m=measure(totals[panel],arm,level)
            m["threshold_rejected"]=None
            levels[key][arm]=m
    g=groups(rows)
    for f,k in TABLES.items():
        write_table(out/f,g[k],list(rows[0]))
    write_table(out/"kaynak_olcumleri.tsv",[dict(dataset=name,arm=k,**v)
                for name,arms in levels.items() for k,v in arms.items()])
    write_table(out/"cumleler.tsv",documents)
    write_table(out/"rotalar.tsv",[dict(zip(("P185","P564","P565","P566","P567","P568"),k),n=v)
                for k,v in sorted(routes.items())])
    same={k:sum(r["same"] for r in items) for k,items in g.items()}
    states={k:dict(Counter(r[k+"_state"] for r in rows)) for k in ("P185","p568","p571")}
    hist=[r for r in g["panel"] if r["shadow_hit"]=="True" and r["subset"] in ("original","additional")]
    counts=dict(sizes={k:len(v) for k,v in g.items()},same=same,states=states,
        sentences=len(documents),slots=sum(routes.values()),same_sentences=sum(x["same_output"] for x in documents),
        arms={k:sum(d[k] for d in documents) for k in ARMS},historical=sum(r["same"] for r in hist),
        panel_correct=sum(r["p571_state"]=="correct" and r["p571_ids"]==r["expected_ids"] for r in hist),
        external_bpe=sum(r["subset"]=="additional" and r["same"] and r["p571_state"]=="bpe" for r in hist),
        gains=sum(r["P185_state"]=="bpe" and r["p571_state"]=="correct" for r in rows),
        blocks=sum(r["P185_state"]=="wrong" and r["p571_state"]=="bpe" for r in rows),
        losses=sum(r["P185_state"]=="correct" and r["p571_state"]!="correct" for r in rows),
        seconds=sum(r["seconds"] for r in documents),tokens=sum(r["tokens"] for r in documents))
    exact=bool(same["all"]==28450 and counts["same_sentences"]==2497 and
               all(v==2497 for v in counts["arms"].values()) and
               all(dd["p571"]==dd["p568"] for dd in levels.values()))
    return dict(counts=counts,levels=levels,exact=exact)
