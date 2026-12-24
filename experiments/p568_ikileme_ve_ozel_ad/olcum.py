"""Kararlar kapandıktan sonra kaynakları, 27 adresi ve etiket farklarını karşılaştır."""
from collections import defaultdict
from experiments.p563_uc_sistem_dev_web.karar import dev_one,archived_web,web_one
from experiments.p563_uc_sistem_dev_web.veri import dev_reference,web_reference
from experiments.p563_uc_sistem_dev_web.olcum import measure,write_table,LEVELS
from experiments.p564_kabul_ve_ret.denetim import records
from experiments.p567_dort_grup_kabul.olcum import replay as prior_replay,counts as previous_counts
from .hazirla import ARMS,SETS,WORDS,TABLES,GROUPS,COHORT,RUN,pack,read,table,stream,require
from .izler import closed,batches,output
from .kural import PAIR,OTHER,HEAD

def replay(panel,item,pred,words,arch,actions,prior,past,last,trace):
    require(trace.keys()==last.keys(),"P567 ve P568 kapsamı")
    spans=list(pred["P185"]["spans"])
    index={}
    for j,d in trace.items():
        spans[int(j)]=output(pred,int(j),past[j],last[j],d)
        index[d["start"],d["end"]]=d
    compact=archived_web(spans) if panel=="P225" else None
    past_rows=prior_replay(panel,item,pred,words,arch,actions,prior,past,last)
    for w,(row,_,ctx) in zip(words,past_rows,strict=True):
        if panel=="DEV":
            s=dev_one(w,spans,"p568")
        else:
            s,_=web_one(w,spans,compact,"p568")
        states=row["states"]
        require(all(s[f]==states["p567"][f] for f in ("choice","chosen_ids","proposal_match")),
                row["address"]+" sabit A3")
        states["p568"]=s
        yield row,index.get((w["start"],w["end"]),{}),ctx

def record(row,d,ctx,old,case):
    a=row["address"]
    require((old["raw"],old["panel"],old["document"],old["reference"],old["p185"],old["a1"],old["context"])==
        (row["raw"],row["panel"],row["document"],row["reference"] or "",row["states"]["P185"]["choice"] or "",
         row["a1"],ctx),a+" P567")
    group=case["review_group"] if case else ""
    if case:
        require(all(case[k]==v for k,v in old.items()) and d and d["prior_reason"]==old["reason"],
                a+" P567 inceleme adresi")
        require({"kayıp":("correct","bpe"),"engel":("wrong","bpe"),"kontrol":("same","same")}[group]==
                (("same","same") if old["changed"]=="False" else (old["p566_state"],old["p567_state"])),
                a+" P567 geçişi")
    result=dict(address=a,panel=row["panel"],document=row["document"],raw=row["raw"],review_group=group,
        context=ctx,previous=old["previous"],subset=old["subset"],p185=old["p185"],a1=row["a1"],
        reference=old["reference"],expected_ids=old["expected_ids"],shadow=old["shadow"],
        shadow_hit=old["shadow_hit"],reason=d.get("reason","bölünmüş veya korumalı"),prior_reason=old["reason"],
        alt=old["alt"],alternative=old["alternative"],alt_ids=old["alt_ids"],pattern=d.get("pattern",""),
        head=d.get("head",""),head_key=d.get("head_key"),head_count=d.get("head_count"),
        head_status=d.get("head_status",""),label_note="",contrast=False)
    for k in ARMS:
        state=row["states"][k]
        for field in ("state","root","route","ids"):
            key=k+"_"+field
            val=pack(state[field]) if field=="ids" else (state[field] or "")
            if k!="p568":
                require(old[key]==val,a+" "+key)
            result[key]=val
        result[k+"_right_bpe"]=state["correct_rejected"]
    result["changed"]=any(result["p568_"+j]!=result["p567_"+j] for j in ("state","ids","root","route"))
    return result

def label_review(focus):
    # Birim düzeyindeki kök ve öbeğin işlevi ayrılabilir. Hiçbir etiket değiştirilmez.
    families=defaultdict(list)
    for r in focus:
        if r["prior_reason"] in (PAIR,OTHER,HEAD):
            require(r["pattern"] and r["reference"],"Öbek ve kaynak")
            families[r["pattern"]].append(r)
            r["label_note"]=("sözcük türü ile ikilemenin zarf görevi" if r["prior_reason"]!=HEAD
                             else "ad ile birleşik eylemin sıfat-fiili")
    details=[]
    for phrase,items in sorted(families.items()):
        refs=sorted({r["reference"] for r in items})
        for r in items:
            r["contrast"]=len(refs)>1
        details.append(dict(phrase=phrase,positions=len(items),
            sentences=len({r["address"].rsplit("/",1)[0] for r in items}),
            different=len(refs)>1,labels=refs,
            by_panel={s:sorted({r["reference"] for r in items if r["panel"]==s}) for s in SETS}))
    return details

