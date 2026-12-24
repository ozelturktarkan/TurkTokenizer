"""Yalnız kapanmış izleri etiketlerle karşılaştır. Eski ve yeni riskleri ayır."""
from collections import Counter
import json
from time import perf_counter
from experiments.p511_bulunma_iyelik.izler import stream
from experiments.p511_bulunma_iyelik.olcum import export, cell
from experiments.p520_yinelemeli_denetim.olcum import PRESENT, GAP, score
from experiments.p521_dort_dal_uyumu.olcum import state, transition, pack
from experiments.p521_dort_dal_uyumu.bag import FOUR
from .hazirla import HERE, RUN, TABLES, STAGES, LEDGER, OBS, cohorts, index, read, table, require
from .bag import MODES, REASONS
from .dosya import save

FIELDS=("n active single multi conflict silent present hit single_hit wrong_single gap outside "
        "selector corrected harmed changed retained lost fixed deferred lost_to_wrong lost_to_silent unscored_change wrong_again new_wrong new_harm removed_harm").split()
COLS=("address raw branch cohort context anchor status selector gold dar26 ek28 bag29 dar29 ek29 kapali30 iki30 dar30 ek30 "
      "dar26_state ek28_state bag29_state dar29_state ek29_state kapali30_state iki30_state dar30_state ek30_state "
      "examined code30 level reason rule30 facts30 prior_reason head_link plural_control risk lost_multi draft note "
      "review_topic locative_control").split()
SCOPES=("tümü","ana","diğer","etkin","odak","koruma","etkin koruma","sabit koruma","diğer ana",
        "diğer kazanım","önceki açık","gelecek","bulunma","çoğul baş","kaynak izleme","eksik",
        "inceleme","kaynak","risk",*REASONS)


def load_groups():
    main,subsets=cohorts()
    check=index(table(RUN/"celiski_100.tsv"))
    track=index(table(RUN/"risk_17.tsv"))
    risk={a for a,r in track.items() if int(r["risk"])}
    lost={a for a,r in track.items() if int(r["lost_multi"])}
    require(len(check)==100 and len(risk)==len(lost)==9 and len(risk|lost)==17 and
            risk|lost<=main.keys() and not (risk|lost)&subsets["etkin"],"P529 izleme")
    subsets["risk"]=risk|lost
    require(set(subsets)==set(SCOPES[3:]),"Gruplar")
    return main,subsets,check,risk,lost


