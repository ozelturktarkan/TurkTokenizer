"""Kapatılan kararları sözcük sınırlarında puanla. Eski adresler ancak burada açılır."""
from collections import Counter,defaultdict
from experiments.p563_uc_sistem_dev_web.karar import dev_one,archived_web,web_one
from experiments.p563_uc_sistem_dev_web.veri import dev_reference,web_reference
from experiments.p563_uc_sistem_dev_web.olcum import measure,write_table,LEVELS
from experiments.p564_kabul_ve_ret.olcum import assess
from experiments.p564_kabul_ve_ret.izler import materialize
from experiments.p564_kabul_ve_ret.denetim import records
from .hazirla import ARMS,FAMILIES,SETS,WORDS,DIFF,RUN,pack,read,table,stream,require
from .izler import closed,paired

def align(panel,item,pred,words,arch,actions,trace):
    base=pred["P185"]["spans"]
    require(trace.keys()==actions.keys(),"Kayıtlı birim sayısı")
    final=list(base)
    for j,d in actions.items():
        i=int(j)
        target=trace[j]["route"]
        require(target in (d["base"],d["baglam"]),"Yabancı karar")
        final[i]=materialize(base[i],[pred[k]["spans"][i] for k in ("A","B")],target)
    compact=archived_web(final) if panel=="P225" else None
    previous=assess(panel,item,pred,words,arch,actions)
    for w,(row,_) in zip(words,previous,strict=True):
        if panel=="DEV":
            current=dev_one(w,final,"p565")
        else:
            current,_=web_one(w,final,compact,"p565")
        states=row["states"]
        require(all(current[k]==states["P185"][k] for k in ("choice","chosen_ids","proposal_match")),
                row["address"]+" seçilen yol değişti")
        states["p565"]=current
        notes=[t["reason"] for j,t in trace.items() if base[int(j)]["start"]<w["end"]
               and base[int(j)]["end"]>w["start"] and t["reason"]!="sabit"]
        yield row," | ".join(notes) or "sabit"

def role(x,b):
    return {("bpe","correct"):"gained",("wrong","bpe"):"blocked",("correct","bpe"):"lost",
            ("bpe","wrong"):"added_wrong",("unknown","bpe"):"unknown_to_bpe"}.get((x,b),"stable")

def record(row,why,old,case):
    a=row["address"]
    require(row["raw"]==old["raw"] and row["panel"]==old["panel"] and row["a1"]==old["a1"]
            and (row["reference"] or "")==old["reference"],a+" kaynak")
    result=dict(address=a,panel=row["panel"],document=row["document"],raw=row["raw"],
        family=case["family"] if case else "",context=case["context"] if case else old["context"],
        reason=why,prior_reason=old["reason"],prior_group=old["group"],subset=old["subset"],
        shared=old["shared"],a1=old["a1"],reference=old["reference"],p185=old["p185"],
        expected_ids=old["expected_ids"],shadow=old["shadow"],shadow_hit=old["shadow_hit"])
    for arm in ARMS:
        state=row["states"][arm]
        for field in ("state","root","route","ids"):
            key=arm+"_"+field
            v=state[field]
            v=pack(v) if field=="ids" else (v or "")
            if arm!="p565":
                require(old[key]==v,a+" "+key)
            result[key]=v
        result[arm+"_right_bpe"]=state["correct_rejected"]
    previous=role(old["P185_state"],old["baglam_state"])
    require(bool(case)==(old["changed"]=="True")== (previous!="stable"),a+" değişim")
    if case:
        require(case["baglam"]==old["P185_state"]+"-"+old["baglam_state"] and case["raw"]==row["raw"]
                and case["reason"]==old["reason"] and case["panel_subset"]==old["subset"],a+" 112 eşlemesi")
    result["previous"]=previous
    result["changed"]=any(result["p565_"+k]!=old["baglam_"+k] for k in ("route","ids","state","root"))
    return result

