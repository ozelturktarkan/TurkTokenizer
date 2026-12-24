"""60 yeni izi kapattıktan sonra P491 ve geçmiş çekim kuralıyla karşılaştır."""
from experiments.p463_yerel_bag.olcum import tsv
from .hazirla import HERE,RUN,read,lines,require
from .dosya import save
from .bag import RULES


def count(rows):
    return dict(n=len(rows),exist=sum(r["final"]["kind"]=="varlık" for r in rows),
                arrive=sum(r["final"]["kind"]=="hareket" for r in rows),
                pending=sum(not r["final"]["paths"] for r in rows),
                blocked=sum(r["probe"]["blocked"] for r in rows),
                additions=sum(r["new"] for r in rows),different=sum(r["conflict"] for r in rows),
                agree=sum(r["agreement"] for r in rows),
                multiple=sum(len(r["final"]["paths"])>1 for r in rows))


def summarize(out,checks):
    goal=read(HERE/"hedefler.json")
    groups=goal["review_groups"]
    old=read(RUN/"result.json")
    carried=old["comparison"]
    refs={r["position"]:r for r in carried["targets"]}
    data={r["position"]:r for r in lines(out/"birimler.jsonl")}
    bank={r["position"]:r for r in lines(out/"izler.jsonl")}
    require(len(bank)==60 and bank.keys()==data.keys()==refs.keys(),"Adresler")
    targets=[]
    for pos,r in bank.items():
        ref=refs[pos]
        local=ref["origin"]=="ana"
        oldpath=ref["past"]
        before=ref["final"]
        probe=r["probe"]
        proposal=probe["decision"]
        a,b=set(before["paths"]),set(proposal["paths"])
        require((pos in groups)==(not a) and r["raw"]==ref["raw"],pos)
        units=data[pos]["units"]
        i=data[pos]["index"]
        words=" ".join("["+u["raw"]+"]" if j==i else u["raw"] for j,u in enumerate(units))
        targets.append(dict(position=pos,raw=r["raw"],words=words,origin="ana" if local else "ek",
                    group=groups.get(pos,"koruma"),past=oldpath,previous=before,probe=probe,
                    final=before if a else proposal,new=bool(b and not a),
                    agreement=bool(a and b and a==b),conflict=bool(a and b and a!=b)))
    focus=[r for r in targets if r["position"] in groups]
    retained=[r for r in targets if r["previous"]["paths"]]
    former=[r for r in targets if r["origin"]=="ek" and r["past"]]
    pending=[r for r in targets if not r["final"]["paths"]]
    added=[r for r in targets if r["new"]]
    conflicts=[r for r in targets if r["conflict"] or r["probe"]["blocked"]]
    require((len(focus),len(retained),len(former))==(13,47,13),"Panel")
    grouped={g:count([r for r in focus if r["group"]==g]) for g in dict.fromkeys(groups.values())}
    rules={}
    for name in RULES:
        hits=[r for r in focus if name in r["probe"]["evidence"]]
        rules[name]=dict(hits=len(hits),added=sum(r["new"] for r in hits),
                         only=sum(r["new"] and len(r["probe"]["evidence"])==1 for r in hits),
                         blocked=sum(r["probe"]["blocked"] for r in hits))
    facts=[]
    for v in targets:
        pos=v["position"]
        probe=v["probe"]
        prior=refs[pos]["probe"]
        facts.append(dict(position=pos,raw=v["raw"],old=prior["evidence"],current=probe["evidence"],
                     notes=probe["warnings"],diagnostic=probe["diagnostic"],prior_blocked=prior["blocked"],
                     released=bool(prior["blocked"] and v["new"])))
    rows=old["rows"]
    controls=old["controls"]
    unresolved=[r for r in rows if r["status"]!="uyum"]
    multi=[r for r in rows if r["group"]=="çoklu"]
    source=[r for r in rows if r["cohort"]=="kaynakla uyum"]
    totals=dict(traces=len(bank),primary=count([r for r in targets if r["origin"]=="ana"]),
                external=count([r for r in targets if r["origin"]=="ek"]),combined=count(targets),
                focus=count(focus),preserved=count(retained),former=count(former),
                groups=grouped,rules=rules,review=len(conflicts),
                released=sum(v["released"] for v in facts),diagnostics=sum(bool(v["diagnostic"]) for v in facts),
                warnings=sum(bool(v["notes"]) for v in facts),
                questions=len(rows),addresses=len({r["position"] for r in rows}),protected=len(controls),
                unresolved=len(unresolved),multiple=len(multi),source_checks=len(source),
                paired=len(carried["paired"]),rivals=len(carried["rivals"]),extra=len(carried["extra"]))
    def table(name,group,fields):
        tsv(out/(name+".tsv"),fields,[[r[f] for f in fields] for r in group])
    table("dayanaklar",facts,["position","raw","prior_blocked","released","old","current","notes","diagnostic"])
    table("gruplar",[dict(group=g,**c) for g,c in grouped.items()],["group",*totals["focus"]])
    fields=["position","raw","origin","group","past","new","agreement","conflict"]
    for name,group in (("adresler",targets),("oneriler",added),("ertelemeler",pending),
                       ("korunan_47",retained),("eski_cekim",former),("cakismalar",conflicts)):
        header=fields+["P491","yeni kural","engel","dayanak","gerekçe","birleşik","yollar","cümle"]
        cells=[]
        for r in group:
            p=r["probe"]
            cells.append([r[f] for f in fields]+[r["previous"]["kind"],p["decision"]["kind"],p["blocked"],
                ", ".join(p["evidence"]),p["decision"]["reason"],r["final"]["kind"],r["final"]["paths"],r["words"]])
        tsv(out/(name+".tsv"),header,cells)
    for name,group in (("inceleme",rows),("kaynak_kontrol",source),("acik",unresolved),("coklu",multi)):
        fields=["package","position","raw","branch","cohort","status","source"]
        tsv(out/(name+".tsv"),fields+["P484","P489 durumu","P489 yolları"],
            [[r[f] for f in fields]+[r["baseline"]["paths"],r["previous"]["state"],r["previous"]["paths"]] for r in group])
    table("rakipler",carried["rivals"],["package","position","raw","proposal","hint","observed"])
    table("yan_etkiler",carried["extra"],["package","position","raw","control","active","other_task","kind","reason","paths"])
    comparison=dict(totals=totals,facts=facts,targets=targets,extra=carried["extra"],paired=carried["paired"],
                    rivals=carried["rivals"],applied=False)
    save(out/"karsilastirma.json",comparison)
    save(out/"kontroller.json",dict(rows=controls,unresolved=unresolved,checks=checks,excluded=goal["excluded"],
        active=goal["active"],controls=goal["controls"],applied=False))
    return dict(phase="P492",source_run=RUN.name,totals=totals,checks=checks,rows=rows,controls=controls,
        comparison=comparison,agent_draft=True,relation_gold=False,independent_evaluation=False,
        applied=False,training_applied=False,calibration_applied=False,production_changed=False,sealed_test_used=False)