def summarize(out,checks,tick):
    started=perf_counter()
    goal=read(HERE/"hedefler.json")
    inputs=read(out/"girdiler.json")
    main,subsets,check,risk,lost=load_groups()
    reasons={}
    flags=index(table(RUN/"kaynak_inceleme_14.tsv"))
    panel={r["address"]:r for r in table(STAGES[-1]/"ana_2339.tsv")}
    persons={r["address"] for r in table(STAGES[-1]/"koruma_1834.tsv")}
    adverbs={a for a,r in panel.items() if r["group"]=="zarf"}
    matched={a for a,r in panel.items() if r["selector"]=="match"}
    metrics={(scope,k):Counter() for scope in (*SCOPES,*FOUR) for k in MODES}
    guards={k:Counter() for k in MODES}
    totals=Counter()
    detail,conflicts=[],[]
    ledger=iter(stream(LEDGER))
    tick("P435 kaynak yolları, 7 kayıp, 33 etkin ve 6.713 sabit koruma")
    with (OBS/"izler.jsonl").open(encoding="utf-8-sig") as marks:
        for n,(batch,v) in enumerate(zip(stream(out/"izler.jsonl.gz"),map(json.loads,marks),strict=True),1):
            sid=batch["sid"]
            require(v["sid"]==sid and batch["used"]==[i for i,m in enumerate(v["positions"]) if isinstance(m,list)],sid)
            rows={r["i"]:r for r in batch["records"]}
            require(len(rows)==len(batch["records"]),sid+" tekrar")
            for i,mark in enumerate(v["positions"]):
                a=f"{sid}/{i}"
                ref=next(ledger)
                require(ref["address"]==a and ref["signature"]==v["signature"] and ref["document"]==v["document"],a)
                totals["tokens"]+=1
                if not isinstance(mark,list):
                    continue
                totals["eligible"]+=1
                totals["present" if ref["status"] in PRESENT else "gap" if ref["status"] in GAP else "outside"]+=1
                r=rows.pop(i,None)
                if r is None:
                    require(a not in persons and a not in panel and a not in main and a not in check,a+" boş iz")
                    totals["empty"]+=1
                    continue
                totals["records"]+=1
                require(r["raw"]==ref["raw"] and r["panel"]==(a in panel),a+" yazım")
                code=r["branch"]
                require(bool(code)==(a in main),a+" ana alan")
                scopes=["tümü","ana" if code else "diğer"]
                if code:
                    scopes.append(code)
                    scopes.extend(name for name,addresses in subsets.items() if a in addresses)
                totals["baseline_active"]+=int("rule25" in r)
                totals["prior_examined"]+=int("rule26" in r)
                totals["future"]+=int("rule27" in r)
                totals["revised"]+=int("rule28" in r)
                totals["previous_changes"]+=int(r["ek28"]!=r["ek29"])
                active="rule30" in r
                require(active==("etkin" in scopes),a+" kural alanı")
                if not active:
                    require(all(r[k]==r["ek29"] for k in MODES),a+" dış değişiklik")
                else:
                    totals["examined"]+=1
                values={k:state(r[k],ref) for k in MODES}
                for k in MODES:
                    paths=r[k]
                    c=Counter(n=1)
                    score(c,paths,ref)
                    c.update(transition(r["ek29"],paths,ref))
                    if c["changed"]:
                        c["unscored_change"]=int(values["ek29"]=="ölçülemedi")
                        reason={"kapali30":"Dört kural kapalı","iki30":"İki kural kapalı"}.get(k,r["rule30"]["reason"])
                        reasons.setdefault((code,k,reason),Counter()).update(c)
                    for scope in scopes:
                        metrics[scope,k].update(c)
                    guards_k=guards[k]
                    single=len(paths)==1 and paths!=["!"]
                    if a in persons:
                        guards_k["persons"]+=1
                        guards_k["person_loss"]+=int(single and paths[0] not in r["allowed"])
                    if a in adverbs:
                        guards_k["adverbs"]+=1
                        guards_k["adv_loss"]+=int(paths!=[panel[a]["gold"]])
                    if a in matched:
                        guards_k["matched_panel"]+=1
                        guards_k["panel_risk"]+=int(single and paths[0]!=panel[a]["gold"])
                    if a in risk:
                        guards_k["risk_fixed"]+=int(values[k]=="doğru")
                    if a in lost:
                        guards_k["multi_recovered"]+=int(values[k]=="doğru")
                    if a in risk|lost:
                        guards_k["union_fixed"]+=int(values[k]=="doğru")
                require((a in check)==(values["ek29"]=="çelişki"),a+" çelişki")
                if a in check:
                    prev=check[a]
                    require(prev["raw"]==cell(r["raw"]) and json.loads(prev["ek29"])==r["ek29"],a)
                    conflicts.append(dict(address=a,raw=r["raw"],group=prev["group"],branch=code,
                                          main=int(bool(code)),**{k:pack(r[k]) for k in MODES}))
                if code:
                    b=main[a]
                    group=next(g for g in ("odak","etkin koruma","sabit koruma",
                                             "diğer ana") if g in scopes)
                    # TSV hücrelerinde boş seçici "None", kayıtta JSON null olabilir.
                    for name,value in (("raw",r["raw"]),("branch",code),("selector",ref["selector"]),
                            ("status",ref["status"]),("gold",ref["gold_key"] or ""),("anchor",r["anchor"]),
                            ("context",r["context"])):
                        require(b[name]==cell(value),a+" geçmiş sütun "+name)
                    require(all(json.loads(b[k])==r[k] and b[k+"_state"]==state(r[k],ref)
                                for k in ("dar26","ek28","bag29","dar29","ek29")),a+" P529 temel yol")
                    rule=r.get("rule30",{})
                    facts=r.get("facts30",{})
                    if active:
                        require(rule["code"] in scopes and b["reason"]==REASONS[rule["code"]] and
                                all(len(r[k])==1 and r[k][0] in r["candidates"] for k in MODES)
                                and values["ek29"] in {"doğru","yanlış"} and
                                (values["ek29"]=="doğru")==("etkin koruma" in scopes),a+" adaylar")
                    detail.append(dict(address=a,raw=r["raw"],branch=code,cohort=group,context=r["context"],
                        anchor=r["anchor"],status=ref["status"],selector=ref["selector"],gold=ref["gold_key"] or "",
                        dar26=pack(r["dar26"]),ek28=pack(r["ek28"]),bag29=pack(r["bag29"]),dar29=pack(r["dar29"]),
                        **{k:pack(r[k]) for k in MODES},dar26_state=b["dar26_state"],ek28_state=b["ek28_state"],
                        bag29_state=b["bag29_state"],dar29_state=b["dar29_state"],**{k+"_state":values[k] for k in MODES},
                        examined=int(active),level=rule.get("level",""),reason=rule.get("reason",""),
                        rule30=pack(rule),facts30=pack(facts),head_link=facts.get("link",""),
                        code30=rule.get("code",""),plural_control=int("çoğul baş" in scopes),risk=int(a in risk),
                        lost_multi=int(a in lost),draft=b["draft"],note=b["note"],prior_reason=b["reason"],
                        review_topic=flags.get(a,{}).get("review_topic",""),locative_control=int("bulunma" in scopes)))
            require(not rows,sid+" fazla konum")
            if n%9000==0:
                tick(f"Kaynak denetimi · {n} cümle")
    require(next(ledger,None) is None,"Fazla kaynak")
    for scope in ("tümü","diğer"):
        for k in MODES:
            metrics[scope,k].update(n=totals["empty"],silent=totals["empty"])
    require(index(detail).keys()==main.keys(),"Ana adresler")
    changes=[r for r in detail if r["ek30"]!=r["ek29"]]
    losses=[r for r in changes if r["ek29_state"]=="doğru"]
    totals.update(sentences=n,primary=len(detail),comparison=metrics["diğer","ek29"]["n"],
                  conflicts=len(conflicts),overlap=sum(r["main"] for r in conflicts),
                  risks=len(risk),lost_multi=len(lost),union=len(risk|lost),persons=len(persons),
                  adverbs=len(adverbs),matched_panel=len(matched),changes=len(changes),losses=len(losses))
    for key,group in (("focus","odak"),("protected","koruma"),("prior_open","önceki açık"),
            ("locatives","bulunma"),("other_gains","diğer kazanım"),("flags","kaynak izleme"),
            ("plural","çoğul baş"),("active_protected","etkin koruma"),("fixed_protected","sabit koruma"),
            ("source_review","kaynak"),("disputed","inceleme"),("other_primary","diğer ana"),("unscored","eksik")):
        totals[key]=len(subsets[group])
    for key,value in goal["expected"].items():
        require(totals[key]==value and inputs.get(key,value)==value,"P530 kapsamı "+key)
    previous=read(RUN/"result.json")
    for r in previous["groups"]+previous["branches"]:
        if r["mode"]=="ek29" and r["scope"] in ("tümü","ana","diğer",*FOUR):
            c=metrics[r["scope"],"ek29"]
            require(all(c[f]==r[f] for f in FIELDS[:FIELDS.index("changed")]),"P529 "+r["scope"])
    require(guards["ek29"]==Counter(previous["protection"]["ek29"]) and
            metrics["koruma","ek29"]["single_hit"]==6746 and metrics["odak","ek29"]["wrong_single"]==7
            and metrics["eksik","ek29"]["gap"]==2 and metrics["çoğul baş","ek29"]["single_hit"]==7,"Kayıtlı karşılaştırma")
    groups=[]
    for (scope,k),c in metrics.items():
        require(c["n"]==c["active"]+c["silent"]+c["conflict"] and c["active"]==c["multi"]+c["single"]
                and c["single_hit"]==c["retained"]+c["fixed"]
                and c["retained"]+c["lost"]==metrics[scope,"ek29"]["single_hit"]
                and c["lost"]==c["lost_to_wrong"]+c["lost_to_silent"] and c["new_wrong"]==c["lost_to_wrong"]
                and c["changed"]==sum(c[f] for f in ("fixed","lost","wrong_again","deferred","unscored_change")),
                scope+" "+k)
        groups.append(dict(scope=scope,mode=k,**{f:c[f] for f in FIELDS}))
    summary=[r for r in groups if r["scope"] not in FOUR]
    branches=[r for r in groups if r["scope"] in FOUR]
    export(out/"kosullar.tsv",summary,list(summary[0]))
    export(out/"dallar.tsv",branches,list(branches[0]))
    export(out/"ana_11613.tsv",detail,COLS)
    for name,group in TABLES.items():
        export(out/(name+".tsv"),[r for r in detail if r["address"] in subsets[group]],COLS)
    export(out/"degisimler.tsv",changes,COLS)
    export(out/"kayiplar.tsv",losses,COLS)
    export(out/"celiski_100.tsv",conflicts,list(conflicts[0]))
    fields="changed fixed lost lost_to_wrong lost_to_silent deferred wrong_again unscored_change new_harm".split()
    why=[dict(branch=code,mode=k,reason=reason,**{f:c[f] for f in fields})
         for (code,k,reason),c in sorted(reasons.items())]
    export(out/"gerekceler.tsv",why,["branch","mode","reason",*fields])
    breakdown=[]
    for code,reason in REASONS.items():
        for k in MODES:
            c=metrics[code,k]
            breakdown.append(dict(code=code,prior_reason=reason,mode=k,n=c["n"],
                    previous_correct=metrics[code,"ek29"]["single_hit"],
                    previous_loss=metrics[code,"ek29"]["wrong_single"],
                    fixed=c["fixed"],lost=c["lost"],retained=c["retained"],net=c["fixed"]-c["lost"]))
    export(out/"dort_kural.tsv",breakdown,list(breakdown[0]))
    for k in MODES:
        focus=metrics["odak",k]
        require(focus["fixed"]==sum(metrics[g,k]["fixed"] for g in REASONS)
                and metrics["ana",k]["single_hit"]==6746+focus["fixed"]-metrics["koruma",k]["lost"]
                and metrics["tümü",k]["changed"]==metrics["etkin",k]["changed"]
                and metrics["diğer",k]["changed"]==metrics["sabit koruma",k]["changed"]==0,
                k+" net fark")
    require(metrics["etkin","kapali30"]["changed"]==40 and metrics["odak","kapali30"]["fixed"]==7
            and metrics["etkin koruma","kapali30"]["lost"]==33
            and metrics["etkin","iki30"]["changed"]==metrics["odak","iki30"]["fixed"]==2,
            "P529 kapalı karşılaştırma sayımları")
    protect={k:dict(g) for k,g in guards.items()}
    save(out/"kontroller.json",dict(checks=checks,protection=protect,baseline_equal=True,
                                  controls_equal=True,labels_changed=False,applied=False))
    return dict(phase="P530",source_run=RUN.name,checks=checks,totals=dict(totals),groups=summary,
                branches=branches,protection=protect,reasons=why,breakdown=breakdown,agent_draft=True,applied=False,production_changed=False,
                training_applied=False,calibration_applied=False,model_scored=False,independent_evaluation=False,
                labels_changed=False,sealed_test_used=False,scan_seconds=inputs["seconds"],
                review_seconds=perf_counter()-started)
