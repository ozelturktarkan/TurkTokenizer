"""Kapalı izlerin DEV ve P225 kaynak sözcüklerine, 258 hedefe ve 515 panele izdüşümü."""
from collections import Counter,defaultdict
from experiments.p543_kontrollu_a3.dosya import stream
from experiments.p563_uc_sistem_dev_web import karar
from experiments.p563_uc_sistem_dev_web.veri import control,dev_reference,web_reference
from experiments.p563_uc_sistem_dev_web.olcum import measure,write_table,LEVELS
from experiments.p563_uc_sistem_dev_web.tarama import joined
from .hazirla import ARMS,MODES,FOCUS,OLD,RUN,SETS,WORDS,read,table,require,pack
from .izler import closed,restore

def group(row):
    x,a,b=[row["states"][k]["state"] for k in ("P185","A","B")]
    if x=="wrong" and a==b=="bpe":
        return "veto"
    if x!="bpe" or a==b=="bpe":
        return ""
    hits={a,b}-{"bpe"}
    require(len(hits)==1,"İki kolda zıt kabul")
    hit=hits.pop()
    if hit=="correct":
        return "opportunity"
    if hit=="unknown":
        return "unknown"
    require(hit=="wrong" and row["a1"] in ("absent","present"),"Yeni yanlış kabul")
    return row["a1"]

def annotate(row,effects,refs,old,focus):
    addr=row["address"]
    label=group(row)
    states=row["states"]
    base=states["P185"]
    shared=base["state"]=="correct" and states["A"]["state"]==states["B"]["state"]=="bpe"
    target=focus.pop(addr,None)
    require(bool(label)==bool(target),addr+" 258 kapsam")
    if target:
        require(target["group"]==("both_reject_wrong" if label=="veto" else "new_accept") and
                target["raw"]==row["raw"] and target["reference"]==(row["reference"] or "") and
                target["a1"]==row["a1"] and all(target[a+"_state"]==states[a]["state"]
                and target[a+"_ids"]==pack(states[a]["ids"]) for a in ("P185","A","B")),addr+" hedef")
    ref=refs.pop(addr,None)
    subset=ref["subset"] if ref else ""
    expected=ref["expected_ids"] if ref else None
    d=effects[0] if len(effects)==1 else {}
    shadow=d.get("shadow")
    shadow_hit=False
    if ref:
        prior=old.pop(addr)
        require(ref["raw"]==row["raw"] and ref["reference"]==row["reference"]
                and base["route"]=="MORPH" and ref["p185"]==base["choice"]==prior["chosen"]==d.get("chosen")
                and prior["ids"]==base["ids"]==ref["ids"] and ref["web_ids"]==row["full_ids"]
                and (base["state"]=="correct")==(subset=="original"),addr+" panel")
        archive={x["key"]:x["ids"] for x in prior["candidates"]}
        require(shadow in archive and base["ids"] in archive[base["choice"]],addr+" P546 adayı")
        options=archive[shadow]
        chosen,ids=(shadow,options[0]) if shadow!=base["choice"] and len(options)==1 else (
            base["choice"],base["ids"])
        shadow_hit=bool(expected and chosen==ref["reference"] and ids==expected)
        shadow=chosen
    changed=any((states[k]["route"],states[k]["ids"])!=(base["route"],base["ids"]) for k in MODES)
    # Yalnız ölçüm için. Yeni kolun doğrusunu P185 rotasını koruyarak almak mümkün mü?
    limit=""
    if label=="opportunity":
        if not base["proposal_match"]:
            limit="other_proposal"
        elif base["reason"]!="P180_BPE":
            limit="prior_veto"
        elif not d.get("consensus"):
            limit="disagreement"
        else:
            limit="same_path"
    result=dict(address=addr,panel=row["panel"],document=row["document"],raw=row["raw"],group=label,
        subset=subset,shared=shared,changed=changed,a1=row["a1"],reference=row["reference"],
        p185=base["choice"],expected_ids=expected,shadow=shadow,shadow_hit=shadow_hit,
        context=ref["context"] if ref else "",reason=" | ".join(x["why"] for x in effects),
        opportunity_path=limit,rule=d.get("shadow_rule",""),support=d.get("support"),confirm=d.get("confirm",""),
        warning=d.get("warn",""),observed=d.get("observed"),other=d.get("other"))
    for k in (*ARMS,"A","B"):
        s=states[k]
        result[k+"_state"]=s["state"]
        result[k+"_root"]=s["root"]
        result[k+"_route"]=s["route"]
        result[k+"_ids"]=s["ids"]
        result[k+"_reason"]=s["reason"]
        result[k+"_right_bpe"]=s["correct_rejected"]
        if k in ARMS:
            require(s["choice"]==base["choice"] and s["chosen_ids"]==base["chosen_ids"],addr+" A3")
            result[k+"_same"]=bool(expected and s["state"]=="correct" and s["ids"]==expected)
    return result

def assess(panel,item,pred,labels,arch,actions):
    rebuilt=restore(pred,actions)
    compact={k:karar.archived_web(rebuilt[k]) for k in MODES} if panel=="P225" else {}
    spans=pred["P185"]["spans"]
    rows=karar.sentence(panel,item,pred,labels,arch)
    for w,r in zip(labels,rows,strict=True):
        effects=[actions[str(i)] for i,s in enumerate(spans) if str(i) in actions
                 and s["start"]<r["end"] and s["end"]>r["start"]]
        for k in MODES:
            if panel=="DEV":
                decision=karar.dev_one(w,rebuilt[k],k)
            else:
                decision,_=karar.web_one(w,rebuilt[k],compact[k],k)
            r["states"][k]=decision
        yield r,effects

