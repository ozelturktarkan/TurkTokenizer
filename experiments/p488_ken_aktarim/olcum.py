"""Seçimden sonra aynı kararları soru ve benzersiz adres düzeyinde karşılaştır."""
from collections import defaultdict
from experiments.p463_yerel_bag.olcum import tsv
from .hazirla import HERE,RUN,PHYSICAL,read,lines,require
from .dosya import save
from .bag import MODES,parse

STATES=("P484","kaynak","ikisi","başka","ertele")
COHORTS=("ana","diğer fark","kaynakla uyum","kaynak sınırı","ayrı")


def compare(q,v):
    keys=set(v["paths"])
    old=bool(keys.intersection(q["baseline"]["paths"]))
    src=q["source"] in keys
    state=("ertele" if not keys else "ikisi" if old and src else "P484" if old
           else "kaynak" if src else "başka")
    return dict(v,state=state,preferred=bool(keys.intersection(q["preferred"])))


def count(rows):
    return {m:{z:sum(r["test"][m]["state"]==z for r in rows) for z in STATES} for m in MODES}


def unique(rows):
    keep={}
    for r in rows:
        keep.setdefault(r["position"],r)
    return list(keep.values())


def shape(keys):
    if not keys:
        return "erteleme"
    if len(keys)==1:
        return "tek"
    if len(keys)==2:
        a,b=(parse(k) for k in keys)
        if (a[2] and b[2] and a[:2]==b[:2] and a[3]==b[3] and a[2][:-1]==b[2][:-1]
                and {a[2][-1][0],b[2][-1][0]}=={"CONV_KEN","COP_WHILE"}
                and a[2][-1][1]==b[2][-1][1]):
            return "yalnız son etiket"
    return "diğer çoklu"


