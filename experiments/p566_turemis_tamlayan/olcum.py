"""Kararlar kapandıktan sonra önceki ölçümleri ve 752 eylem adını adresle eşle."""
from collections import defaultdict
from experiments.p563_uc_sistem_dev_web.karar import dev_one,archived_web,web_one
from experiments.p563_uc_sistem_dev_web.veri import dev_reference,web_reference
from experiments.p563_uc_sistem_dev_web.olcum import measure,write_table,LEVELS
from experiments.p564_kabul_ve_ret.izler import materialize
from experiments.p564_kabul_ve_ret.denetim import records
from experiments.p565_baglam_kaniti.olcum import align
from .hazirla import ARMS,SETS,WORDS,TABLES,GROUPS,COHORT,RUN,P,pack,read,table,stream,require
from .izler import closed,archived
from .kural import path

def family(key):
    tags=path(key).tags if key else ()
    if "VN_MA" not in tags:
        return ""
    tail=tags[tags.index("VN_MA")+1:]
    if tail==("POSS_3_SING","CASE_DAT"):
        return "dative"
    return "other_third" if "POSS_3_SING" in tail else "other"

def replay(panel,item,pred,words,arch,actions,prior,trace):
    base=pred["P185"]["spans"]
    require(trace.keys()==prior.keys(),"P565 ve P566 kapsamı")
    spans=list(base)
    for j,d in trace.items():
        i=int(j)
        s=base[i]
        require((d["start"],d["end"],d["before"])==(s["start"],s["end"],prior[j]["route"]),
                "P566 birim sınırı")
        if d["before"]!=d["route"]:
            require(d["before"]=="MORPH" and d["route"]==s["route"]=="BPE"
                    and d["derived"] and d["noun_count"] and not d["owner"] and not d["observed"],
                    "Kanıtsız değişim")
        spans[i]=materialize(s,[pred[k]["spans"][i] for k in ("A","B")],d["route"])
    compact=archived_web(spans) if panel=="P225" else None
    previous=align(panel,item,pred,words,arch,actions,prior)
    for w,(row,_) in zip(words,previous,strict=True):
        if panel=="DEV":
            s=dev_one(w,spans,"p566")
        else:
            s,_=web_one(w,spans,compact,"p566")
        states=row["states"]
        require(all(s[f]==states["p565"][f] for f in ("choice","chosen_ids","proposal_match")),
                row["address"]+" sabit A3")
        states["p566"]=s
        relevant=[d for d in trace.values() if d["start"]<w["end"] and d["end"]>w["start"]]
        evidence=next((d for d in relevant if d["start"]==w["start"] and d["end"]==w["end"]),None)
        if not evidence:
            evidence=next((d for d in relevant if d["before"]!=d["route"]),{})
        yield row,evidence

def record(row,d,old,case):
    a=row["address"]
    choice=row["states"]["P185"]["choice"] or ""
    require((old["raw"],old["panel"],old["document"],old["reference"],old["p185"],old["a1"])==
            (row["raw"],row["panel"],row["document"],row["reference"] or "",choice,row["a1"]),a+" P565 adresi")
    g=family(choice)
    require(g==(case["cohort"] if case else ""),a+" eylem adı grubu")
    if case:
        require(all(case[k]==old[k] for k in ("raw","panel","document","p185","reference","p565_ids",
                    "a1","p565_state","P185_state","baglam_state","previous")) and "derived" in d,a+" önceki aday")
    result=dict(address=a,panel=row["panel"],document=row["document"],raw=row["raw"],cohort=g,
        context=case["context"] if case else old["context"],previous=old["previous"],subset=old["subset"],
        p185=choice,a1=row["a1"],reference=old["reference"],expected_ids=old["expected_ids"],
        shadow=old["shadow"],shadow_hit=old["shadow_hit"],reason=d.get("reason","bölünmüş veya korumalı"),
        prior_reason=old["reason"])
    for k in ("left","left_key","derived","owner","stem","noun_count","observed"):
        result[k]=d.get(k)
    for k in ARMS:
        state=row["states"][k]
        for field in ("state","root","route","ids"):
            key=k+"_"+field
            val=pack(state[field]) if field=="ids" else (state[field] or "")
            if k!="p566":
                require(old[key]==val,a+" "+key)
            result[key]=val
        result[k+"_right_bpe"]=state["correct_rejected"]
    result["changed"]=any(result["p565_"+j]!=result["p566_"+j] for j in ("state","ids","root","route"))
    return result

