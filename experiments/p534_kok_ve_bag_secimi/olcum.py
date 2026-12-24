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
from .bag import MODES, BASE, REFERENCES, NEW
from .hazirla import PARTS
from .dosya import save


FIELDS=("n active single multi conflict silent present hit single_hit wrong_single gap outside "
        "selector corrected harmed changed retained lost fixed deferred lost_to_wrong lost_to_silent unscored_change wrong_again new_wrong new_harm removed_harm").split()
COLS=("address raw branch cohort context anchor status selector gold examined comparison target "
      "difference prior_reason reason level tied blocked rule34 facts34 risk lost_multi draft note "
      "old_review previous_control joint_control").split()
COLS+=list(MODES)+[k+"_state" for k in MODES]
SCOPES=("tümü","ana","diğer",*TABLES.values(),"etkin koruma","sabit koruma","odak eksiği","gelecek")
TARGETS=("geri al","yalnız ortak","diğer açık","odak koruma","odak eksiği")


def load_groups():
    main,subsets=cohorts()
    check=index(table(RUN/"celiski_100.tsv"))
    track=index(table(RUN/"risk_17.tsv"))
    risk={a for a,r in track.items() if int(r["risk"])}
    lost={a for a,r in track.items() if int(r["lost_multi"])}
    require(len(check)==100 and len(risk)==len(lost)==9 and len(risk|lost)==17 and
            risk|lost<=main.keys() and len((risk|lost)&subsets["etkin"])==1,"P533 izleme")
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
    tick("P435 kaynak yolları, 52 eski kayıp, 46 ek eşleşme ve 6.812 koruma")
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
                totals["previous_changes"]+=int(r["ek31"]!=r["ek32"])
                totals["prior_scope"]+=int("rule31" in r)
                active="rule33" in r
                require(active==("etkin" in scopes),a+" kural alanı")
                if not active:
                    require(all(r[k]==r[BASE] for k in MODES),a+" dış değişiklik")
                else:
                    totals["examined"]+=1
                focus="rule34" in r
                require(focus==("odak" in scopes) and focus==bool(r.get("facts33",{}).get("votes")),
                        a+" P533 önerileri")
                if not focus:
                    require(all(r[k]==r[BASE] for k in MODES),a+" odak dışı değişiklik")
                values={k:state(r[k],ref) for k in MODES}
                for k in MODES:
                    paths=r[k]
                    c=Counter(n=1)
                    score(c,paths,ref)
                    c.update(transition(r[BASE],paths,ref))
                    if c["changed"]:
                        c["unscored_change"]=int(values[BASE]=="ölçülemedi")
                        reason=("P532 seçimi" if k=="ek32" else "P533 ortak seçimi" if k=="ek33" else r["rule34"][k]["reason"])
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
                require((a in check)==(values["ek32"]=="çelişki"),a+" çelişki")
                if a in check:
                    prev=check[a]
                    require(prev["raw"]==cell(r["raw"]) and json.loads(prev["ek32"])==r["ek32"],a)
                    conflicts.append(dict(address=a,raw=r["raw"],group=prev["group"],branch=code,
                                          main=int(bool(code)),**{k:pack(r[k]) for k in MODES}))
                if code:
                    b=main[a]
                    target=next((g for g in TARGETS if g in scopes),"")
                    part=next((g for g in PARTS if g in scopes),"")
                    group=target or ("diğer koruma" if "koruma" in scopes else "diğer ana")
                    for name,value in (("raw",r["raw"]),("branch",code),("selector",ref["selector"]),
                            ("status",ref["status"]),("gold",ref["gold_key"] or ""),("anchor",r["anchor"]),
                            ("context",r["context"])):
                        require(b[name]==cell(value),a+" geçmiş sütun "+name)
                    require(all(json.loads(b[k])==r[k] and b[k+"_state"]==values[k] for k in REFERENCES)
                            and bool(target)==bool(part)==focus,a+" P533 temel yol")
                    if active:
                        require(all(len(r[k])==1 and r[k][0] in r["candidates"] for k in MODES)
                                and (values[BASE]=="ölçülemedi")==("aday eksiği" in scopes) and
                                (values[BASE]=="doğru")==("etkin koruma" in scopes),a+" adaylar")
                    rule=r.get("rule34",{})
                    joint=rule.get("ek34",{})
                    detail.append(dict(address=a,raw=r["raw"],branch=code,cohort=group,context=r["context"],
                        anchor=r["anchor"],status=ref["status"],selector=ref["selector"],gold=ref["gold_key"] or "",
                        **{k:pack(r[k]) for k in MODES},**{k+"_state":values[k] for k in MODES},
                        examined=int(active),comparison=part,target=target,difference=b["difference"],
                        prior_reason=b["reason"],reason=joint.get("reason",""),level=joint.get("level",""),
                        tied=int(joint.get("tied",False)),blocked=int(joint.get("blocked",False)),
                        rule34=pack(rule),facts34=pack(r.get("facts34",{})),risk=int(a in risk),
                        lost_multi=int(a in lost),draft=b["draft"],note=b["note"],old_review=int("inceleme" in scopes),
                        previous_control=int("eski koruma" in scopes),joint_control=int("ortak koruma" in scopes)))
            require(not rows,sid+" fazla konum")
            if n%9000==0:
                tick(f"Kaynak denetimi · {n} cümle")
    require(next(ledger,None) is None,"Fazla kaynak")
    for scope in ("tümü","diğer"):
        for k in MODES:
            metrics[scope,k].update(n=totals["empty"],silent=totals["empty"])
    require(index(detail).keys()==main.keys(),"Ana adresler")
    changes=[r for r in detail if r["ek34"]!=r[BASE]]
    losses=[r for r in changes if r[BASE+"_state"]=="doğru"]
    totals.update(sentences=n,primary=len(detail),comparison=metrics["diğer",BASE]["n"],
                  conflicts=len(conflicts),overlap=sum(r["main"] for r in conflicts),
                  risks=len(risk),lost_multi=len(lost),union=len(risk|lost),persons=len(persons),
                  adverbs=len(adverbs),matched_panel=len(matched),changes=len(changes),losses=len(losses))
    for key,group in (("focus","odak"),("protected","koruma"),("title_pair","soru çifti"),
            ("prior_open","önceki açık"),("flagged_before","eski işaret"),("active_gaps","aday eksiği"),
            ("active_protected","etkin koruma"),("fixed_protected","sabit koruma"),
            ("source_review","kaynak"),("disputed","inceleme"),("focus_protected","odak koruma"),
            ("outside_protected","odak dışı koruma"),("recover","geri al"),("extra","yalnız ortak"),
            ("opposite","yalnız ekli"),("other_open","diğer açık"),("focus_gap","odak eksiği"),
            ("agreed",PARTS[0]),("different",PARTS[1]),("ties",PARTS[2]),("neighbors","sağ komşu"),
            ("previous_focus","önceki odak")):
        totals[key]=len(subsets[group])
    for key,value in goal["expected"].items():
        require(totals[key]==value and inputs.get(key,value)==value,"P534 kapsamı "+key)
    previous=read(RUN/"result.json")
    for z in previous["groups"]+previous["branches"]:
        k,group=z["mode"],z["scope"]
        if k in REFERENCES and group in ("tümü","ana","diğer","etkin","önceki açık",*FOUR):
            require(all(metrics[group,k][f]==z[f] for f in FIELDS[:FIELDS.index("changed")]),"P533 "+group+" "+k)
    for k in REFERENCES:
        require(guards[k]==Counter(previous["protection"][k]),"P533 karşılaştırma "+k)
    groups=[]
    for (scope,k),c in metrics.items():
        require(c["n"]==c["active"]+c["silent"]+c["conflict"] and c["active"]==c["multi"]+c["single"]
                and c["single_hit"]==c["retained"]+c["fixed"]
                and c["retained"]+c["lost"]==metrics[scope,BASE]["single_hit"]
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
    remaining=[r for r in detail if r["ek34_state"]=="yanlış" and r["examined"]]
    wins=[r for r in changes if r["ek34_state"]=="doğru"]
    export(out/"acik_kalan.tsv",remaining,COLS)
    export(out/"odak_acik.tsv",[r for r in remaining if r["target"]],COLS)
    export(out/"kazanimlar.tsv",wins,COLS)
    export(out/"geri_alinan.tsv",[r for r in wins if r["target"]=="geri al"],COLS)
    export(out/"ek_eslesmeler.tsv",[r for r in wins if r["target"]=="yalnız ortak"],COLS)
    export(out/"farkli_yanlis.tsv",[r for r in changes if
          r[BASE+"_state"]==r["ek34_state"]=="yanlış"],COLS)
    export(out/"tum_degisimler.tsv",[r for r in detail if any(r[k]!=r[BASE] for k in MODES)],COLS)
    export(out/"degisimler.tsv",changes,COLS)
    export(out/"kayiplar.tsv",losses,COLS)
    export(out/"celiski_100.tsv",conflicts,list(conflicts[0]))
    fields="changed fixed lost lost_to_wrong lost_to_silent deferred wrong_again unscored_change new_harm".split()
    why=[dict(branch=code,mode=k,reason=reason,**{f:c[f] for f in fields})
         for (code,k,reason),c in sorted(reasons.items())]
    export(out/"gerekceler.tsv",why,["branch","mode","reason",*fields])
    breakdown=[]
    for k in MODES:
        c=metrics["ana",k]
        back=metrics["geri al",k]["fixed"]
        extra=metrics["yalnız ortak",k]["fixed"]
        third=metrics["diğer açık",k]["fixed"]
        require(c["fixed"]==back+extra+third and c["retained"]+c["lost"]==6812 and
                c["lost"]==metrics["odak koruma",k]["lost"] and
                metrics["tümü",k]["changed"]==metrics["odak",k]["changed"] and
                all(metrics[g,k]["changed"]==0 for g in ("diğer","odak dışı koruma","gelecek","önceki açık")),
                k+" hedefler")
        breakdown.append(dict(mode=k,recovered=back,extra=extra,other=third,retained=c["retained"],
                lost=c["lost"],wrong_again=c["wrong_again"],unscored_change=c["unscored_change"],
                total=c["single_hit"],net=c["fixed"]-c["lost"],active_open=metrics["etkin",k]["wrong_single"],
                focus_open=metrics["odak",k]["wrong_single"],old_retained=metrics["eski koruma",k]["single_hit"],
                joint_retained=metrics["ortak koruma",k]["single_hit"]))
    export(out/"hedefler.tsv",breakdown,list(breakdown[0]))
    review=dict(active_open=len(remaining),prior_open=len(subsets["önceki açık"]),
                tied=sum(r["tied"] for r in detail),blocked=sum(r["blocked"] for r in detail))
    protect={k:dict(g) for k,g in guards.items()}
    save(out/"kontroller.json",dict(checks=checks,protection=protect,baseline_equal=True,
                                  controls_equal=True,labels_changed=False,applied=False))
    return dict(phase="P534",source_run=RUN.name,checks=checks,totals=dict(totals),groups=summary,
                branches=branches,review=review,protection=protect,reasons=why,breakdown=breakdown,agent_draft=True,applied=False,production_changed=False,
                training_applied=False,calibration_applied=False,model_scored=False,independent_evaluation=False,
                labels_changed=False,sealed_test_used=False,scan_seconds=inputs["seconds"],
                review_seconds=perf_counter()-started)
