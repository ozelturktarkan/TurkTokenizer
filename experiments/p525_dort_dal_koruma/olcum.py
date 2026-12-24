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
COLS=("address raw branch cohort context anchor status selector gold E dar ortak genis dar25 ek25 "
      "ortak_state genis_state dar25_state ek25_state examined wide_reason level reason rule25 facts25 "
      "risk lost_multi draft note").split()
SCOPES=("tümü","ana","diğer","odak","koruma","inceleme","önceki","önceki odak","etkin koruma",
        "sabit koruma","diğer ana","ölçülemeyen","geniş kazanım","geniş kayıp","geniş erteleme",
        "eski koruma","eski kayıp","hassas","yapı kazanımı","risk","kaynak")
TABLES={"odak_1580":"odak","koruma_6044":"koruma","etiket_8":"inceleme","onceki_14":"önceki odak",
        "risk_17":"risk","genis_366":"geniş kazanım"}


def load_groups():
    main,focus,keep,prior,disputed=cohorts()
    active=keep-prior.keys()
    check=index(table(RUN/"celiski_100.tsv"))
    track=index(table(RUN/"risk_17.tsv"))
    risk={a for a,r in track.items() if int(r["risk"])}
    lost={a for a,r in track.items() if int(r["lost_multi"])}
    watch=set(index(table(RUN/"kaynak_incelemesi_26.tsv")))
    require(len(check)==100 and len(risk)==len(lost)==9 and len(risk|lost)==17 and
            risk|lost<=prior.keys() and watch<=prior.keys(),"P524 izleme")
    subsets={"odak":set(focus),"koruma":keep,"inceleme":set(disputed),"önceki":set(prior),
          "önceki odak":{a for a,r in prior.items() if r["cohort"]!="koruma"},
          "etkin koruma":active,"sabit koruma":keep&prior.keys(),"risk":risk|lost,"kaynak":watch,
          "diğer ana":main.keys()-keep-focus.keys()-disputed.keys(),
          "ölçülemeyen":{a for a,r in main.items() if r["E"]==r["dar"] and r["E_state"]=="ölçülemedi"},
          "geniş kazanım":{a for a,r in focus.items() if r["genis_state"]=="doğru"},
          "geniş erteleme":{a for a,r in focus.items() if r["genis_state"]=="sessiz"},
          "geniş kayıp":{a for a in active if main[a]["genis_state"]!="doğru"},
          "eski koruma":{a for a,r in prior.items() if r["old_cohort"]=="koruma"},
          "eski kayıp":{a for a,r in prior.items() if r["former"]=="1"},
          "hassas":{a for a,r in prior.items() if r["sensitive"]=="1"},
          "yapı kazanımı":{a for a,r in prior.items() if r["gained"]=="1"}}
    require(set(subsets)==set(SCOPES[3:]),"Gruplar")
    return main,prior,subsets,check,risk,lost


