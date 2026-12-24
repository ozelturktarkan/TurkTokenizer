"""İzler kapandıktan sonra dört kaynak grubunu ve gerçek kabulleri ölç."""
from collections import defaultdict
from experiments.p563_uc_sistem_dev_web.karar import dev_one,archived_web,web_one
from experiments.p563_uc_sistem_dev_web.veri import dev_reference,web_reference
from experiments.p563_uc_sistem_dev_web.olcum import measure,write_table,LEVELS
from experiments.p564_kabul_ve_ret.denetim import records
from experiments.p566_turemis_tamlayan.olcum import replay as prior_replay
from .hazirla import ARMS,SETS,WORDS,TABLES,GROUPS,COHORT,RUN,pack,read,table,stream,require
from .izler import closed,batches,previous
from .kural import contrast,path

def replay(panel,item,pred,words,arch,actions,prior,past,trace):
    require(trace.keys()==past.keys(),"P566 ve P567 kapsamı")
    spans=list(pred["P185"]["spans"])
    index={}
    for j,d in trace.items():
        i=int(j)
        s=previous(pred,i,past[j])
        require((s["start"],s["end"],s["route"],s["chosen"])==
            (d["start"],d["end"],d["before"],d["chosen"]),"P566 kararı ve P567 izi")
        require(not d["alt"] or (d["alt"] in s["keys"] and d["alt"]!=s["chosen"]),"Yabancı alternatif")
        if d["veto"]:
            require(s["route"]=="MORPH" and d["route"]=="BPE" and d["fallback"] and
                    (not d["alt"] or d["alt_ids"]),"Geçersiz BPE dönüşü")
            s=dict(s,route="BPE",ids=d["fallback"],reason="P567_BPE")
        else:
            require(s["route"]==d["route"] and not d["fallback"],"İzinsiz yol değişimi")
        spans[i]=s
        index[s["start"],s["end"]]=d
    compact=archived_web(spans) if panel=="P225" else None
    past_rows=prior_replay(panel,item,pred,words,arch,actions,prior,past)
    for w,(row,_) in zip(words,past_rows,strict=True):
        if panel=="DEV":
            s=dev_one(w,spans,"p567")
        else:
            s,_=web_one(w,spans,compact,"p567")
        states=row["states"]
        require(all(s[f]==states["p566"][f] for f in ("choice","chosen_ids","proposal_match")),
                row["address"]+" sabit A3")
        states["p567"]=s
        lo,hi=w["start"],w["end"]
        d=index.get((lo,hi),{})
        ctx=item["text"][max(0,lo-48):lo]+"["+row["raw"]+"]"+item["text"][hi:hi+48]
        yield row,d,ctx

def alternative(row,d):
    if not d.get("alt"):
        return "none"
    if not d["alt_ids"]:
        return "unverified"
    if not row["known"]:
        return "unknown"
    if d["alt"]!=row["reference"]:
        return "wrong"
    if row["full_ids"] is not None and row["full_ids"]!=d["alt_ids"]:
        return "ids_mismatch"
    return "match"

def record(row,d,ctx,old,case):
    a=row["address"]
    choice=row["states"]["P185"]["choice"] or ""
    require((old["raw"],old["panel"],old["document"],old["reference"],old["p185"],old["a1"])==
            (row["raw"],row["panel"],row["document"],row["reference"] or "",choice,row["a1"]),a+" P566")
    require((case is not None)==(old["p566_state"]=="wrong"),a+" P566 yanlış kabul")
    group=""
    if case:
        group="aday eksik" if row["a1"]=="absent" else contrast(path(choice),path(row["reference"]))
        require(row["a1"] in ("absent","present") and d.get("before")=="MORPH" and group==case["group"]
            and all(case[k]==old[k] for k in ("raw","panel","document","p185","reference","p566_ids",
            "a1","subset")),a+" grup")
    result=dict(address=a,panel=row["panel"],document=row["document"],raw=row["raw"],group=group,
        context=ctx,previous=old["previous"],subset=old["subset"],p185=choice,a1=row["a1"],
        reference=old["reference"],expected_ids=old["expected_ids"],shadow=old["shadow"],
        shadow_hit=old["shadow_hit"],reason=d.get("reason","bölünmüş veya korumalı"),
        prior_reason=old["reason"],candidates=d.get("candidates"),alt=d.get("alt"),
        alt_ids=pack(d.get("alt_ids",[])),difference=d.get("difference",""),alternative=alternative(row,d),
        particle=bool(choice and path(choice).pos=="PART" and path(choice).tags==("COP_PRESENT","AGR_3_SING")))
    require(result["alternative"]!="match" or row["a1"]=="present",a+" aday desteği")
    for k in ARMS:
        state=row["states"][k]
        for field in ("state","root","route","ids"):
            key=k+"_"+field
            val=pack(state[field]) if field=="ids" else (state[field] or "")
            if k!="p567":
                require(old[key]==val,a+" "+key)
            result[key]=val
        result[k+"_right_bpe"]=state["correct_rejected"]
    result["changed"]=any(result["p566_"+j]!=result["p567_"+j] for j in ("state","ids","root","route"))
    return result

