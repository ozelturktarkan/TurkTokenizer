"""Aynı adres, aynı belge ve aynı düzeyde karşılaştırmalar."""
import csv
import gzip
import io
from collections import Counter,defaultdict
import numpy as np
from experiments.p543_kontrollu_a3.dosya import atomic,read,require
from .hazirla import ARMS,SETS,PAIRS,WORDS,D250,W225,pack
from .karar import sentence,panel_case
from .tarama import joined
from .veri import control,dev_reference,web_reference

NAMES=("correct","wrong","unknown","bpe","split")
CHANGES=("correct","wrong","unknown","bpe","correct_rejected")
PANEL_GROUPS=("original","additional","open")
PANEL_COUNTS=("retained","lost_bpe","lost_wrong","recovered","open_bpe","open_wrong")
LEVELS=(("DEV","full"),("P225","full"),("P225","root"))

def write_table(f,records,fields=None):
    buf=io.StringIO()
    if fields is None:
        fields=list(records[0])
    w=csv.DictWriter(buf,fieldnames=fields,delimiter="\t",lineterminator="\n")
    w.writeheader()
    for r in records:
        w.writerow({k:pack(x) if isinstance(x,(tuple,list,dict)) else x for k,x in r.items()})
    data=buf.getvalue().encode("utf-8-sig")
    atomic(f,gzip.compress(data,compresslevel=3,mtime=0) if f.suffix==".gz" else data)

def state(row,a,level):
    return row["states"][a]["state" if level=="full" else "root"]

def measure(rows,a,level):
    full=level=="full"
    c=Counter()
    for r in rows:
        v=r["states"][a]
        s=state(r,a,level)
        judged=r["known" if full else "root_known"]
        require(s in NAMES and (s not in ("correct","wrong") or judged)
                and (s!="unknown" or not judged),r["address"]+" puan")
        c["n"]+=1
        c[s]+=1
        c["judged"]+=int(judged)
        c["unmapped_bpe"]+=int(s=="bpe" and not judged)
        c["partial_morph"]+=int(v["part_morph"])
        if full:
            c["absent"]+=int(r["a1"]=="absent")
            c["absent_wrong"]+=int(r["a1"]=="absent" and s=="wrong")
            c["correct_rejected"]+=int(v["correct_rejected"])
            c["threshold_rejected"]+=int(v["threshold_rejected"])
            c["proposal_match"]+=int(v["proposal_match"])
    require(c["n"]==sum(c[k] for k in NAMES),a+" payda")
    if full:
        require(c["proposal_match"]==c["correct"]+c["correct_rejected"],a+" öneri")
    n=c["correct"]+c["wrong"]
    base={k:c[k] for k in ("n","judged",*NAMES,"unmapped_bpe","partial_morph")}
    for k in ("absent","absent_wrong","correct_rejected","threshold_rejected","proposal_match"):
        base[k]=c[k] if full and (k!="threshold_rejected" or a!="P185") else None
    return dict(base,agreement=c["correct"]/n if n else None,correct_share=c["correct"]/c["judged"] if c["judged"] else None)

def changed(row):
    decisions=row["states"].values()
    return len({(v["route"],v["choice"],tuple(v["ids"])) for v in decisions})>1

def flat(r):
    result={k:v for k,v in r.items() if k!="states"}
    for arm,v in r["states"].items():
        for field,value in v.items():
            result[arm+"_"+field]=value
    result["changed"]=changed(r)
    return result

def compare(rows,per_doc,level,spec):
    docs=sorted(per_doc)
    draws=np.random.default_rng(spec["seed"]).integers(0,len(docs),size=(spec["replicates"],len(docs)))
    results={}
    for a,b in PAIRS:
        c=Counter((state(r,a,level),state(r,b,level)) for r in rows)
        diffs={}
        for k in CHANGES:
            if level=="root" and k=="correct_rejected":
                continue
            values=np.array([per_doc[d][b][k]-per_doc[d][a][k] for d in docs])
            limits=np.percentile(values[draws].sum(axis=1),[2.5,97.5]).tolist()
            if k=="correct_rejected":
                first=[r["states"][a]["correct_rejected"] for r in rows]
                second=[r["states"][b]["correct_rejected"] for r in rows]
                gain=sum(y and not x for x,y in zip(first,second,strict=True))
                lost=sum(x and not y for x,y in zip(first,second,strict=True))
            else:
                gain=sum(n for (x,y),n in c.items() if y==k and x!=k)
                lost=sum(n for (x,y),n in c.items() if x==k and y!=k)
            require(gain-lost==int(values.sum()),k+" belge farkı")
            diffs[k]=dict(added=gain,removed=lost,net=gain-lost,ci=limits,
                          up=int((values>0).sum()),down=int((values<0).sum()),equal=int((values==0).sum()))
        results[b+"-"+a]=dict(delta=diffs,transitions=[dict(old=x,new=y,n=n) for (x,y),n in sorted(c.items())])
    return results