def summarize(out,checks,tick):
    started=perf_counter()
    goal=read(HERE/"hedefler.json")
    inputs=read(out/"girdiler.json")
    main,prior,subsets,check,risk,lost=load_groups()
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
    tick("P435 kaynak yolları, 1.580 uyuşmazlık ve 6.044 koruma")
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
                require(bool(code)==(a in main) and (a in prior)==(r["dar"]!=r["E"]),a+" ana alan")
                scopes=["tümü","ana" if code else "diğer"]
                if code:
                    scopes.append(code)
                    scopes.extend(name for name,addresses in subsets.items() if a in addresses)
                active="rule25" in r
                require(active==any(k in scopes for k in ("odak","etkin koruma","ölçülemeyen")),a+" kural alanı")
                if not active:
                    require(all(r[k]==r["ortak"] for k in MODES),a+" dış değişiklik")
                else:
                    totals["examined"]+=1
                values={k:state(r[k],ref) for k in MODES}
                for k in MODES:
                    paths=r[k]
                    c=Counter(n=1)
                    score(c,paths,ref)
                    c.update(transition(r["ortak"],paths,ref))
                    if c["changed"]:
                        c["unscored_change"]=int(values["ortak"]=="ölçülemedi")
                        reason=r["wide_reason"] if k=="genis" else r["rule25"]["reason"]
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
                require((a in check)==(values["ortak"]=="çelişki"),a+" çelişki")
                if a in check:
                    prev=check[a]
                    require(prev["raw"]==cell(r["raw"]) and json.loads(prev["ortak"])==r["ortak"],a)
                    conflicts.append(dict(address=a,raw=r["raw"],group=prev["group"],branch=code,
                                          main=int(bool(code)),**{k:pack(r[k]) for k in MODES}))
                if code:
                    b=main[a]
                    prev=prior.get(a,{})
                    group=next(g for g in ("odak","koruma","inceleme","diğer ana") if g in scopes)
                    # TSV hücrelerinde boş seçici "None", kayıtta JSON null olabilir.
                    for name,value in (("raw",r["raw"]),("branch",code),("selector",ref["selector"]),
                            ("status",ref["status"]),("gold",ref["gold_key"] or ""),("anchor",r["anchor"]),
                            ("context",r["context"])):
                        require(b[name]==cell(value),a+" geçmiş sütun "+name)
                    require(json.loads(b["E"])==r["E"] and json.loads(b["dar"])==r["dar"] and
                            json.loads(prev["ortak"] if prev else b["E"])==r["ortak"] and
                            (prev or b)["ortak_state" if prev else "E_state"]==values["ortak"],a+" temel yol")
                    if active:
                        require(json.loads(b["genis"])==r["genis"] and b["genis_state"]==values["genis"]
                                and all(set(r[k])<=set(r["candidates"]) for k in MODES),a+" adaylar")
                    rule=r.get("rule25",{})
                    detail.append(dict(address=a,raw=r["raw"],branch=code,cohort=group,context=r["context"],
                        anchor=r["anchor"],status=ref["status"],selector=ref["selector"],gold=ref["gold_key"] or "",
                        E=pack(r["E"]),dar=pack(r["dar"]),**{k:pack(r[k]) for k in MODES},
                        **{k+"_state":values[k] for k in MODES},examined=int(active),wide_reason=r.get("wide_reason",""),
                        level=rule.get("level",""),reason=rule.get("reason",""),rule25=pack(rule),
                        facts25=pack(r.get("facts25",{})),risk=int(a in risk),lost_multi=int(a in lost),
                        draft=prev.get("draft",""),note=prev.get("note","")))
            require(not rows,sid+" fazla konum")
            if n%9000==0:
                tick(f"Kaynak denetimi · {n} cümle")
    require(next(ledger,None) is None,"Fazla kaynak")
    for scope in ("tümü","diğer"):
        for k in MODES:
            metrics[scope,k].update(n=totals["empty"],silent=totals["empty"])
    require(index(detail).keys()==main.keys(),"Ana adresler")
    changes=[r for r in detail if r["ek25"]!=r["ortak"]]
    losses=[r for r in changes if r["ortak_state"]=="doğru"]
    totals.update(sentences=n,primary=len(detail),comparison=metrics["diğer","ortak"]["n"],
                  conflicts=len(conflicts),overlap=sum(r["main"] for r in conflicts),
                  risks=len(risk),lost_multi=len(lost),union=len(risk|lost),persons=len(persons),
                  adverbs=len(adverbs),matched_panel=len(matched),changes=len(changes),losses=len(losses))
    for key,group in (("focus","odak"),("protected","koruma"),("prior","önceki"),("disputed","inceleme"),
            ("previous_keep","eski koruma"),("former","eski kayıp"),("sensitive","hassas"),
            ("gained","yapı kazanımı"),("source_review","kaynak"),("prior_focus","önceki odak"),
            ("active_protected","etkin koruma"),("fixed_protected","sabit koruma"),
            ("other_primary","diğer ana"),("unscored","ölçülemeyen"),("wide_fixed","geniş kazanım"),
            ("wide_lost","geniş kayıp"),("wide_deferred","geniş erteleme")):
        totals[key]=len(subsets[group])
    for key,value in goal["expected"].items():
        require(totals[key]==value and inputs.get(key,value)==value,"P525 kapsamı "+key)
    previous=read(RUN/"result.json")
    for r in previous["groups"]:
        if r["mode"]=="ortak" and r["scope"] in ("tümü","ana","diğer"):
            c=metrics[r["scope"],"ortak"]
            require(all(c[f]==r[f] for f in FIELDS[:FIELDS.index("changed")]),"P524 "+r["scope"])
    require(guards["ortak"]==Counter(previous["protection"]["ortak"]) and
            metrics["koruma","ortak"]["single_hit"]==6044 and metrics["odak","ortak"]["wrong_single"]==1580
            and metrics["odak","genis"]["fixed"]==366 and metrics["odak","genis"]["deferred"]==224
            and metrics["koruma","genis"]["lost_to_wrong"]==147 and
            metrics["koruma","genis"]["lost_to_silent"]==169,"Kayıtlı karşılaştırma")
    groups=[]
    for (scope,k),c in metrics.items():
        require(c["n"]==c["active"]+c["silent"]+c["conflict"] and c["active"]==c["multi"]+c["single"]
                and c["single_hit"]==c["retained"]+c["fixed"]
                and c["retained"]+c["lost"]==metrics[scope,"ortak"]["single_hit"]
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
    return dict(phase="P525",source_run=RUN.name,checks=checks,totals=dict(totals),groups=summary,
                branches=branches,protection=protect,reasons=why,agent_draft=True,applied=False,production_changed=False,
                training_applied=False,calibration_applied=False,model_scored=False,independent_evaluation=False,
                labels_changed=False,sealed_test_used=False,scan_seconds=inputs["seconds"],
                review_seconds=perf_counter()-started)