def section(rr,k):
    def n(f):
        return sum(1 for x in rr if f(x))
    def val(x):
        return x[k+"_state"]
    def src(x):
        return x["P185_state"]
    keeps=[x for x in rr if x["subset"] in ("original","additional")]
    return dict(n=len(rr),correct=n(lambda x:val(x)=="correct"),wrong=n(lambda x:val(x)=="wrong"),
        unknown=n(lambda x:val(x)=="unknown"),bpe=n(lambda x:val(x)=="bpe"),split=n(lambda x:val(x)=="split"),
        gained=n(lambda x:src(x)!="correct" and val(x)=="correct"),
        lost=n(lambda x:src(x)=="correct" and val(x)!="correct"),
        retained=n(lambda x:src(x)==val(x)=="correct" and x[k+"_ids"]==x["P185_ids"]),
        added_wrong=n(lambda x:src(x)!="wrong" and val(x)=="wrong"),
        blocked=n(lambda x:src(x)=="wrong" and val(x)=="bpe"),
        added_unknown=n(lambda x:src(x)!="unknown" and val(x)=="unknown"),
        target=len(keeps),shadow=sum(x["shadow_hit"] for x in keeps),same=sum(x[k+"_same"] for x in keeps),
        correct_rejected=n(lambda x:x[k+"_right_bpe"]))

def groups(items,cfg):
    subsets={g:[r for r in items if r["group"]==g] for g in cfg["groups"]}
    subsets.update({g:[r for r in items if r["subset"]==g] for g in cfg["panel"]})
    subsets.update({g:[r for r in items if r["panel"]==g] for g in SETS})
    subsets.update(all=items,focus=[r for r in items if r["group"]],panel=[r for r in items if r["subset"]],
        shared=[r for r in items if r["shared"]],protected=[r for r in items if r["P185_state"]=="correct"],
        outside=[r for r in items if not r["group"]])
    for g,n in {**cfg["groups"],**cfg["panel"],**WORDS,"all":28450,"focus":258,"panel":515,
                "shared":4218,"protected":21975}.items():
        require(len(subsets[g])==n,g+" kapsam")
    require(sum(bool(r["subset"]) for r in subsets["focus"])==30,"Panel ve hedef kesişimi")
    return subsets

def evaluate(out,tag,cfg,raw,tick):
    closed(out,tag)
    refs=control()
    old=read(OLD)
    focus={r["address"]:r for r in table(FOCUS)}
    baseline=read(RUN/"sonuclar.json")["evaluation"]
    require(len(focus)==258 and old.keys()==refs.keys(),"P545 ve P563 kapsamı")
    traces=iter(stream(out/"izler.jsonl.gz"))
    items=[]
    levels={}
    docs=[]
    for panel in SETS:
        tick(panel+" · kaynak, aday eksiği ve panel adresleri")
        labels,archive=(dev_reference(),{}) if panel=="DEV" else web_reference()
        evaluated=[]
        for item,pred in joined(RUN,panel,raw[panel]):
            sid=item["sentence"]
            line=next(traces)
            require(line["sentence"]==sid and line["panel"]==panel,sid+" iz sırası")
            for r,effects in assess(panel,item,pred,labels.pop(sid),archive.pop(sid,None),line["actions"]):
                items.append(annotate(r,effects,refs,old,focus))
                evaluated.append(r)
        require(not labels and not archive and len(evaluated)==WORDS[panel],panel+" kaynak")
        by_doc=defaultdict(list)
        for r in evaluated:
            by_doc[r["document"]].append(r)
        require(len(by_doc)==(36 if panel=="DEV" else 512),panel+" belgeler")
        for name,level in LEVELS:
            if name!=panel:
                continue
            key=name+"_"+level
            totals={a:measure(evaluated,a,level) for a in (*ARMS,"A","B")}
            for a,prior in baseline["reports"][key]["totals"].items():
                require(totals[a]==prior,key+" P563 "+a)
            levels[key]={a:totals[a] for a in ARMS}
            for a in MODES:
                levels[key][a]["threshold_rejected"]=None
            for doc,rr in by_doc.items():
                for k in ARMS:
                    m=measure(rr,k,level)
                    docs.append(dict(dataset=key,document=doc,arm=k,**{x:m[x] for x in
                        ("n","correct","wrong","unknown","bpe","split","partial_morph")}))
    require(next(traces,None) is None and not refs and not old and not focus,"Adres eşlemesi")
    require(len(items)==len({x["address"] for x in items})==28450,"Tekil konum")
    parts=groups(items,cfg)
    counts={name:{k:section(rr,k) for k in ARMS} for name,rr in parts.items()}
    for k in ARMS:
        m=counts["all"][k]
        require(m["correct"]==21975+m["gained"]-m["lost"] and m["lost"]+m["retained"]==21975,
                k+" koruma ve kimlikler")
    fields=list(items[0])
    for filename,rows in (("kararlar.tsv.gz",items),("degisenler.tsv",[r for r in items if r["changed"]]),
            ("inceleme_258.tsv",parts["focus"]),("panel_515.tsv",parts["panel"]),
            ("bes_ek.tsv",parts["additional"]),("koruma_21975.tsv.gz",parts["protected"]),
            ("ortak_ret_4218.tsv.gz",parts["shared"])):
        write_table(out/filename,rows,fields)
    write_table(out/"karsilastirma.tsv",[dict(group=g,arm=k,**v) for g,t in counts.items() for k,v in t.items()])
    write_table(out/"belgeler.tsv",docs)
    limits=Counter(r["opportunity_path"] for r in parts["opportunity"])
    return dict(levels=levels,counts=counts,changed=sum(r["changed"] for r in items),
                limits={key:limits[key] for key in ("other_proposal","prior_veto","disagreement","same_path")})