def summarize(out,checks):
    goal=read(HERE/"hedefler.json")
    bank={(r["package"],r["position"]):r for r in lines(out/"izler.jsonl")}
    prior={(r["package"],r["position"]):r for r in lines(PHYSICAL/"izler.jsonl")}
    before={(r["package"],r["position"]):r for r in lines(RUN/"izler.jsonl")}
    require(before.keys()==bank.keys() and all(v["modes"]["base"]==before[k]["modes"]["both"]
            and v["raw"]==before[k]["raw"] for k,v in bank.items()),"P487 izi yeniden üretilemedi")
    require(len(bank)==6834 and bank.keys()==prior.keys(),"Kapsam")
    rows=[]
    bundle=defaultdict(list)
    for q in goal["questions"]:
        key=q["package"],q["position"]
        v=bank[key]
        require(q["raw"]==v["raw"]==prior[key]["raw"] and q["baseline"]["paths"]==prior[key]["full"],key)
        test={m:compare(q,v["modes"][m]) for m in MODES}
        require(test["base"]==q["previous"],key)
        row=dict(q,old=q["baseline"],full=q["baseline"],test=test)
        rows.append(row)
        bundle[key[1]].append(row)
    pairs=[]
    for pos,qs in bundle.items():
        if len(qs)==2:
            x,y=qs
            pairs.append(dict(position=pos,raw=x["raw"],same=set(x["full"]["paths"])==set(y["full"]["paths"]),
                              same_probe=all(x["test"][m]["paths"]==y["test"][m]["paths"] for m in MODES)))
    cohorts={g:[r for r in rows if r["cohort"]==g] for g in COHORTS}
    main=cohorts["ana"]
    main_by_address=unique(main)
    deferred=[r for r in main if r["previous"]["state"]=="ertele"]
    protected=[r for r in main if r["previous"]["paths"]]
    require(len(deferred)==3 and len(protected)==195,"P487 ana kayıtlar")
    controls=[r for r in rows if r["group"]=="korunan"]
    multi=[r for r in rows if r["group"]=="çoklu"]
    unresolved=[r for r in rows if r["status"]!="uyum"]
    targets={(r["package"],r["position"])for r in rows}
    active=set(map(tuple,goal["active"]))
    held=set(map(tuple,goal["controls"]))
    extra=[]
    rivals=[]
    panel={(r["package"],r["position"]):r["cohort"] for r in rows}
    changes=[]
    reasons=[]
    for key,v in bank.items():
        p=prior[key]
        initial,safe,final=(v["modes"][m] for m in MODES)
        if initial["paths"]==final["paths"] and initial["reason"]!=final["reason"]:
            reasons.append(dict(package=key[0],position=key[1],raw=v["raw"],cohort=panel.get(key,"ek"),
                                previous=initial["reason"],current=final["reason"],proposed=bool(final["paths"])))
        if set(initial["paths"])!=set(final["paths"]):
            changes.append(dict(package=key[0],position=key[1],raw=v["raw"],cohort=panel.get(key,"ek"),
                                control=key in held,active=key in active,other_task=key[1] in bundle and key not in panel,
                                step="sağ öbek" if initial!=safe else "alıntı",
                                change="eklendi" if not initial["paths"] else "çekildi" if not final["paths"] else "değişti",
                                previous=initial["paths"],current=final["paths"],reason=final["reason"]))
        if key not in targets and v["modes"]["both"]["paths"]:
            extra.append(dict(package=key[0],position=key[1],raw=v["raw"],control=key in held,
                              active=key in active,other_task=key[1] in bundle,**v["modes"]["both"]))
        if p["proposal"] or p["hint"]:
            rivals.append(dict(package=key[0],position=key[1],raw=v["raw"],proposal=p["proposal"],
                               hint=p["hint"],observed=v["modes"]["both"]["paths"]))
    fam={}
    for g in goal["focus_groups"]:
        selected=[r for r in main if r["difference"]==g]
        fam[g]=dict(questions=len(selected),addresses=len(unique(selected)),scores=count(selected))
    ambiguous=[k for k,qs in bundle.items() if len(qs)>1 and qs[0]["cohort"]=="ana" and
               any(q["source"]!=qs[0]["source"] or any(q["test"][m]["state"]!=qs[0]["test"][m]["state"] for m in MODES) for q in qs[1:])]
    controls_changed=[q["position"] for q in cohorts["kaynakla uyum"] if q["test"]["both"]["state"] in ("P484","başka")]
    base={f:sum(q["full"][f] for q in rows) for f in ("one","multi","preferred","source")}
    old_extra={k for k,z in before.items() if k not in targets and z["modes"]["both"]["paths"]}
    new_extra={(r["package"],r["position"]) for r in extra}
    require(len(old_extra)==42,"P487 yan önerileri")
    transitions=dict(deferred=count(deferred),preserved=sum(r["previous"]["paths"]==r["test"]["both"]["paths"] for r in protected),
                     protected=count(protected),changed=len(changes),added=len(new_extra-old_extra),
                     removed=len(old_extra-new_extra),retained=len(old_extra&new_extra),
                     single=sum(len(r["test"]["both"]["paths"])==1 for r in deferred),
                     multiple=sum(len(r["test"]["both"]["paths"])>1 for r in deferred))
    profiles=[]
    for r in main:
        old_paths=r["previous"]["paths"]
        final_paths=r["test"]["both"]["paths"]
        profiles.append(dict(package=r["package"],position=r["position"],raw=r["raw"],family=r["difference"],
                             previous=shape(old_paths),current=shape(final_paths),keys=final_paths))
    forms={name:sum(r["current"]==name for r in profiles)
           for name in ("tek","yalnız son etiket","diğer çoklu","erteleme")}
    witnesses=[]
    questions={(r["package"],r["position"]):r for r in rows}
    for k,v in bank.items():
        proof=v["proof"]
        if not proof:
            continue
        r=questions.get(k)
        expected=r["expected_head"] if r and r["branch"]=="K12.1" else None
        old_paths=v["modes"]["base"]["paths"]
        witnesses.append(dict(package=k[0],position=k[1],raw=v["raw"],cohort=panel.get(k,"ek"),
                              old=bool(old_paths),expected=expected,
                              agreement=expected==proof["head"] if expected else None,
                              conflict=bool(old_paths and not set(old_paths)&set(proof["paths"])),**proof))
    matching=[r for r in witnesses if r["cohort"]=="ana" and not r["old"]]
    evidence=dict(total=len(witnesses),novel=len(matching),head_match=sum(z["agreement"] is True for z in matching),
                  local=sum(r["scope"]=="aynı" for r in matching),conflict=sum(r["conflict"] for r in witnesses))
    totals=dict(evidence=evidence,transitions=transitions,forms=forms,reasons=len(reasons),
        terminal_addresses=len({r["position"] for r in profiles if r["current"]=="yalnız son etiket"}),questions=len(rows),addresses=len(bundle),traces=len(bank),units=len({k for n,k in bank}),
        paired=len(pairs),divergent=sum(not r["same"] for r in pairs),probe_divergent=sum(not r["same_probe"] for r in pairs),
        unresolved=len(unresolved),baseline=base,cohorts={g:count(rs) for g,rs in cohorts.items()},families=fam,
        focus=len(main),focus_addresses=len(main_by_address),address_counts=count(main_by_address),
        address_conflicts=ambiguous,control_opposition=controls_changed,extra=len(extra),rivals=len(rivals))
    def write(name,rs):
        columns=["package","position","raw","branch","cohort","difference","source_state","status","source"]
        tsv(out/(name+".tsv"),columns+["P484","P487","sağ öbek","alıntı dahil","gerekçe","öneri"],
            [[r[c] for c in columns]+[r["full"]["paths"]]+[r["test"][m]["state"] for m in MODES]+
             [r["test"]["both"][k] for k in ("reason","paths")] for r in rs])
    for name,rs in (("inceleme",rows),("ertelenenler",deferred),("ana",main),("adresler",main_by_address),("diger_farklar",cohorts["diğer fark"]),
                    ("kaynak_kontrol",cohorts["kaynakla uyum"]),("kontroller",controls),("coklu",multi),("acik",unresolved)):
        write(name,rs)
    for name,rs,cols in (("taniklar",witnesses,["package","position","raw","cohort","scope","old","head","head_raw",
                          "expected","agreement","conflict","reason","paths","head_keys"]),
                         ("gerekceler",reasons,["package","position","raw","cohort","previous","current","proposed"]),
                         ("gosterimler",profiles,["package","position","raw","family","previous","current","keys"]),
                         ("degisim",changes,["package","position","raw","cohort","control","active","other_task",
                                     "step","change","previous","current","reason"]),
                         ("yan_etkiler",extra,["package","position","raw","control","active","other_task","kind","reason","paths"]),
                         ("rakipler",rivals,["package","position","raw","proposal","hint","observed"])):
        tsv(out/(name+".tsv"),cols,[[r[f] for f in cols] for r in rs])
    comparison=dict(totals=totals,witnesses=witnesses,changes=changes,reasons=reasons,profiles=profiles,paired=pairs,extra=extra,rivals=rivals,applied=False)
    save(out/"karsilastirma.json",comparison)
    save(out/"kontroller.json",dict(rows=controls,unresolved=unresolved,checks=checks,excluded=goal["excluded"],
        active=goal["active"],controls=goal["controls"],applied=False))
    return dict(phase="P488",source_run=RUN.name,totals=totals,checks=checks,rows=rows,controls=controls,
        comparison=comparison,agent_draft=True,relation_gold=False,independent_evaluation=False,
        applied=False,training_applied=False,calibration_applied=False,production_changed=False,sealed_test_used=False)