def groups(rows):
    g={"all":rows,"focus":[r for r in rows if r["group"]],
       "outside":[r for r in rows if not r["group"]],"changed":[r for r in rows if r["changed"]],
       "protected":[r for r in rows if r["p566_state"]=="correct"],
       "panel":[r for r in rows if r["subset"]],"alternatives":[r for r in rows if r["alt"]],
       "losses":[r for r in rows if r["p566_state"]=="correct" and r["changed"]],
       "particle":[r for r in rows if r["particle"]]}
    g["reachable"]=[r for r in g["focus"] if r["a1"]=="present"]
    for col,names in (("group",GROUPS),("panel",SETS),("subset",("original","additional","open")),
                      ("previous",("blocked","gained","lost","added_wrong"))):
        for name in names:
            g[name]=[r for r in rows if r[col]==name]
    g["restored"]=g.pop("lost")
    for name,num in dict(all=28450,focus=398,reachable=299,outside=28052,protected=22021,panel=515,
            original=484,additional=5,open=26,blocked=17,gained=46,restored=42,
            added_wrong=4,**GROUPS,**WORDS).items():
        require(len(g[name])==num,name+" kapsam")
    return g

def probes(rr):
    values={x:sum(r["alternative"]==x for r in rr)
            for x in ("none","match","wrong","ids_mismatch","unknown","unverified")}
    return dict(values,offered=len(rr)-values["none"],risk=sum(r["p566_state"]=="correct"
                and r["alternative"] in ("wrong","ids_mismatch") for r in rr),
                both=sum(r["alternative"]=="match" and r["changed"] for r in rr))

def counts(rr,k):
    def val(r):
        return r[k+"_state"]
    def count(fn):
        return sum(1 for r in rr if fn(r))
    out={x:count(lambda r:val(r)==x) for x in ("correct","wrong","unknown","bpe","split")}
    return dict(out,n=len(rr),
        retained=count(lambda r:val(r)==r["p566_state"]=="correct" and r[k+"_ids"]==r["p566_ids"]),
        gained_kept=count(lambda r:r["previous"]=="gained" and val(r)=="correct" and r[k+"_ids"]==r["p566_ids"]),
        blocked_kept=count(lambda r:r["previous"]=="blocked" and val(r)=="bpe" and r[k+"_ids"]==r["p566_ids"]),
        fixed=count(lambda r:r["p566_state"]=="wrong" and val(r)=="bpe"),
        new_wrong=count(lambda r:r["p566_state"]!="wrong" and val(r)=="wrong"),
        lost=count(lambda r:r["p566_state"]=="correct" and val(r)!="correct"),
        same=count(lambda r:r[k+"_ids"]==r["p566_ids"] and val(r)==r["p566_state"]),
        target=count(lambda r:r["subset"] in ("original","additional")),
        proposal=count(lambda r:r["subset"] in ("original","additional") and r["shadow_hit"]=="True"),
        accepted=count(lambda r:r["subset"] in ("original","additional") and val(r)=="correct"
                       and r[k+"_ids"]==r["expected_ids"]))

def evaluate(out,tag,cfg,data,tick):
    closed(out,tag)
    prior_rows={r["address"]:r for r in records(RUN/"kararlar.tsv.gz")}
    cohort={r["address"]:r for r in table(COHORT)}
    require(len(prior_rows)==28450 and len(cohort)==398,"P566 adresleri")
    before=read(RUN/"sonuclar.json")["evaluation"]["levels"]
    traces=stream(out/"izler.jsonl.gz")
    labels={}
    web={}
    rows=[]
    documents=defaultdict(list)
    for panel,item,pred,actions,prior,past in batches(data):
        if panel not in labels:
            tick(panel+" · kaynak ve önceki kabul kimlikleri denetleniyor")
            if panel=="DEV":
                labels[panel]=dev_reference()
            else:
                labels[panel],web=web_reference()
        sid=item["sentence"]
        line=next(traces)
        require((line["panel"],line["sentence"])==(panel,sid),"P567 iz sırası")
        for r,d,ctx in replay(panel,item,pred,labels[panel].pop(sid),web.pop(sid,None),actions,prior,past,line["trace"]):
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
            if arm!="p567":
                require(m==before[name][arm],name+" "+arm+" P566")
            levels[name][arm]=m
            for (s,d),rr in documents.items():
                if s==panel:
                    t=measure(rr,arm,level)
                    docs.append(dict(dataset=name,document=d,arm=arm,**{j:t[j] for j in
                               ("n","correct","wrong","unknown","bpe","split")}))
    sub=groups(rows)
    alternatives={name:probes(rr) for name,rr in sub.items()}
    totals={name:{k:counts(rr,k) for k in ARMS} for name,rr in sub.items()}
    for filename,name in TABLES.items():
        write_table(out/filename,sub[name],list(rows[0]))
    write_table(out/"karsilastirma.tsv",[dict(group=g,arm=k,**v) for g,t in totals.items() for k,v in t.items()])
    write_table(out/"belgeler.tsv",docs)
    return dict(levels=levels,counts=totals,probes=alternatives)