def summary(panel,level,rows,spec):
    grouped=defaultdict(list)
    for w in rows:
        grouped[w["document"]].append(w)
    docs={d:{a:measure(values,a,level) for a in ARMS} for d,values in grouped.items()}
    require(len(grouped)==spec["documents"][panel] and len(rows)==WORDS[panel],panel+" toplam")
    totals={a:measure(rows,a,level) for a in ARMS}
    if panel=="DEV":
        for k,value in read(D250/"result.json")["counts"]["P185"].items():
            require(totals["P185"]["n" if k=="words" else k]==value,"P185 DEV "+k)
    else:
        original=read(W225/"result.json")["metrics"][level]
        require(all(v["judged"]==original["judged"]==spec["web_judged"][level] for v in totals.values()),
                "P225 değerlendirilebilir")
        for k in ("correct","wrong","bpe","unknown","unmapped_bpe"):
            require(totals["P185"][k]==original["P185_"+("unresolved" if k=="unknown" else k)],"P185 web "+k)
    return dict(totals=totals,documents=docs,paired=compare(rows,docs,level,spec["bootstrap"]))

def panel_counts(rows,a):
    c=Counter(r[a+"_result"] for r in rows)
    for key in PANEL_COUNTS:
        c[key]+=0
    n=sum(r["historical_hit"] for r in rows)
    require(n==c["retained"]+c["lost_bpe"]+c["lost_wrong"] and
            len(rows)-n==c["recovered"]+c["open_bpe"]+c["open_wrong"],"489 kapsamı")
    return dict(c,n=len(rows),target=n,correct=c["retained"]+c["recovered"],
                same_ids=sum(r[a+"_same_ids"] for r in rows),
                proposal=sum(r[a+"_proposal_match"] for r in rows),
                rejected=sum(r[a+"_right_bpe"] for r in rows),
                target_proposal=sum(r["historical_hit"] and r[a+"_proposal_match"] for r in rows))

def panel_stats(panel):
    require(len(panel)==len({w["address"] for w in panel})==515,"Panel kapsamı")
    groups={"all":panel}
    for k in (*SETS,*PANEL_GROUPS):
        groups[k]=[r for r in panel if k in (r["panel"],r["subset"])]
    result={g:{a:panel_counts(values,a) for a in ARMS} for g,values in groups.items()}
    base=result["all"]["P185"]
    require(base["target"]==489 and base["retained"]==base["correct"]==484 and base["lost_wrong"]==5,
            "P185 ve eski bağlam önerileri")
    return result

def evaluate(out,raw,cfg,tick):
    require((out/"tarama_makbuzu.json").exists(),"Önce üç çıktı")
    refs=control()
    all_rows=[]
    focus=[]
    reports={}
    sizes={}
    for panel in SETS:
        tick(panel+" · arşiv karşılaştırması ve belge sayımları")
        if panel=="DEV":
            labels=dev_reference()
            archive={}
        else:
            labels,archive=web_reference()
        stats={a:Counter() for a in ARMS}
        records=[]
        for item,pred in joined(out,panel,raw[panel]):
            sid=item["sentence"]
            for a,p in pred.items():
                stats[a].update(sentences=1,tokens=p["tokens"],seconds=p["seconds"],
                                bytes=len(item["text"].encode("utf8")))
            for r in sentence(panel,item,pred,labels.pop(sid),archive.pop(sid,None)):
                ref=refs.pop(r["address"],None)
                if ref:
                    focus.append(panel_case(r,ref))
                records.append(r)
        require(not labels and not archive and len({r["address"] for r in records})==len(records),
                panel+" tekil adres")
        sizes[panel]={a:dict(t) for a,t in stats.items()}
        for name,level in LEVELS:
            if name==panel:
                reports[panel+"_"+level]=summary(panel,level,records,cfg)
        all_rows.extend(records)
    require(not refs,"Eksik kontrol adresi")
    focus.sort(key=lambda r:r["address"])
    controls=panel_stats(focus)
    write_table(out/"panel_515.tsv",focus)
    write_table(out/"bes_kazanim.tsv",[r for r in focus if r["subset"]=="additional"])
    write_table(out/"panel_degisimi.tsv",[r for r in focus if any(r[a+"_result"] in
                ("lost_wrong","lost_bpe","recovered") for a in ARMS)],list(focus[0]))
    fields=list(flat(all_rows[0]))
    write_table(out/"kararlar.tsv.gz",(flat(r) for r in all_rows),fields)
    write_table(out/"degisimler.tsv.gz",(flat(r) for r in all_rows if changed(r)),fields)
    write_table(out/"yanlis_kabuller.tsv",(flat(r) for r in all_rows if any(
                v["state"]=="wrong" for v in r["states"].values())),fields)
    write_table(out/"karsilastirma.tsv",[dict(dataset=k,arm=a,**t) for k,q in reports.items()
                                         for a,t in q["totals"].items()])
    write_table(out/"belgeler.tsv",[dict(dataset=k,document=d,arm=a,**t) for k,q in reports.items()
                                   for d,doc in q["documents"].items() for a,t in doc.items()])
    write_table(out/"gecisler.tsv",[dict(dataset=k,comparison=b,**t) for k,q in reports.items()
                                   for b,comp in q["paired"].items() for t in comp["transitions"]])
    return dict(reports=reports,performance=sizes,control=controls,
                changed=sum(changed(r) for r in all_rows),positions=len(all_rows))