def groups(rows,focus):
    result={"all":rows,"vn":[r for r in rows if r["cohort"]],
        "controls":[r for r in rows if r["cohort"] in ("other","other_third")],
        "outside":[r for r in rows if not r["cohort"]],"changed":[r for r in rows if r["changed"]],
        "protected":[r for r in rows if r["p565_state"]=="correct"],
        "panel":[r for r in rows if r["subset"]],"target":[r for r in rows if r["address"]==focus]}
    for col,names in (("cohort",GROUPS),("panel",SETS),("subset",("original","additional","open")),
                      ("previous",("blocked","gained","lost","unknown_to_bpe","added_wrong"))):
        for name in names:
            result[name]=[r for r in rows if r[col]==name]
    result["restored"]=result.pop("lost")
    for name,num in dict(all=28450,vn=752,controls=720,outside=27698,protected=22021,panel=515,
            original=484,additional=5,open=26,blocked=17,gained=46,restored=42,unknown_to_bpe=3,
            added_wrong=4,target=1,**GROUPS,**WORDS).items():
        require(len(result[name])==num,name+" kapsam")
    return result

def counts(rr,k):
    def val(r):
        return r[k+"_state"]
    def count(fn):
        return sum(1 for r in rr if fn(r))
    out={x:count(lambda r:val(r)==x) for x in ("correct","wrong","unknown","bpe","split")}
    return dict(out,n=len(rr),
        retained=count(lambda r:val(r)==r["p565_state"]=="correct" and r[k+"_ids"]==r["p565_ids"]),
        gained_kept=count(lambda r:r["previous"]=="gained" and val(r)=="correct" and r[k+"_ids"]==r["p565_ids"]),
        blocked_kept=count(lambda r:r["previous"]=="blocked" and val(r)=="bpe" and r[k+"_ids"]==r["p565_ids"]),
        fixed=count(lambda r:r["p565_state"]=="wrong" and val(r)=="bpe"),
        new_wrong=count(lambda r:r["p565_state"]!="wrong" and val(r)=="wrong"),
        lost=count(lambda r:r["p565_state"]=="correct" and val(r)!="correct"),
        same=count(lambda r:r[k+"_ids"]==r["p565_ids"] and val(r)==r["p565_state"]),
        target=count(lambda r:r["subset"] in ("original","additional")),
        proposal=count(lambda r:r["subset"] in ("original","additional") and r["shadow_hit"]=="True"),
        accepted=count(lambda r:r["subset"] in ("original","additional") and val(r)=="correct"
                       and r[k+"_ids"]==r["expected_ids"]))

def evaluate(out,tag,cfg,data,tick):
    closed(out,tag)
    prior_rows={r["address"]:r for r in records(RUN/"kararlar.tsv.gz")}
    cohort={r["address"]:r for r in table(COHORT)}
    expected=read(P/"kosu_incelemesi.json")["residual"]
    require(len(prior_rows)==28450 and len(cohort)==752 and expected["address"] in cohort,"P565 kapsamı")
    before=read(RUN/"sonuclar.json")["evaluation"]["levels"]
    traces=stream(out/"izler.jsonl.gz")
    labels={}
    web={}
    rows=[]
    documents=defaultdict(list)
    for panel,item,pred,actions,prior in archived(data):
        if panel not in labels:
            tick(panel+" · kaynak ve önceki kabul kimlikleri denetleniyor")
            if panel=="DEV":
                labels[panel]=dev_reference()
            else:
                labels[panel],web=web_reference()
        sid=item["sentence"]
        line=next(traces)
        require((line["panel"],line["sentence"])==(panel,sid),"P566 iz sırası")
        for r,d in replay(panel,item,pred,labels[panel].pop(sid),web.pop(sid,None),actions,prior,line["trace"]):
            a=r["address"]
            rows.append(record(r,d,prior_rows.pop(a),cohort.pop(a,None)))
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
            if arm!="p566":
                require(m==before[name][arm],name+" "+arm+" P565")
            levels[name][arm]=m
            for (s,d),rr in documents.items():
                if s==panel:
                    t=measure(rr,arm,level)
                    docs.append(dict(dataset=name,document=d,arm=arm,**{j:t[j] for j in
                               ("n","correct","wrong","unknown","bpe","split")}))
    sub=groups(rows,expected["address"])
    target=sub["target"][0]
    require(target["reference"]==expected["reference"] and target["p565_state"]=="wrong"
            and target["cohort"]=="dative" and target["a1"]=="absent","Hedef kimliği")
    totals={name:{k:counts(rr,k) for k in ARMS} for name,rr in sub.items()}
    for filename,name in TABLES.items():
        write_table(out/filename,sub[name],list(rows[0]))
    write_table(out/"karsilastirma.tsv",[dict(group=g,arm=k,**v) for g,t in totals.items() for k,v in t.items()])
    write_table(out/"belgeler.tsv",docs)
    return dict(levels=levels,counts=totals,target=target)
