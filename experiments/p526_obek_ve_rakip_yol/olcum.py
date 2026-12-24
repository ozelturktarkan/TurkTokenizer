"""Yalnız kapanmış izleri etiketlerle karşılaştır. Eski ve yeni riskleri ayır."""
from collections import Counter
import json
from time import perf_counter
from experiments.p511_bulunma_iyelik.izler import stream
from experiments.p511_bulunma_iyelik.olcum import export, cell
from experiments.p520_yinelemeli_denetim.olcum import PRESENT, GAP, score
from experiments.p521_dort_dal_uyumu.olcum import state, transition, pack
from experiments.p521_dort_dal_uyumu.bag import FOUR
from .hazirla import HERE, RUN, STAGES, LEDGER, OBS, cohorts, index, read, table, require
from .bag import MODES
from .dosya import save

FIELDS=("n active single multi conflict silent present hit single_hit wrong_single gap outside "
        "selector corrected harmed changed retained lost fixed deferred lost_to_wrong lost_to_silent unscored_change wrong_again new_wrong new_harm removed_harm").split()
COLS=("address raw branch cohort context anchor status selector gold ortak dar25 ek25 dar26 ek26 "
      "ortak_state ek25_state dar26_state ek26_state examined level reason rule26 facts26 "
      "risk lost_multi draft note prior_reason").split()
SCOPES=("tümü","ana","diğer","etkin","odak","kayıp","farklı yanlış","eksik","koruma","etkin koruma",
        "sabit koruma","değişmeyen","inceleme","diğer ana","risk","kaynak")
TABLES={"odak_56":"odak","koruma_6586":"koruma","aday_eksigi_5":"eksik","etiket_8":"inceleme",
        "etkin_644":"etkin","kaynak_9":"kaynak","risk_17":"risk"}


def load_groups():
    main,subsets=cohorts()
    check=index(table(RUN/"celiski_100.tsv"))
    track=index(table(RUN/"risk_17.tsv"))
    risk={a for a,r in track.items() if int(r["risk"])}
    lost={a for a,r in track.items() if int(r["lost_multi"])}
    require(len(check)==100 and len(risk)==len(lost)==9 and len(risk|lost)==17 and
            risk|lost<=main.keys() and not (risk|lost)&subsets["etkin"],"P525 izleme")
    subsets["risk"]=risk|lost
    require(set(subsets)==set(SCOPES[3:]),"Gruplar")
    return main,subsets,check,risk,lost


