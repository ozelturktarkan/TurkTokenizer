"""Ortak karar izlerini kapattıktan sonra dondurulmuş kayıtlarla karşılaştır."""
from collections import Counter,defaultdict
from experiments.p463_yerel_bag.olcum import tsv
from experiments.p489_dort_baglam.olcum import compare,shape
from .hazirla import HERE,RUN,read,lines,require
from .dosya import save


def key(r):
    return r["package"],r["position"]


def change(a,b):
    if not a:
        return "yeni" if b else "boş"
    if not b:
        return "kayıp"
    return "aynı" if set(a)==set(b) else "farklı"


def count(rows):
    c=Counter(r["delta"] for r in rows)
    return dict(n=len(rows),kept=c["aynı"],empty=c["boş"],lost=c["kayıp"],different=c["farklı"],added=c["yeni"])


def summarize(out,checks):
    goal=read(HERE/"hedefler.json")
    prior=read(RUN/"result.json")
    old=prior["comparison"]
    bank={key(v):v for v in lines(out/"izler.jsonl")}
    questions={key(v):v for v in prior["rows"]}
    extras={key(v):v for v in old["extra"]}
    previous={r["position"]:r for r in old["targets"]}
    require(len(bank)==6887 and len(questions)==389 and len(extras)==66 and
            not questions.keys() & extras.keys() and questions.keys()|extras.keys()<=bank.keys(),"Taban")
    rows=[]
    changes=[]
    conflicts=[]
    outside=[]
    var={}
    links=defaultdict(list)
    for k,v in bank.items():
        pos=k[1]
        p=v["probe"]
        now=p["decision"]
        if k in questions:
            old_paths=questions[k]["test"]["both"]["paths"]
            panel="soru"
        elif k[0]=="ek":
            old_paths=previous[pos]["final"]["paths"]
            panel="ek belge"
        else:
            old_paths=extras.get(k,{}).get("paths",[])
            panel="soru dışı"
        delta=change(old_paths,now["paths"])
        rec=dict(package=k[0],position=pos,raw=v["raw"],panel=panel,delta=delta,previous=old_paths,
                 current=now["paths"],kind=now["kind"],rule=p["rule"],reason=now["reason"])
        if delta not in ("aynı","boş"):
            changes.append(rec)
        if p["rule"] in ("çelişki","yönelme") or "farklı genel öneri" in p["flags"]:
            conflicts.append(rec)
        if k in questions:
            q=questions[k]
            t=compare(q,now)
            r=dict(q,previous=q["test"]["both"],test={"both":t},delta=delta,shape=shape(now["paths"]))
            rows.append(r)
            links[pos].append(r)
        elif k[0]!="ek" and (old_paths or now["paths"]):
            outside.append(rec)
        if p["route"]=="var":
            ref=previous[pos]
            require(ref["final"]["paths"]==old_paths,pos)
            item=dict(position=pos,raw=v["raw"],origin=ref["origin"],words=ref["words"],past=ref["past"],
                      previous=ref["final"],final=now,probe=p,delta=delta)
            first=var.setdefault(pos,item)
            require(first==item,"Aynı adreste farklı bağlam kararı")
    require(len(rows)==389 and len(links)==365 and var.keys()==previous.keys(),"Paneller")
    targets=list(var.values())
    former=[v for v in targets if v["origin"]=="ek" and v["past"]]
    focus=[v for v in rows if v["cohort"] in ("ana","diğer fark")]
    source=[v for v in rows if v["cohort"]=="kaynakla uyum"]
    ctrls=[v for v in rows if v["group"]=="korunan"]
    pending=[v for v in rows if v["status"]!="uyum"]
    mult=[v for v in focus if len(v["test"]["both"]["paths"])>1]
    pairs=[]
    for v in old["paired"]:
        a,b=links[v["position"]]
        pairs.append(dict(position=v["position"],raw=v["raw"],same=v["same"],
                          now=set(a["test"]["both"]["paths"])==set(b["test"]["both"]["paths"])))
    rivals=[dict(r,current=bank[key(r)]["probe"]["decision"]["paths"]) for r in old["rivals"]]
    totals=dict(traces=len(bank),units=len({k[1] for k in bank}),questions=count(rows),addresses=len(links),
        focus=count(focus),focus_addresses=len({v["position"] for v in focus}),controls=count(source),
        source_opposed=sum(v["test"]["both"]["state"] in ("başka","P484") for v in source),
        forms=dict(Counter(v["shape"] for v in focus)),states=dict(Counter(v["test"]["both"]["state"] for v in focus)),
        outside=count(outside),var=count(targets),former=count(former),
        readings=dict(Counter(v["final"]["kind"] for v in targets)),
        former_readings=dict(Counter(v["final"]["kind"] for v in former)),
        multiple=sum(len(v["final"]["paths"])>1 for v in targets),
        paired=len(pairs),inconsistent=sum(not r["now"] for r in pairs),
        changes=len(changes),conflicts=len(conflicts),open=len(pending),rivals=len(rivals),
        proofs=sum(bool(v["probe"]["head"]) for v in bank.values()))
    columns=["package","position","raw","cohort","branch","status","delta","shape"]
    for name,group in (("inceleme",rows),("kaynak_kontrol",source),("coklu",mult),("acik",pending)):
        tsv(out/(name+".tsv"),columns+["P484","önceki","şimdi","yeni durum","gerekçe"],
            [[v[c] for c in columns]+[v["full"]["paths"],v["previous"]["paths"],v["test"]["both"]["paths"],
             v["test"]["both"]["state"],v["test"]["both"]["reason"]] for v in group])
    columns=["package","position","raw","panel","delta","previous","current","kind","rule","reason"]
    for name,group in (("degisimler",changes),("yan_etkiler",outside),("cakismalar",conflicts)):
        tsv(out/(name+".tsv"),columns,[[r[c] for c in columns] for r in group])
    for name,group in (("varlik",targets),("eski_cekim",former)):
        tsv(out/(name+".tsv"),["adres","yazım","grup","fark","P489 çekim","P492","ortak","yollar","gerekçe",
             "işaretler","tanı","cümle"],[[v["position"],v["raw"],v["origin"],v["delta"],v["past"],
             v["previous"]["kind"],v["final"]["kind"],v["final"]["paths"],v["final"]["reason"],
             v["probe"]["flags"],v["probe"]["diagnostic"],v["words"]] for v in group])
    for name,group in (("ciftler",pairs),("rakipler",rivals)):
        fields=list(group[0])
        tsv(out/(name+".tsv"),fields,[[r[c] for c in fields] for r in group])
    comparison=dict(totals=totals,targets=targets,changes=changes,conflicts=conflicts,extra=outside,
                    paired=pairs,rivals=rivals,applied=False)
    save(out/"karsilastirma.json",comparison)
    save(out/"kontroller.json",dict(rows=ctrls,unresolved=pending,checks=checks,excluded=goal["excluded"],
        active=goal["active"],controls=goal["controls"],applied=False))
    return dict(phase="P493",source_run=RUN.name,totals=totals,checks=checks,rows=rows,controls=ctrls,
        comparison=comparison,agent_draft=True,relation_gold=False,independent_evaluation=False,
        applied=False,training_applied=False,calibration_applied=False,production_changed=False,sealed_test_used=False)
