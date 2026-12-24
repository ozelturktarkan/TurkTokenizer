"""Yalnız kapanmış izleri etiketlerle karşılaştır. Eski ve yeni riskleri ayır."""
from collections import Counter
import json
from time import perf_counter
from experiments.p511_bulunma_iyelik.izler import stream
from experiments.p511_bulunma_iyelik.olcum import export, cell
from experiments.p520_yinelemeli_denetim.olcum import PRESENT, GAP, score
from experiments.p521_dort_dal_uyumu.olcum import state, transition, pack
from experiments.p521_dort_dal_uyumu.bag import FOUR
from .hazirla import HERE, RUN, PREV, STAGES, LEDGER, OBS, cohorts, index, read, table, require
from .bag import MODES
from .dosya import save

FIELDS=("n active single multi conflict silent present hit single_hit wrong_single gap outside "
        "selector corrected harmed changed retained lost fixed deferred lost_to_wrong lost_to_silent unscored_change wrong_again new_wrong new_harm removed_harm").split()
COLS=("address raw branch cohort context anchor status selector gold dar26 dar27 ek27 dar28 ek28 "
      "dar26_state ek27_state dar28_state ek28_state examined level reason rule28 facts28 rivals27 "
      "chosen_family in_candidates in_rivals permitted plural_control risk lost_multi draft note prior_reason "
      "review_topic question_person agreement").split()
SCOPES=("tümü","ana","diğer","etkin","odak","çekimli","adlaşmış","farklı kök","çoğul","eski kayıp",
        "çoğul koruma","eksik","koruma","etkin koruma","sabit koruma","inceleme","kaynak",
        "önceki eksik","kalan","diğer eski","diğer ana","risk","kayıp","farklı yanlış","kaynak izleme","sabit hedef","gelecek")
TABLES={"odak_38":"odak","koruma_6661":"koruma","cogul_bas_14":"çoğul","etiket_8":"inceleme",
        "etkin_117":"etkin","kok_eksigi_2":"eksik","kaynak_9":"kaynak","risk_17":"risk",
        "kaynak_inceleme_14":"kaynak izleme","sabit_433":"sabit hedef"}
SOURCES=("çekimli","adlaşmış","farklı kök")


def load_groups():
    main,subsets=cohorts()
    check=index(table(RUN/"celiski_100.tsv"))
    track=index(table(RUN/"risk_17.tsv"))
    risk={a for a,r in track.items() if int(r["risk"])}
    lost={a for a,r in track.items() if int(r["lost_multi"])}
    require(len(check)==100 and len(risk)==len(lost)==9 and len(risk|lost)==17 and
            risk|lost<=main.keys() and not (risk|lost)&subsets["etkin"],"P527 izleme")
    subsets["risk"]=risk|lost
    require(set(subsets)==set(SCOPES[3:]),"Gruplar")
    return main,subsets,check,risk,lost


