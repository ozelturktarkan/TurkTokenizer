"""Kapatılan izleri P15 TRAIN kaynak yollarıyla karşılaştır."""
from collections import Counter
import gzip
import json
from experiments.p463_yerel_bag.olcum import tsv
from .hazirla import RAW,RUN,HERE,require,read,lines
from .dosya import save
from .bag import MODES


def lower(text):
    return text.translate(str.maketrans("Iİ","ıi")).lower()


def sources(targets,excluded):
    from morphology_p21 import source_path
    blocked={s.rsplit("/",1)[0] for s in excluded}
    panel_texts=set()
    hits=[]
    n=tokens=0
    with gzip.open(RAW,"rb") as stream:
        for line in stream:
            row=json.loads(line)
            n+=1
            seq=row["tokens"]
            tokens+=len(seq)
            text=tuple(lower(w["raw"]) for w in seq)
            for i,w in enumerate(seq):
                form=text[i]
                if form not in {"vardı","varsa","varmıştı"}:
                    continue
                pos=row["id"]+"/"+str(i)
                if pos in targets:
                    panel_texts.add(text)
                hits.append((pos,row["document"],text,i,w))
    require((n,tokens,len(hits))==(27512,364498,321),"TRAIN kapsamı")
    seen=set()
    rows={}
    other=[]
    skipped=Counter()
    for pos,doc,text,i,w in hits:
        if pos not in targets:
            if pos.rsplit("/",1)[0] in blocked:
                skipped["kontrol"]+=1
                continue
            if text in panel_texts or (text,i) in seen:
                skipped["tekrar"]+=1
                continue
            seen.add((text,i))
        label=w.get("gold")
        value=source_path(label) if isinstance(label,str) else None
        src=value["key"] if value else None
        typ="tanımsız"
        if src:
            root,kind,events,end=json.loads(src)
            typ=kind if root=="var" and kind in ("ADJ","NOUN","VERB") else "diğer"
        sample=dict(position=pos,document=doc,raw=w["raw"],form=text[i],type=typ,source=src)
        if pos in targets:
            require(pos not in rows and targets[pos]["raw"]==w["raw"],pos)
            rows[pos]=sample
        else:
            other.append(sample)
    require(rows.keys()==targets.keys() and len(rows)+len(other)+sum(skipped.values())==321,"Kaynak eşlemesi")
    return rows,other,dict(skipped)


def summarize(out,checks):
    goal=read(HERE/"hedefler.json")
    targets={r["position"]:r for r in goal["targets"]}
    traces=list(lines(out/"izler.jsonl"))
    addresses={}
    for r in traces:
        first=addresses.setdefault(r["position"],r)
        require(all(first[f]==r[f] for f in ("raw","modes","proof","pair")),r["position"])
    require(len(traces)==6887 and len(addresses)==5966,"Adresler")
    src,other,skipped=sources(targets,goal["excluded"])
    rows=[]
    losses=[]
    for pos,q in targets.items():
        r=addresses[pos]
        require(r["raw"]==q["raw"] and q["paths"]==r["modes"]["base"],pos)
        scores={m:src[pos]["source"] in r["modes"][m] for m in MODES}
        row=dict(**src[pos],kind=q["kind"],origin=q["origin"],words=q["words"],proof=r["proof"],
                 modes=r["modes"],scores=scores)
        rows.append(row)
        for m in MODES[1:]:
            if scores["base"] and not scores[m]:
                losses.append(dict(position=pos,raw=q["raw"],mode=m,source=row["source"],kept=row["modes"][m]))
    main=[r for r in rows if r["kind"]=="varlık"]
    held=[r for r in rows if r["kind"]!="varlık"]
    keep=[r for r in addresses.values() if len(r["modes"]["base"])>1 and r["position"] not in targets]
    require((len(main),len(held),len(keep))==(53,7,12),"Ana ve kontrol grupları")
    require(all(not r["pair"] for r in addresses.values() if r["position"] not in targets)
            and all(r["pair"] for r in addresses.values() if r["position"] in targets
                    and targets[r["position"]]["kind"]=="varlık"),"Çift kapsamı")
    def stat(rs,m):
        return dict(n=len(rs),one=sum(len(r["modes"][m])==1 for r in rs),
                    multi=sum(len(r["modes"][m])>1 for r in rs),
                    proposed=sum(bool(r["modes"][m]) for r in rs),
                    changed=sum(r["modes"]["base"]!=r["modes"][m] for r in rs))
    def measure(rs,m):
        return dict(**stat(rs,m),source=sum(r["scores"][m] for r in rs),
                    lost=sum(r["scores"]["base"] and not r["scores"][m] for r in rs))
    totals={}
    for m in MODES:
        totals[m]=dict(addresses=stat(list(addresses.values()),m),traces=stat(traces,m),other=stat(keep,m),
                       main=measure(main,m),controls=measure(held,m),
                       past=measure([r for r in main if r["form"]=="vardı"],m),
                       cond=measure([r for r in main if r["form"]=="varsa"],m))
    def histogram(rs):
        return {f:dict(Counter(r["type"] for r in rs if r["form"]==f))
                for f in ("vardı","varsa","varmıştı")}
    prior=read(RUN/"result.json")
    tasks=[]
    for q in prior["rows"]:
        r=addresses[q["position"]]
        require(q["modes"]["verb"]==r["modes"]["base"],q["position"])
        tasks.append(dict(package=q["package"],position=q["position"],raw=q["raw"],branch=q["branch"],
                          **{m:r["modes"][m]==r["modes"]["base"] for m in MODES}))
    totals.update(verified=sum(bool(r["proof"]) for r in main),
                  equal_records=sum(bool(r["proof"] and r["proof"]["equal_records"]) for r in main),
                  source_types=histogram(main),other_types=histogram(other),other_count=len(other),excluded=skipped,
                  documents=len({r["document"] for r in main}),other_documents=len({r["document"] for r in other}),
                  both_documents=len({r["document"] for r in main}&{r["document"] for r in other}),
                  unchanged_tasks=sum(all(v[m] for m in MODES) for v in tasks))
    def write(name,items,fields):
        tsv(out/(name+".tsv"),fields,[[r[k] for k in fields] for r in items])
    fields=["position","raw","form","kind","origin","type","source","scores","modes","proof","words"]
    write("varlik",main,fields)
    write("koruma",held,fields)
    write("diger_train",other,["position","document","raw","form","type","source"])
    write("kayiplar",losses,["position","raw","mode","source","kept"])
    write("gorevler",tasks,["package","position","raw","branch",*MODES])
    write("kalan_coklu",keep,["position","raw","modes"])
    comparison=dict(totals=totals,losses=losses,other=other,applied=False)
    save(out/"karsilastirma.json",comparison)
    save(out/"kontroller.json",dict(rows=held,checks=checks,excluded=goal["excluded"],tasks=tasks,applied=False))
    return dict(phase="P495",source_run=RUN.name,totals=totals,checks=checks,rows=rows,controls=held,
        comparison=comparison,agent_draft=True,relation_gold=False,independent_evaluation=False,
        applied=False,training_applied=False,calibration_applied=False,production_changed=False,sealed_test_used=False)
