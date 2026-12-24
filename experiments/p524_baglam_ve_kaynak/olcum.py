"""Yalnız kapanmış izleri etiketlerle karşılaştır. Eski ve yeni riskleri ayır."""
from collections import Counter
import json
from time import perf_counter
from experiments.p511_bulunma_iyelik.izler import stream
from experiments.p511_bulunma_iyelik.olcum import cell, export
from experiments.p520_yinelemeli_denetim.olcum import PRESENT, GAP, score
from experiments.p521_dort_dal_uyumu.olcum import state, transition, pack
from experiments.p521_dort_dal_uyumu.bag import FOUR
from .hazirla import HERE, RUN, PREV, STAGES, LEDGER, OBS, cohorts, index, read, table, require
from .bag import MODES
from .dosya import save

FIELDS=("n active single multi conflict silent present hit single_hit wrong_single gap outside "
        "selector corrected harmed changed retained lost fixed wrong_again new_wrong new_harm removed_harm").split()
COLS=("address raw branch cohort context previous former sensitive gained old_cohort selector "
      "gold draft disputed note E dar yapi kanit ek ortak kanit_state ek_state ortak_state "
      "kanit_review ek_review ortak_review risk lost_multi rule cues").split()
SCOPES=("tümü","ana","değişen","odak","koruma","sabit","diğer","açık","tarihi","iyelik","sıfat",
        "inceleme","uyumlu kaynak","eski koruma","eski kayıp","hassas","yapı kazanımı","ilk kayıp")


def load_groups():
    old,cards,unresolved,dates,keep=cohorts()
    disputed={a for a,x in cards.items() if x["aday_anahtarı"]!=old[a]["gold"]}
    subsets={"değişen":set(old),"odak":set(cards),"koruma":keep,"açık":unresolved,"tarihi":dates,
             "iyelik":dates-disputed,"sıfat":dates&disputed,"inceleme":disputed,
             "uyumlu kaynak":cards.keys()-disputed,
             "eski koruma":{a for a,r in old.items() if r["cohort"]=="koruma"},
             "eski kayıp":{a for a,r in old.items() if r["former"]=="1"},
             "hassas":{a for a,r in old.items() if r["sensitive"]=="1"},
             "yapı kazanımı":{a for a,r in old.items() if r["gained"]=="1"}}
    subsets["ilk kayıp"]=unresolved&subsets["eski koruma"]
    subsets.update({code:{a for a,r in old.items() if r["branch"]==code} for code in FOUR})
    check=index(table(RUN/"celiski_100.tsv"))
    track=index(table(RUN/"risk_17.tsv"))
    risk={a for a,r in track.items() if int(r["risk"])}
    lost={a for a,r in track.items() if int(r["lost_multi"])}
    watch=set(index(table(RUN/"kaynak_incelemesi.tsv")))
    require(len(check)==100 and len(risk)==len(lost)==9 and len(risk|lost)==17 and
            risk|lost<=old.keys() and watch<=old.keys(),"P523 izleme")
    return old,cards,subsets,check,risk,lost,watch


def compare(key,gold,draft):
    """İkinci sütun bir ajan taslağıdır. Kaynak puanını değiştirmez."""
    if not draft:
        return ""
    if key==gold==draft:
        return "ikisi"
    if key==gold:
        return "yalnız kaynak"
    if key==draft:
        return "yalnız taslak"
    return "diğer"