def summarize(out,checks,tick):
    started=perf_counter()
    goal=read(HERE/"hedefler.json")
    inputs=read(out/"girdiler.json")
    main,subsets,check,risk,lost=load_groups()
    reasons={}
    flags=index(table(PREV/"kaynak_incelemesi.tsv"))
    panel={r["address"]:r for r in table(STAGES[-1]/"ana_2339.tsv")}
    persons={r["address"] for r in table(STAGES[-1]/"koruma_1834.tsv")}
    adverbs={a for a,r in panel.items() if r["group"]=="zarf"}
    matched={a for a,r in panel.items() if r["selector"]=="match"}
    metrics={(scope,k):Counter() for scope in (*SCOPES,*FOUR) for k in MODES}
    guards={k:Counter() for k in MODES}
    totals=Counter()
    detail,conflicts=[],[]
    ledger=iter(stream(LEDGER))
    tick("P435 kaynak yolları, 38 odak, 79 etkin ve 6.582 sabit koruma")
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
                active="rule28" in r
                require(active==("etkin" in scopes),a+" kural alanı")
                if not active:
                    require(all(r[k]==r["ek27"] for k in MODES),a+" dış değişiklik")
                else:
                    totals["examined"]+=1
                values={k:state(r[k],ref) for k in MODES}
                for k in MODES:
                    paths=r[k]
                    c=Counter(n=1)
                    score(c,paths,ref)
                    c.update(transition(r["ek27"],paths,ref))
                    if c["changed"]:
                        c["unscored_change"]=int(values["ek27"]=="ölçülemedi")
                        reason=r["rule28"]["reason"]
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
                require((a in check)==(values["ek27"]=="çelişki"),a+" çelişki")
                if a in check:
                    prev=check[a]
                    require(prev["raw"]==cell(r["raw"]) and json.loads(prev["ek27"])==r["ek27"],a)
                    conflicts.append(dict(address=a,raw=r["raw"],group=prev["group"],branch=code,
                                          main=int(bool(code)),**{k:pack(r[k]) for k in MODES}))
                if code:
                    b=main[a]
                    group=next(g for g in ("kayıp","farklı yanlış","etkin koruma","sabit koruma",
                                             "diğer ana") if g in scopes)
                    origin=next((g for g in SOURCES if g in scopes),"")
                    # TSV hücrelerinde boş seçici "None", kayıtta JSON null olabilir.
                    for name,value in (("raw",r["raw"]),("branch",code),("selector",ref["selector"]),
                            ("status",ref["status"]),("gold",ref["gold_key"] or ""),("anchor",r["anchor"]),
                            ("context",r["context"])):
                        require(b[name]==cell(value),a+" geçmiş sütun "+name)
                    require(all(json.loads(b[k])==r[k] and b[k+"_state"]==state(r[k],ref)
                                for k in ("dar26","dar27","ek27")),a+" P527 temel yol")
                    rule=r.get("rule28",{})
                    facts=r.get("facts28",{})
                    rivals=r.get("rivals27",{})
                    present=available=permitted=""
                    if active:
                        pool=set(r["dar26"]).union(*rivals.values())
                        require(all(len(r[k])==1 and r[k][0] in pool for k in MODES)
                                and pool<=set(r["candidates"]) and values["ek27"] in {"doğru","yanlış"},
                                a+" adaylar")
                        gold=ref["gold_key"]
                        present=int(gold in r["candidates"])
                        available=int(gold in pool)
                        permitted=int(available and (not r["allowed"] or gold in r["allowed"]))
                        require(all(values[k]!="doğru" or permitted for k in MODES) and
                                (not origin or origin==rule["family"]),a+" rakip kaynağı")
                    detail.append(dict(address=a,raw=r["raw"],branch=code,cohort=group,context=r["context"],
                        anchor=r["anchor"],status=ref["status"],selector=ref["selector"],gold=ref["gold_key"] or "",
                        dar26=pack(r["dar26"]),dar27=pack(r["dar27"]),**{k:pack(r[k]) for k in MODES},
                        dar26_state=b["dar26_state"],**{k+"_state":values[k] for k in MODES},
                        examined=int(active),level=rule.get("level",""),reason=rule.get("reason",""),
                        rule28=pack(rule),facts28=pack(facts),rivals27=pack(rivals),
                        chosen_family=rule.get("family",""),in_candidates=present,in_rivals=available,
                        permitted=permitted,plural_control=int("çoğul" in scopes),risk=int(a in risk),
                        lost_multi=int(a in lost),draft=b["draft"],note=b["note"],prior_reason=b["reason"],
                        review_topic=flags.get(a,{}).get("review_topic",""),
                        question_person=pack(facts.get("question_person",[])),agreement=facts.get("agreement","")))
            require(not rows,sid+" fazla konum")
            if n%9000==0:
                tick(f"Kaynak denetimi · {n} cümle")
    require(next(ledger,None) is None,"Fazla kaynak")
    for scope in ("tümü","diğer"):
        for k in MODES:
            metrics[scope,k].update(n=totals["empty"],silent=totals["empty"])
    require(index(detail).keys()==main.keys(),"Ana adresler")
    changes=[r for r in detail if r["ek28"]!=r["ek27"]]
    losses=[r for r in changes if r["ek27_state"]=="doğru"]
    totals.update(sentences=n,primary=len(detail),comparison=metrics["diğer","ek27"]["n"],
                  conflicts=len(conflicts),overlap=sum(r["main"] for r in conflicts),
                  risks=len(risk),lost_multi=len(lost),union=len(risk|lost),persons=len(persons),
                  adverbs=len(adverbs),matched_panel=len(matched),changes=len(changes),losses=len(losses))
    for key,group in (("focus","odak"),("old_losses","kayıp"),("wrong_moves","farklı yanlış"),
            ("flags","kaynak izleme"),("frozen","sabit hedef"),("protected","koruma"),("prior_lost","eski kayıp"),
            ("finite","çekimli"),("nominal","adlaşmış"),("other_root","farklı kök"),
            ("plural","çoğul"),("plural_kept","çoğul koruma"),("prior_gaps","önceki eksik"),
            ("active_protected","etkin koruma"),("fixed_protected","sabit koruma"),
            ("source_review","kaynak"),("unchanged","diğer eski"),("disputed","inceleme"),
            ("other_primary","diğer ana"),("unscored","eksik"),("remaining","kalan")):
        totals[key]=len(subsets[group])
    for key,value in goal["expected"].items():
        require(totals[key]==value and inputs.get(key,value)==value,"P528 kapsamı "+key)
    previous=read(RUN/"result.json")
    for r in previous["groups"]+previous["branches"]:
        if r["mode"]=="ek27" and r["scope"] in ("tümü","ana","diğer",*FOUR):
            c=metrics[r["scope"],"ek27"]
            require(all(c[f]==r[f] for f in FIELDS[:FIELDS.index("changed")]),"P527 "+r["scope"])
    require(guards["ek27"]==Counter(previous["protection"]["ek27"]) and
            metrics["koruma","ek27"]["single_hit"]==6661 and metrics["odak","ek27"]["wrong_single"]==38
            and metrics["eksik","ek27"]["gap"]==2 and metrics["çoğul","ek27"]["single_hit"]==7,"Kayıtlı karşılaştırma")
    groups=[]
    for (scope,k),c in metrics.items():
        require(c["n"]==c["active"]+c["silent"]+c["conflict"] and c["active"]==c["multi"]+c["single"]
                and c["single_hit"]==c["retained"]+c["fixed"]
                and c["retained"]+c["lost"]==metrics[scope,"ek27"]["single_hit"]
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
    coverage=[]
    for source in SOURCES:
        items=[r for r in detail if r["chosen_family"]==source and r["address"] in subsets["odak"]]
        require(len(items)==len(subsets[source]),source)
        coverage.append(dict(chosen_family=source,n=len(items),
            **{key:sum(r[key] for r in items) for key in ("in_candidates","in_rivals","permitted")},
            **{k:metrics[source,k]["fixed"] for k in MODES[1:]}))
    export(out/"rakipler.tsv",coverage,list(coverage[0]))
    for k in MODES:
        focus=metrics["odak",k]
        require(focus["fixed"]==metrics["kayıp",k]["fixed"]+metrics["farklı yanlış",k]["fixed"]
                and metrics["ana",k]["single_hit"]==6661+focus["fixed"]-metrics["koruma",k]["lost"]
                and metrics["tümü",k]["changed"]==metrics["etkin",k]["changed"]
                and metrics["diğer",k]["changed"]==metrics["sabit koruma",k]["changed"]==0,
                k+" net fark")
    protect={k:dict(g) for k,g in guards.items()}
    save(out/"kontroller.json",dict(checks=checks,protection=protect,baseline_equal=True,
                                  controls_equal=True,labels_changed=False,applied=False))
    return dict(phase="P528",source_run=RUN.name,checks=checks,totals=dict(totals),groups=summary,
                branches=branches,protection=protect,reasons=why,coverage=coverage,agent_draft=True,applied=False,production_changed=False,
                training_applied=False,calibration_applied=False,model_scored=False,independent_evaluation=False,
                labels_changed=False,sealed_test_used=False,scan_seconds=inputs["seconds"],
                review_seconds=perf_counter()-started)