def groups(rows):
    g={"all":rows,"focus":[r for r in rows if r["review_group"]],
       "outside":[r for r in rows if not r["review_group"]],"changed":[r for r in rows if r["changed"]],
       "protected":[r for r in rows if r["p566_state"]=="correct"],
       "current":[r for r in rows if r["p567_state"]=="correct"],
       "panel":[r for r in rows if r["subset"]],"review":[r for r in rows if r["label_note"]],
       "conflicts":[r for r in rows if r["contrast"]]}
    for col,names in (("review_group",GROUPS),("panel",SETS),("subset",("original","additional","open")),
                      ("previous",("blocked","gained","lost","added_wrong"))):
        for name in names:
            g[name]=[r for r in rows if r[col]==name]
    g["restored"]=g.pop("lost")
    for name,num in dict(all=28450,focus=27,outside=28423,protected=22021,current=22012,panel=515,
            original=484,additional=5,open=26,blocked=17,gained=46,restored=42,
            added_wrong=4,**GROUPS,**WORDS).items():
        require(len(g[name])==num,name+" kapsam")
    return g

def counts(rr,k):
    c=previous_counts(rr,k)
    c["same567"]=sum(all(r[k+"_"+f]==r["p567_"+f] for f in ("state","ids","root","route")) for r in rr)
    c["reopened"]=sum(r["p567_state"]=="bpe" and r[k+"_state"]=="wrong" for r in rr)
    return c

def evaluate(out,tag,cfg,data,tick):
    closed(out,tag)
    prior_rows={r["address"]:r for r in records(RUN/"kararlar.tsv.gz")}
    cohort={r["address"]:r for r in table(COHORT)}
    require(len(prior_rows)==28450 and len(cohort)==27,"P567 adresleri")
    before=read(RUN/"sonuclar.json")["evaluation"]["levels"]
    traces=stream(out/"izler.jsonl.gz")
    labels={}
    web={}
    rows=[]
    documents=defaultdict(list)
    for panel,item,pred,actions,prior,past,last in batches(data):
        if panel not in labels:
            tick(panel+" · kaynak ve önceki kabul kimlikleri denetleniyor")
            if panel=="DEV":
                labels[panel]=dev_reference()
            else:
                labels[panel],web=web_reference()
        sid=item["sentence"]
        line=next(traces)
        require((line["panel"],line["sentence"])==(panel,sid),"P568 iz sırası")
        for r,d,ctx in replay(panel,item,pred,labels[panel].pop(sid),web.pop(sid,None),actions,prior,past,last,line["trace"]):
            a=r["address"]
            rows.append(record(r,d,ctx,prior_rows.pop(a),cohort.pop(a,None)))
            documents[panel,r["document"]].append(r)
    require(next(traces,None) is None and not any(labels.values()) and not web and not prior_rows and not cohort,
            "Tekil kaynak ve değerlendirme kayıtları")
    levels={}
    docs=[]
    for panel,level in LEVELS:
        name=panel+"_"+level
        items=[r for (s,d),rr in documents.items() if s==panel for r in rr]
        levels[name]={}
        for arm in ARMS:
            m=measure(items,arm,level)
            m["threshold_rejected"]=None
            if arm!="p568":
                require(m==before[name][arm],name+" "+arm+" P567")
            levels[name][arm]=m
            for (s,d),rr in documents.items():
                if s==panel:
                    t=measure(rr,arm,level)
                    docs.append(dict(dataset=name,document=d,arm=arm,**{j:t[j] for j in
                               ("n","correct","wrong","unknown","bpe","split")}))
    review=label_review([r for r in rows if r["review_group"]])
    sub=groups(rows)
    totals={name:{k:counts(rr,k) for k in ARMS} for name,rr in sub.items()}
    for filename,name in TABLES.items():
        write_table(out/filename,sub[name],list(rows[0]))
    write_table(out/"karsilastirma.tsv",[dict(group=g,arm=k,**v) for g,t in totals.items() for k,v in t.items()])
    write_table(out/"belgeler.tsv",docs)
    return dict(levels=levels,counts=totals,review=review)