def summarize(out,checks,tick):
    started=perf_counter()
    goal=read(HERE/"hedefler.json")
    inputs=read(out/"girdiler.json")
    main,subsets,check,risk,lost=load_groups()
    reasons={}
    panel={r["address"]:r for r in table(STAGES[-1]/"ana_2339.tsv")}
    persons={r["address"] for r in table(STAGES[-1]/"koruma_1834.tsv")}
    adverbs={a for a,r in panel.items() if r["group"]=="zarf"}
    matched={a for a,r in panel.items() if r["selector"]=="match"}
    metrics={(scope,k):Counter() for scope in (*SCOPES,*FOUR) for k in MODES}
    guards={k:Counter() for k in MODES}
    totals=Counter()
    detail,conflicts=[],[]
    ledger=iter(stream(LEDGER))
    tick("P435 kaynak yolları, 56 karar, beş aday eksikliği ve 6.586 koruma")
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
                active="rule26" in r
                require(active==("etkin" in scopes),a+" kural alanı")
                if not active:
                    require(all(r[k]==r["ek25"] for k in MODES),a+" dış değişiklik")
                else:
                    totals["examined"]+=1
                values={k:state(r[k],ref) for k in MODES}
                for k in MODES:
                    paths=r[k]
                    c=Counter(n=1)
                    score(c,paths,ref)
                    c.update(transition(r["ek25"],paths,ref))
                    if c["changed"]:
                        c["unscored_change"]=int(values["ek25"]=="ölçülemedi")
                        reason=r["rule26"]["reason"]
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
                require((a in check)==(values["ek25"]=="çelişki"),a+" çelişki")
                if a in check:
                    prev=check[a]
                    require(prev["raw"]==cell(r["raw"]) and json.loads(prev["ek25"])==r["ek25"],a)
                    conflicts.append(dict(address=a,raw=r["raw"],group=prev["group"],branch=code,
                                          main=int(bool(code)),**{k:pack(r[k]) for k in MODES}))
                if code:
                    b=main[a]
                    group=next(g for g in ("kayıp","farklı yanlış","eksik","etkin koruma","sabit koruma",
                                             "değişmeyen","inceleme","diğer ana") if g in scopes)
                    # TSV hücrelerinde boş seçici "None", kayıtta JSON null olabilir.
                    for name,value in (("raw",r["raw"]),("branch",code),("selector",ref["selector"]),
                            ("status",ref["status"]),("gold",ref["gold_key"] or ""),("anchor",r["anchor"]),
                            ("context",r["context"])):
                        require(b[name]==cell(value),a+" geçmiş sütun "+name)
                    require(all(json.loads(b[k])==r[k] for k in ("ortak","dar25","ek25"))
                            and b["ek25_state"]==values["ek25"]
                            and b["ortak_state"]==state(r["ortak"],ref),a+" P525 temel yol")
                    if active:
                        require(all(len(r[k])==1 and r[k][0] in r["candidates"] for k in MODES)
                                and (values["ek25"]=="ölçülemedi")==("eksik" in scopes),a+" adaylar")
                    rule=r.get("rule26",{})
                    detail.append(dict(address=a,raw=r["raw"],branch=code,cohort=group,context=r["context"],
                        anchor=r["anchor"],status=ref["status"],selector=ref["selector"],gold=ref["gold_key"] or "",
                        ortak=pack(r["ortak"]),dar25=pack(r["dar25"]),ortak_state=b["ortak_state"],
                        **{k:pack(r[k]) for k in MODES},**{k+"_state":values[k] for k in MODES},
                        examined=int(active),level=rule.get("level",""),reason=rule.get("reason",""),
                        rule26=pack(rule),facts26=pack(r.get("facts26",{})),risk=int(a in risk),lost_multi=int(a in lost),
                        draft=b["draft"],note=b["note"],prior_reason=b["reason"]))
            require(not rows,sid+" fazla konum")
            if n%9000==0:
                tick(f"Kaynak denetimi · {n} cümle")
    require(next(ledger,None) is None,"Fazla kaynak")
    for scope in ("tümü","diğer"):
        for k in MODES:
            metrics[scope,k].update(n=totals["empty"],silent=totals["empty"])
    require(index(detail).keys()==main.keys(),"Ana adresler")
    changes=[r for r in detail if r["ek26"]!=r["ek25"]]
    losses=[r for r in changes if r["ek25_state"]=="doğru"]
    totals.update(sentences=n,primary=len(detail),comparison=metrics["diğer","ek25"]["n"],
                  conflicts=len(conflicts),overlap=sum(r["main"] for r in conflicts),
                  risks=len(risk),lost_multi=len(lost),union=len(risk|lost),persons=len(persons),
                  adverbs=len(adverbs),matched_panel=len(matched),changes=len(changes),losses=len(losses))
    for key,group in (("focus","odak"),("protected","koruma"),("prior_lost","kayıp"),
            ("prior_wrong","farklı yanlış"),("active_protected","etkin koruma"),("fixed_protected","sabit koruma"),
            ("source_review","kaynak"),("unchanged","değişmeyen"),("disputed","inceleme"),
            ("other_primary","diğer ana"),("unscored","eksik")):
        totals[key]=len(subsets[group])
    for key,value in goal["expected"].items():
        require(totals[key]==value and inputs.get(key,value)==value,"P526 kapsamı "+key)
    previous=read(RUN/"result.json")
    for r in previous["groups"]+previous["branches"]:
        if r["mode"]=="ek25" and r["scope"] in ("tümü","ana","diğer",*FOUR):
            c=metrics[r["scope"],"ek25"]
            require(all(c[f]==r[f] for f in FIELDS[:FIELDS.index("changed")]),"P525 "+r["scope"])
    require(guards["ek25"]==Counter(previous["protection"]["ek25"]) and
            metrics["koruma","ek25"]["single_hit"]==6586 and metrics["odak","ek25"]["wrong_single"]==56
            and metrics["eksik","ek25"]["gap"]==5,"Kayıtlı karşılaştırma")
    groups=[]
    for (scope,k),c in metrics.items():
        require(c["n"]==c["active"]+c["silent"]+c["conflict"] and c["active"]==c["multi"]+c["single"]
                and c["single_hit"]==c["retained"]+c["fixed"]
                and c["retained"]+c["lost"]==metrics[scope,"ek25"]["single_hit"]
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
    protect={k:dict(g) for k,g in guards.items()}
    save(out/"kontroller.json",dict(checks=checks,protection=protect,baseline_equal=True,
                                  controls_equal=True,labels_changed=False,applied=False))
    return dict(phase="P526",source_run=RUN.name,checks=checks,totals=dict(totals),groups=summary,
                branches=branches,protection=protect,reasons=why,agent_draft=True,applied=False,production_changed=False,
                training_applied=False,calibration_applied=False,model_scored=False,independent_evaluation=False,
                labels_changed=False,sealed_test_used=False,scan_seconds=inputs["seconds"],
                review_seconds=perf_counter()-started)