def counts(rr,k):
    c=Counter()
    for r in rr:
        v=r[k+"_state"]
        x=r["P185_state"]
        ids=r[k+"_ids"]
        prev=r["previous"]
        c["n"]+=1
        c[v]+=1
        c["new_correct"]+=int(x!="correct" and v=="correct")
        c["new_wrong"]+=int(x!="wrong" and v=="wrong")
        c["new_unknown"]+=int(x!="unknown" and v=="unknown")
        c["stopped"]+=int(x=="wrong" and v=="bpe")
        c["retained"]+=int(x==v=="correct" and r["P185_ids"]==ids)
        c["kept_gain"]+=int(prev=="gained" and v=="correct" and ids==r["baglam_ids"])
        c["kept_block"]+=int(prev=="blocked" and v=="bpe" and ids==r["baglam_ids"])
        c["recovered"]+=int(prev=="lost" and v=="correct" and ids==r["P185_ids"])
        c["removed_wrong"]+=int(prev=="added_wrong" and v=="bpe" and ids==r["P185_ids"])
        c["unchanged"]+=int(ids==r["baglam_ids"] and v==r["baglam_state"])
        if r["subset"] in ("original","additional"):
            c["target"]+=1
            c["same"]+=int(v=="correct" and ids==r["expected_ids"])
            c["proposal"]+=int(r["shadow_hit"]=="True")
    return {j:c[j] for j in ("n","correct","wrong","unknown","bpe","split","new_correct","new_wrong",
           "new_unknown","stopped","retained","kept_gain","kept_block","recovered","removed_wrong",
           "unchanged","target","same","proposal")}

def sections(rows,cfg):
    sub={"all":rows,"focus":[r for r in rows if r["family"] in FAMILIES],
        "protected":[r for r in rows if r["P185_state"]=="correct"],
        "shared":[r for r in rows if r["shared"]=="True"],
        "panel":[r for r in rows if r["subset"]],"changed":[r for r in rows if r["changed"]],
        "outside":[r for r in rows if not r["family"]]}
    expected=dict(all=28450,focus=63,protected=21975,shared=4218,panel=515,outside=28338,
                  original=484,additional=5,open=26,diger=49,**WORDS,**FAMILIES,**cfg["previous"])
    for key,names in (("family",(*FAMILIES,"diger")),("panel",SETS),("subset",("original","additional","open")),
                      ("previous",cfg["previous"])):
        for name in names:
            sub[name]=[r for r in rows if r[key]==name]
    for name,n in expected.items():
        require(len(sub[name])==n,name+" kapsam")
    return sub

def evaluate(out,tag,cfg,data,tick):
    closed(out,tag)
    archive={r["address"]:r for r in records(RUN/"kararlar.tsv.gz")}
    cases={r["address"]:r for r in table(DIFF)}
    require(len(archive)==28450 and len(cases)==112,"P564 adresleri")
    traces=stream(out/"izler.jsonl.gz")
    labels={}
    web={}
    rows=[]
    documents=defaultdict(list)
    for panel,item,pred,actions in paired(data):
        if panel not in labels:
            tick(panel+" · P185 ve P564 ile sözcük ve kimlik denetimi")
            if panel=="DEV":
                labels[panel]=dev_reference()
            else:
                labels[panel],web=web_reference()
        sid=item["sentence"]
        line=next(traces)
        require((line["panel"],line["sentence"])==(panel,sid),"P565 iz sırası")
        for r,why in align(panel,item,pred,labels[panel].pop(sid),web.pop(sid,None),actions,line["trace"]):
            a=r["address"]
            rows.append(record(r,why,archive.pop(a),cases.pop(a,None)))
            documents[panel,r["document"]].append(r)
    require(next(traces,None) is None and not any(labels.values()) and not web and not archive and not cases,
            "Tekil adresler")
    levels={}
    docs=[]
    before=read(RUN/"sonuclar.json")["evaluation"]["levels"]
    for panel,level in LEVELS:
        name=panel+"_"+level
        items=[r for (s,d),rr in documents.items() if s==panel for r in rr]
        levels[name]={}
        for arm in ARMS:
            m=measure(items,arm,level)
            m["threshold_rejected"]=None
            if arm!="p565":
                require(m==before[name][arm],name+" "+arm+" P564")
            levels[name][arm]=m
            for (s,d),rr in documents.items():
                if s==panel:
                    m=measure(rr,arm,level)
                    docs.append(dict(dataset=name,document=d,arm=arm,**{j:m[j] for j in
                                ("n","correct","wrong","unknown","bpe","split")}))
    sub=sections(rows,cfg)
    totals={name:{k:counts(rr,k) for k in ARMS} for name,rr in sub.items()}
    for filename,name in (("kararlar.tsv.gz","all"),("inceleme_63.tsv","focus"),("kontrol_49.tsv","diger"),
            ("degisenler.tsv","changed"),("panel_515.tsv","panel"),("kazanim_46.tsv","gained"),
            ("engellenen_17.tsv","blocked"),("kayip_42.tsv","lost"),("yeni_yanlis_4.tsv","added_wrong"),
            ("koruma_21975.tsv.gz","protected"),("ortak_ret_4218.tsv.gz","shared")):
        write_table(out/filename,sub[name],list(rows[0]))
    write_table(out/"karsilastirma.tsv",[dict(group=g,arm=k,**v) for g,t in totals.items() for k,v in t.items()])
    write_table(out/"belgeler.tsv",docs)
    return dict(levels=levels,counts=totals)