def summarize(out,checks,tick):
    started=perf_counter()
    goal=read(HERE/"hedefler.json")
    inputs=read(out/"girdiler.json")
    old,cards,subsets,check,risk,lost,watch=load_groups()
    panel={r["address"]:r for r in table(STAGES[-1]/"ana_2339.tsv")}
    persons={r["address"] for r in table(STAGES[-1]/"koruma_1834.tsv")}
    adverbs={a for a,r in panel.items() if r["group"]=="zarf"}
    matched={a for a,r in panel.items() if r["selector"]=="match"}
    metrics={(scope,k):Counter() for scope in (*SCOPES,*FOUR) for k in MODES}
    guards={k:Counter() for k in MODES}
    totals=Counter()
    detail,conflicts=[],[]
    ledger=iter(stream(LEDGER))
    tick("P435 kaynak yolları, 14 inceleme konumu ve 1.022 koruma")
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
                    require(a not in persons and a not in panel and a not in old and a not in check,a+" boş iz")
                    totals["empty"]+=1
                    continue
                totals["records"]+=1
                require(r["raw"]==ref["raw"] and r["panel"]==(a in panel),a+" yazım")
                code=r["branch"]
                changed=r["dar"]!=r["E"]
                require(changed==(a in old) and (not changed or code in FOUR),a+" odak")
                scopes=["tümü","ana" if code else "diğer"]
                if changed:
                    scopes.extend(name for name,addresses in subsets.items() if a in addresses)
                else:
                    require(r["kanit"]==r["ek"]==r["ortak"],a+" kapsam aşımı")
                    if code:
                        scopes.append("sabit")
                values={k:state(r[k],ref) for k in MODES}
                for k in MODES:
                    paths=r[k]
                    c=Counter(n=1)
                    score(c,paths,ref)
                    c.update(transition(r["kanit"],paths,ref))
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
                require((a in check)==(values["kanit"]=="çelişki"),a+" çelişki")
                if a in check:
                    prev=check[a]
                    require(prev["raw"]==r["raw"] and json.loads(prev["kanit"])==r["kanit"]==r["ek"]==r["ortak"],a)
                    conflicts.append(dict(address=a,raw=r["raw"],group=prev["group"],branch=code,
                                          main=int(bool(code)),**{k:pack(r[k]) for k in MODES}))
                if changed:
                    b=old[a]
                    card=cards.get(a,{})
                    draft=card.get("aday_anahtarı","")
                    # P523 TSV hücrelerini aynı dışa aktarma biçiminde karşılaştır.
                    # Seçici kaydı yoksa P435'te null, TSV'de "None" bulunur.
                    # Sayım ve risk denetiminde özgün JSON değerini koru.
                    for field,value in (("raw",r["raw"]),("branch",code),("gold",ref["gold_key"]),
                                        ("selector",ref["selector"]),("previous",state(r["E"],ref))):
                        require(b[field]==cell(value),f"{a} P523 alanı {field}")
                    for k in ("kanit","ek"):
                        require(b[k+"_state"]==values[k] and json.loads(b[k])==r[k],f"{a} P523 yolu {k}")
                    for k in MODES:
                        require(values[k] in ("doğru","yanlış") and len(r[k])==1
                                and r[k][0] in r["candidates"],f"{a} özgün aday {k}")
                    require(not draft or draft in r["candidates"],a+" taslak adayı")
                    detail.append(dict(address=a,raw=r["raw"],branch=code,
                        cohort="koruma" if not card else ("tarihi" if a in subsets["tarihi"] else "açık"),
                        old_cohort=b["cohort"],previous=b["previous"],former=int(b["former"]),
                        sensitive=int(b["sensitive"]),gained=int(b["gained"]),selector=ref["selector"],
                        gold=ref["gold_key"],draft=draft,disputed=int(a in subsets["inceleme"]),
                        note=card.get("gerekçe",""),context=r["context"],E=pack(r["E"]),dar=pack(r["dar"]),
                        yapi=pack(r["yapi"]),**{k:pack(r[k]) for k in MODES},
                        **{k+"_state":values[k] for k in MODES},
                        **{k+"_review":compare(r[k][0],ref["gold_key"],draft) for k in MODES},
                        risk=int(a in risk),lost_multi=int(a in lost),rule=pack(r["rule"]),cues=pack(r["cues"])))
            require(not rows,sid+" fazla konum")
            if n%9000==0:
                tick(f"Kaynak denetimi · {n} cümle")
    require(next(ledger,None) is None,"Fazla kaynak")
    for scope in ("tümü","diğer"):
        for k in MODES:
            metrics[scope,k].update(n=totals["empty"],silent=totals["empty"])
    require({r["address"] for r in detail}==old.keys() and len(detail)==len(old),"Adresler")
    def subset(keys):
        return [r for r in detail if r["address"] in keys]
    focus=subset(cards)
    changes=[r for r in detail if r["kanit"]!=r["ortak"]]
    source=subset(watch)
    totals.update(sentences=n,primary=metrics["ana","kanit"]["n"],comparison=metrics["diğer","kanit"]["n"],
                  examined=len(detail),conflicts=len(conflicts),overlap=sum(r["main"] for r in conflicts),
                  risks=len(risk),lost_multi=len(lost),union=len(risk|lost),persons=len(persons),
                  adverbs=len(adverbs),matched_panel=len(matched),changes=len(changes),
                  unchanged_primary=metrics["sabit","kanit"]["n"],
                  unchanged_wrong=metrics["sabit","kanit"]["wrong_single"],
                  source_review=len(source),previous_focus=sum(r["old_cohort"]=="odak" for r in detail))
    for key,group in (("focus","odak"),("protected","koruma"),("unresolved","açık"),("dates","tarihi"),
                      ("disputed","inceleme"),("previous_keep","eski koruma"),("former","eski kayıp"),
                      ("previous_losses","ilk kayıp"),("sensitive","hassas"),("gained","yapı kazanımı"),
                      ("possessive_checks","iyelik"),("adjective_checks","sıfat")):
        totals[key]=len(subsets[group])
    require(all(totals[k]==v for k,v in goal["expected"].items()) and
            all(totals[k]==v for k,v in inputs.items() if k in totals),"P524 kapsamı")
    previous=read(RUN/"result.json")
    for r in previous["groups"]+previous["branches"]:
        if r["mode"] in ("kanit","ek") and r["scope"] in ("tümü","ana","değişen","sabit","diğer",*FOUR):
            c=metrics[r["scope"],r["mode"]]
            require(all(c[f]==r[f] for f in FIELDS[:FIELDS.index("changed")]),"P523 "+r["scope"])
    for k in ("kanit","ek"):
        require(metrics["koruma",k]["single_hit"]==1022 and
                guards[k]==Counter(previous["protection"][k]),k+" P523 temel")
    review={k:dict(Counter(r[k+"_review"] for r in focus)) for k in MODES}
    groups=[]
    for (scope,k),c in metrics.items():
        require(c["n"]==c["active"]+c["silent"]+c["conflict"] and c["active"]==c["multi"]+c["single"] and
                c["single_hit"]==c["retained"]+c["fixed"] and
                c["retained"]+c["lost"]==metrics[scope,"kanit"]["single_hit"] and
                c["lost"]==c["new_wrong"] and c["changed"]==c["fixed"]+c["lost"]+c["wrong_again"],
                scope+" "+k)
        groups.append(dict(scope=scope,mode=k,**{f:c[f] for f in FIELDS}))
    summary=[r for r in groups if r["scope"] not in FOUR]
    branches=[r for r in groups if r["scope"] in FOUR]
    export(out/"kosullar.tsv",summary,list(summary[0]))
    export(out/"dallar.tsv",branches,list(branches[0]))
    for name,items in (("odak_14",focus),("acik_7",subset(subsets["açık"])),
                       ("tarihi_7",subset(subsets["tarihi"])),("koruma_1022",subset(subsets["koruma"])),
                       ("eski_991",subset(subsets["eski koruma"])),("aday_etiket_8",subset(subsets["inceleme"])),
                       ("kaynak_incelemesi_26",source),("risk_17",subset(risk|lost)),("degisimler",changes)):
        export(out/(name+".tsv"),items,COLS)
    export(out/"celiski_100.tsv",conflicts,list(conflicts[0]))
    protect={k:dict(g) for k,g in guards.items()}
    save(out/"kontroller.json",dict(checks=checks,protection=protect,baseline_equal=True,
                                  controls_equal=True,labels_changed=False,applied=False))
    return dict(phase="P524",source_run=RUN.name,checks=checks,totals=dict(totals),groups=summary,
                branches=branches,protection=protect,review=review,agent_draft=True,applied=False,production_changed=False,
                training_applied=False,calibration_applied=False,model_scored=False,independent_evaluation=False,
                labels_changed=False,sealed_test_used=False,scan_seconds=inputs["seconds"],
                review_seconds=perf_counter()-started)
