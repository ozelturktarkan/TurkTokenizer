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
from .hazirla import PARTS,SIZES,PREV
from .erteleme import evaluate, ADDRESS_COLS
from .kaynak import diagnose,counts
from .dosya import save


FIELDS=("n active single multi conflict silent present hit single_hit wrong_single gap outside "
        "selector corrected harmed changed retained lost fixed deferred lost_to_wrong lost_to_silent unscored_change wrong_again new_wrong new_harm removed_harm").split()
COLS=("address raw branch cohort context anchor status selector gold examined comparison "
      "prior_reason reason level tied rule39 facts39 risk lost_multi draft note old_review prior_review prior_note question review agent_note "
      "signals39 role38 note38 candidate_count offered_count enabled_count offered_hit enabled_hit axis_hit").split()
COLS+=list(MODES)+[k+"_state" for k in MODES]
SCOPES=("tümü","ana","diğer",*TABLES.values())


def conflict_record(a,check,r,values):
    """Sadece güncel koşulları ve iki ortak referansı karşılaştır."""
    require(set(values)==set(MODES) and BASE in values and set(REFERENCES)<=set(values),a+" koşul alanları")
    clash=values[BASE]=="çelişki"
    require((a in check)==clash and all((v=="çelişki")==clash for v in values.values()),
            a+" çelişki")
    if clash:
        prev=check[a]
        require(prev["raw"]==cell(r["raw"]) and
                all(k in prev and json.loads(prev[k])==r[k] for k in REFERENCES),a+" çelişki kaydı")
        return prev
    return None


def load_groups():
    main,subsets=cohorts()
    check=index(table(RUN/"celiski_100.tsv"))
    track=index(table(RUN/"risk_17.tsv"))
    risk={a for a,r in track.items() if int(r["risk"])}
    lost={a for a,r in track.items() if int(r["lost_multi"])}
    require(len(check)==100 and len(risk)==len(lost)==9 and len(risk|lost)==17 and
            risk|lost<=main.keys() and len((risk|lost)&subsets["etkin"])==1,"P538 izleme")
    subsets["risk"]=risk|lost
    require(set(subsets)==set(SCOPES[3:]),"Gruplar")
    return main,subsets,check,risk,lost


