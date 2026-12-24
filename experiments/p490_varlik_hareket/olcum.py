"""Sabit izleri, P489 önerilerini ve ayrı TRAIN taramasını karşılaştır."""
from collections import Counter
from experiments.p463_yerel_bag.olcum import tsv
from .hazirla import HERE,RUN,read,lines,require
from .dosya import save
from .bag import FORMS,lower


def key(v):
    return v["package"],v["position"]


def profile(rows):
    result={"n":len(rows)}
    for mode in ("near","strict","full"):
        result[mode]={kind:sum(r[mode]["kind"]==kind for r in rows) for kind in ("varlık","hareket","ertele")}
    result.update(extended=sum(v["extended"] for v in rows),
                  prior=sum(bool(v["previous"]) for v in rows),
                  replaced=sum(bool(v["previous"] and v["full"]["paths"]) and
                               set(v["previous"]).isdisjoint(v["full"]["paths"]) for v in rows),
                  withdrawn=sum(bool(v["previous"]) and not v["full"]["paths"] for v in rows),
                  multiple=sum(len(v["full"]["paths"])>1 for v in rows))
    return result


def summarize(out,checks):
    goal=read(HERE/"hedefler.json")
    prior=read(RUN/"result.json")
    old=prior["comparison"]
    extras={key(r):r for r in old["extra"]}
    bank={key(r):r for r in lines(out/"izler.jsonl")}
    held=set(map(tuple,goal["controls"]))
    active=set(map(tuple,goal["active"]))
    rows=[dict(q,old=q["baseline"],full=q["baseline"],test={"both":q["previous"]}) for q in goal["questions"]]
    controls=[r for r in rows if r["group"]=="korunan"]
    multi=[r for r in rows if r["group"]=="çoklu"]
    unresolved=[r for r in rows if r["status"]!="uyum"]
    source=[r for r in rows if r["cohort"]=="kaynakla uyum"]
    positions={r["position"] for r in rows}
    targets=[]
    others=[]
    by_address={}
    for k,v in bank.items():
        if v["probe"] is None:
            if v["related"]:
                others.append(v)
            continue
        pos=v["position"]
        require(pos not in positions and pos not in goal["excluded"],k)
        item=dict(package=k[0],position=pos,raw=v["raw"],previous=extras.get(k,{}).get("paths",[]),**v["probe"])
        targets.append(item)
        first=by_address.setdefault(pos,item)
        require(all(first[f]==item[f] for f in ("raw","near","strict","full","previous","context")),pos)
    unique=list(by_address.values())
    watch=[v for v in unique if v["previous"]]
    require(len(targets)==9 and len(unique)==7 and len(watch)==3 and len(others)==12 and
            Counter(lower(v["raw"]) for v in unique)=={"vardı":4,"varsa":2,"varmıştı":1},"Varlık grubu")
    kept=[r for k,r in extras.items() if bank[k]["probe"] is None]
    require(len(kept)==57,"Diğer ek öneriler")
    extra=kept+[dict(package=v["package"],position=v["position"],raw=v["raw"],control=key(v) in held,
                    active=key(v) in active,other_task=False,**v["full"]) for v in targets if v["full"]["paths"]]
    survey=read(out/"ek_train.json")
    external=[dict(position=v["position"],document=v["document"],raw=v["raw"],words=" ".join(v["words"]),
                   previous=(v["prior"] or {}).get("paths",[]),**v["probe"]) for v in survey["rows"]]
    totals=dict(questions=len(rows),addresses=len(positions),traces=len(bank),units=len({k for n,k in bank}),
                combined=218,combined_addresses=197,protected=len(controls),source_checks=len(source),
                unresolved=len(unresolved),multiple=len(multi),paired=len(old["paired"]),rivals=len(old["rivals"]),
                related=len(others),focus=len(targets),by_address=profile(unique),watched=profile(watch),
                retained=len(kept),extra=len(extra),external=profile(external),inventory=survey["counts"],
                external_docs=len({r["document"] for r in external}),
                by_form={name:{f:profile([r for r in group if lower(r["raw"])==f]) for f in sorted(FORMS)}
                         for name,group in (("primary",unique),("external",external))})
    def table(name,group,fields):
        tsv(out/(name+".tsv"),fields,[[r[f] for f in fields] for r in group])
    def details(name,group,fields):
        columns=["previous","context","yakın","sıkı","geniş","ek ipucu","gerekçe","yollar"]
        tsv(out/(name+".tsv"),fields+columns,
            [[r[f] for f in fields]+[r["previous"]," ".join(r["context"]),r["near"]["kind"],
              r["strict"]["kind"],r["full"]["kind"],r["extended"],r["full"]["reason"],r["full"]["paths"]]
             for r in group])
    details("varlik",targets,["package","position","raw"])
    details("adresler",unique,["package","position","raw"])
    details("ek_train",external,["document","position","raw","words"])
    table("diger_bicimler",others,["package","position","raw","related","probe"])
    for name,group in (("koruma",kept),("yan_etkiler",extra)):
        table(name,group,["package","position","raw","control","active","other_task","kind","reason","paths"])
    table("rakipler",old["rivals"],["package","position","raw","proposal","hint","observed"])
    for name,group in (("inceleme",rows),("kaynak_kontrol",source),("acik",unresolved),("coklu",multi)):
        fields=["package","position","raw","branch","cohort","status","source"]
        tsv(out/(name+".tsv"),fields+["P484","P489 durumu","P489 yolları"],
            [[r[f] for f in fields]+[r["baseline"]["paths"],r["previous"]["state"],r["previous"]["paths"]] for r in group])
    comparison=dict(totals=totals,targets=targets,unique=unique,extra=extra,related=others,
                    paired=old["paired"],rivals=old["rivals"],applied=False)
    save(out/"karsilastirma.json",comparison)
    save(out/"kontroller.json",dict(rows=controls,unresolved=unresolved,checks=checks,excluded=goal["excluded"],
        active=goal["active"],controls=goal["controls"],applied=False))
    return dict(phase="P490",source_run=RUN.name,totals=totals,checks=checks,rows=rows,controls=controls,
        comparison=comparison,agent_draft=True,relation_gold=False,independent_evaluation=False,
        applied=False,training_applied=False,calibration_applied=False,production_changed=False,sealed_test_used=False)