def summarize(out,checks,tick):
    started=perf_counter()
    goal=read(HERE/"hedefler.json")
    inputs=read(out/"girdiler.json")
    main,subsets,check,risk,lost=load_groups()
    notes=index(table(PREV/"inceleme_59.tsv"))
    archive=index(table(RUN/"kaynak_kontrol_6.tsv"))
    reasons={}
    panel={r["address"]:r for r in table(STAGES[-1]/"ana_2339.tsv")}
    persons={r["address"] for r in table(STAGES[-1]/"koruma_1834.tsv")}
    adverbs={a for a,r in panel.items() if r["group"]=="zarf"}
    matched={a for a,r in panel.items() if r["selector"]=="match"}
    metrics={(scope,k):Counter() for scope in (*SCOPES,*FOUR) for k in MODES}
    guards={k:Counter() for k in MODES}
    totals=Counter()
    detail,conflicts,diagnostics=[],[],[]
    ledger=iter(stream(LEDGER))
    tick("P435 kaynak yolları, 59 karar, erteleme ve 6.966 koruma")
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
                totals["previous_focus"]+=int("rule34" in r)
                active="rule39" in r
                focus="odak" in scopes
                require(active==("etkin" in scopes)==("rule38" in r),a+" kural alanı")
                part=next((name for name in PARTS if name in scopes),"")
                require(bool(part)==focus,a+" odak")
                if not active:
                    require(all(r[k]==r[BASE] for k in MODES),a+" dış değişiklik")
                else:
                    totals["examined"]+=1
                if focus:
                    diagnostics.append(diagnose(a,r,ref["gold_key"],part,notes))
                values={k:state(r[k],ref) for k in MODES}
                for k in MODES:
                    paths=r[k]
                    c=Counter(n=1)
                    score(c,paths,ref)
                    c.update(transition(r[BASE],paths,ref))
                    if c["changed"]:
                        c["unscored_change"]=int(values[BASE]=="ölçülemedi")
                        reason=("P538 geniş" if k=="genis38" else "P537 ortak" if k=="ek37" else r["rule39"][k]["reason"])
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
                prev=conflict_record(a,check,r,values)
                if prev is not None:
                    conflicts.append(dict(address=a,raw=r["raw"],group=prev["group"],branch=code,
                                          main=int(bool(code)),**{k:pack(r[k]) for k in MODES}))
                if code:
                    b=main[a]
                    group=part or ("koruma" if "koruma" in scopes else "puan dışı" if active else "diğer ana")
                    for name,value in (("raw",r["raw"]),("branch",code),("selector",ref["selector"]),
                            ("status",ref["status"]),("gold",ref["gold_key"] or ""),("anchor",r["anchor"]),
                            ("context",r["context"])):
                        require(b[name]==cell(value),a+" geçmiş sütun "+name)
                    require(all(json.loads(b[k])==r[k] and b[k+"_state"]==values[k] for k in REFERENCES),
                            a+" P538 temel yol")
                    if active:
                        require(all(len(r[k])==1 and r[k][0] in r["candidates"] for k in MODES)
                                and (values[BASE]=="ölçülemedi")==("aday eksiği" in scopes) and
                                (values[BASE]=="doğru")==("etkin koruma" in scopes),a+" adaylar")
                    rule=r.get("rule39",{})
                    joint=rule.get("ek39",{})
                    facts=r.get("facts39",{})
                    opts=facts.get("options",[])
                    offered={v["key"]:v for v in opts}
                    enabled={v["key"] for v in opts if v["level"]>0}
                    key=ref["gold_key"]
                    detail.append(dict(address=a,raw=r["raw"],branch=code,cohort=group,context=r["context"],
                        anchor=r["anchor"],status=ref["status"],selector=ref["selector"],gold=ref["gold_key"] or "",
                        **{k:pack(r[k]) for k in MODES},**{k+"_state":values[k] for k in MODES},
                        examined=int(active),comparison=part,prior_reason=json.loads(b["rule38"]).get(BASE,{}).get("reason",""),reason=joint.get("reason",""),
                        level=joint.get("level",""),tied=int(joint.get("tied",False)),
                        rule39=pack(rule),facts39=pack(facts),risk=int(a in risk),
                        lost_multi=int(a in lost),draft=b["draft"],note=b["note"],old_review=int(a in archive),
                        prior_review=b["prior_review"],prior_note=b["prior_note"],
                        question=b["question"],review=b["review"],agent_note=b["agent_note"],
                        role38=notes[a]["review_role38"] if focus else "",note38=notes[a]["review_note38"] if focus else "",
                        signals39=pack(r["signals39"]),
                        candidate_count=len(r["candidates"]) if active else "",offered_count=len(offered),
                        enabled_count=len(enabled),offered_hit=int(key in offered),enabled_hit=int(key in enabled),
                        axis_hit=offered.get(key,{}).get("axis","")))
            require(not rows,sid+" fazla konum")
            if n%9000==0:
                tick(f"Kaynak denetimi · {n} cümle")
    require(next(ledger,None) is None,"Fazla kaynak")
    for scope in ("tümü","diğer"):
        for k in MODES:
            metrics[scope,k].update(n=totals["empty"],silent=totals["empty"])
    require(index(detail).keys()==main.keys(),"Ana adresler")
    changes=[r for r in detail if r["ek39"]!=r[BASE]]
    losses=[r for r in changes if r[BASE+"_state"]=="doğru"]
    totals.update(sentences=n,primary=len(detail),comparison=metrics["diğer",BASE]["n"],
                  conflicts=len(conflicts),overlap=sum(r["main"] for r in conflicts),
                  risks=len(risk),lost_multi=len(lost),union=len(risk|lost),persons=len(persons),
                  adverbs=len(adverbs),matched_panel=len(matched),changes=len(changes),losses=len(losses))
    for key,group in SIZES.items():
        totals[key]=len(subsets[group])
    for key,value in goal["expected"].items():
        require(totals[key]==value and inputs.get(key,value)==value,"P539 kapsamı "+key)
    previous=read(RUN/"result.json")
    for z in previous["groups"]+previous["branches"]:
        k,group=z["mode"],z["scope"]
        if k in REFERENCES and group in ("tümü","ana","diğer","etkin","önceki açık",*FOUR):
            require(all(metrics[group,k][f]==z[f] for f in FIELDS[:FIELDS.index("changed")]),"P538 "+group+" "+k)
    for k in REFERENCES:
        require(guards[k]==Counter(previous["protection"][k]),"P538 karşılaştırma "+k)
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
    remaining=[r for r in detail if r["ek39_state"]=="yanlış" and r["examined"]]
    wins=[r for r in changes if r["ek39_state"]=="doğru"]
    export(out/"acik_kalan.tsv",remaining,COLS)
    export(out/"odak_acik.tsv",[r for r in remaining if r["comparison"]],COLS)
    export(out/"kazanimlar.tsv",wins,COLS)
    export(out/"odak_disi_degisimler.tsv",[r for r in changes if not r["comparison"]],COLS)
    stages=counts(diagnostics)
    scenarios=evaluate(detail)
    export(out/"erteleme.tsv",scenarios,list(scenarios[0]))
    export(out/"erteleme_adresleri.tsv",[r for r in detail if json.loads(r["signals39"])],ADDRESS_COLS)
    export(out/"tek_uyusmazliklar.tsv",[r for r in detail if r["ek39_state"]=="yanlış"],COLS)
    export(out/"tek_puan_disi.tsv",[r for r in detail if r["ek39_state"]=="ölçülemedi"],COLS)
    export(out/"aday_denetimi_59.tsv",diagnostics,list(diagnostics[0]))
    export(out/"yol_ozeti.tsv",stages,list(stages[0]))
    export(out/"farkli_yanlis.tsv",[r for r in changes if
          r[BASE+"_state"]==r["ek39_state"]=="yanlış"],COLS)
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
        foc=metrics["odak",k]
        require(c["retained"]+c["lost"]==6966 and c["lost"]==metrics["etkin koruma",k]["lost"] and
                c["changed"]==metrics["etkin",k]["changed"]==metrics["tümü",k]["changed"]==foc["changed"] and
                all(metrics[g,k]["changed"]==0 for g in ("diğer","sabit koruma","önceki açık","soru çifti",
                        "kaynak şüphesi","aday eksiği","diğer açık","etkin dış kontrol")),k+" hedefler")
        require(c["fixed"]==metrics[PARTS[1],k]["fixed"]+metrics[PARTS[2],k]["fixed"] and
                c["lost"]==metrics[PARTS[0],k]["lost"]+metrics[PARTS[3],k]["lost"],k+" odak")
        breakdown.append(dict(mode=k,retained=c["retained"],lost=c["lost"],fixed=c["fixed"],
                 total=c["single_hit"],net=c["fixed"]-c["lost"],wrong_again=c["wrong_again"],
                 kept31=metrics[PARTS[0],k]["retained"],recovered=metrics[PARTS[1],k]["fixed"],
                 extra=metrics[PARTS[2],k]["fixed"],kept11=metrics[PARTS[3],k]["retained"],
                 focus_hits=foc["single_hit"],focus_open=foc["wrong_single"],
                 active_open=metrics["etkin",k]["wrong_single"],outside_changed=c["changed"]-foc["changed"],
                 controls_changed=metrics["bağlam kontrolü",k]["changed"],
                 questioned=metrics["yeni kaynak yorumu",k]["single_hit"]))
    export(out/"hedefler.tsv",breakdown,list(breakdown[0]))
    review=dict(active_open=len(remaining),prior_open=len(subsets["önceki açık"]),
                tied=sum(r["tied"] for r in detail),stages=stages,scenarios=scenarios)
    protect={k:dict(g) for k,g in guards.items()}
    save(out/"kontroller.json",dict(checks=checks,protection=protect,baseline_equal=True,
                                  controls_equal=True,labels_changed=False,applied=False))
    return dict(phase="P539",source_run=RUN.name,checks=checks,totals=dict(totals),groups=summary,
                branches=branches,review=review,protection=protect,reasons=why,breakdown=breakdown,agent_draft=True,applied=False,production_changed=False,
                training_applied=False,calibration_applied=False,model_scored=False,independent_evaluation=False,
                bpe_applied=False,gate_changed=False,
                labels_changed=False,sealed_test_used=False,scan_seconds=inputs["seconds"],
                review_seconds=perf_counter()-started)
