"""Yalnız kapanmış izleri etiketlerle karşılaştır. Eski ve yeni riskleri ayır."""
from collections import Counter, defaultdict
import json
from time import perf_counter
from experiments.p453_arac_adi.bag import lower
from experiments.p511_bulunma_iyelik.izler import stream
from experiments.p511_bulunma_iyelik.olcum import export
from experiments.p520_yinelemeli_denetim.olcum import PRESENT, GAP, score
from experiments.p521_dort_dal_uyumu.olcum import state, transition, pack
from experiments.p521_dort_dal_uyumu.bag import FOUR
from .hazirla import HERE, RUN, PREV, STAGES, LEDGER, OBS, read, table, require
from .bag import MODES
from .dosya import save

FIELDS=("n active single multi conflict silent present hit single_hit wrong_single gap outside "
        "selector corrected harmed changed retained lost fixed wrong_again new_wrong new_harm removed_harm").split()
COLS=("address raw branch cohort previous selector gold context E dar yapi baglam dar_state yapi_state "
      "baglam_state risk lost_multi structure context_rule signals").split()
SCOPES=("tümü","ana","değişen","odak","koruma","sabit","diğer")


def load_groups():
    def by(name,key):
        rows=table(name)
        result={v[key]:v for v in rows}
        require(len(result)==len(rows),name.name)
        return result
    bad=by(PREV/"dar_uyusmazlik_89.tsv","adres")
    good=by(PREV/"dar_eslesme_947.tsv","adres")
    check=by(RUN/"celiski_100.tsv","address")
    review=read(PREV/"kosu_incelemesi.json")
    old=review["narrow"]
    risk,lost=set(old["new_risks"]),set(old["lost_multi"])
    require((len(bad),len(good),len(check),len(risk),len(lost),len(risk|lost))==(89,947,100,9,9,17)
            and not bad.keys()&good.keys() and risk|lost<=bad.keys(),"P521 grupları")
    return bad,good,check,risk,lost,set(review["source_review_examples"])


def summarize(out,checks,tick):
    started=perf_counter()
    goal=read(HERE/"hedefler.json")
    inputs=read(out/"girdiler.json")
    bad,good,check,risk,lost,watch=load_groups()
    old=bad|good
    panel={r["address"]:r for r in table(STAGES[-1]/"ana_2339.tsv")}
    persons={r["address"] for r in table(STAGES[-1]/"koruma_1834.tsv")}
    adverbs={a for a,r in panel.items() if r["group"]=="zarf"}
    matched={a for a,r in panel.items() if r["selector"]=="match"}
    metrics={(scope,k):Counter() for scope in (*SCOPES,*FOUR) for k in MODES}
    guards={k:Counter() for k in MODES}
    totals=Counter()
    detail,conflicts=[],[]
    ledger=iter(stream(LEDGER))
    tick("P435 kaynak yolları, 89 uyuşmazlık ve 947 önceki eşleşme")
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
                    cohort="odak" if a in bad else "koruma"
                    scopes.extend(("değişen",cohort,code))
                else:
                    require(r["dar"]==r["yapi"]==r["baglam"],a+" kapsam aşımı")
                    if code:
                        scopes.append("sabit")
                values={k:state(r[k],ref) for k in MODES}
                for k in MODES:
                    paths=r[k]
                    c=Counter(n=1)
                    score(c,paths,ref)
                    c.update(transition(r["dar"],paths,ref))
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
                require((a in check)==(values["dar"]=="çelişki"),a+" çelişki")
                if a in check:
                    prev=check[a]
                    require(prev["raw"]==r["raw"] and json.loads(prev["dar"])==r["dar"]==r["yapi"]==r["baglam"],a)
                    conflicts.append(dict(address=a,raw=r["raw"],group=prev["group"],branch=code,
                                          main=int(bool(code)),**{k:pack(r[k]) for k in MODES}))
                if changed:
                    b=old[a]
                    require(b["yazım"]==r["raw"] and b["dal"]==code and b["kaynak_yolu"]==ref["gold_key"]
                            and b["yeni_durum"]==values["dar"] and b["eski_durum"]==state(r["E"],ref)
                            and json.loads(b["E"])==r["E"] and json.loads(b["dar"])==r["dar"]
                            and all(v in ("doğru","yanlış") for v in values.values()),a+" geçmiş")
                    require((a in risk)==(ref["selector"]=="match" and values["dar"]=="yanlış"
                            and state(r["E"],ref)!="yanlış") and
                            (a in lost)==(len(r["E"])>1 and ref["gold_key"] in r["E"] and
                            values["dar"]=="yanlış"),a+" iki izleme grubu")
                    detail.append(dict(address=a,raw=r["raw"],branch=code,cohort=cohort,previous=b["eski_durum"],
                        selector=ref["selector"],gold=ref["gold_key"],context=r["context"],E=pack(r["E"]),
                        **{k:pack(r[k]) for k in MODES},**{k+"_state":values[k] for k in MODES},
                        risk=int(a in risk),lost_multi=int(a in lost),structure=pack(r["structure"]),
                        context_rule=pack(r["context_rule"]),signals=pack(r["signals"])))
            require(not rows,sid+" fazla konum")
            if n%9000==0:
                tick(f"Kaynak denetimi · {n} cümle")
    require(next(ledger,None) is None,"Fazla kaynak")
    for scope in ("tümü","diğer"):
        for k in MODES:
            metrics[scope,k].update(n=totals["empty"],silent=totals["empty"])
    focus=[r for r in detail if r["cohort"]=="odak"]
    keep=[r for r in detail if r["cohort"]=="koruma"]
    track=[r for r in detail if r["risk"] or r["lost_multi"]]
    changes=[r for r in detail if r["dar"]!=r["yapi"] or r["dar"]!=r["baglam"]]
    # İşaretler yalnız incelemeye gider. Bir biçim birden çok geçerli okuma taşıyabilir.
    variants=defaultdict(set)
    for r in detail:
        variants[lower(r["raw"])].add(r["gold"])
    source=[]
    for r in detail:
        prior=r["address"] in watch
        count=len(variants[lower(r["raw"])])
        if prior or count>1:
            source.append(dict(r,prior=int(prior),source_variants=count))
    require(watch<={r["address"] for r in source} and {r["address"]for r in detail}==old.keys(),"Adresler")
    totals.update(sentences=n,primary=metrics["ana","dar"]["n"],comparison=metrics["diğer","dar"]["n"],
                  examined=len(detail),focus=len(focus),protected=len(keep),conflicts=len(conflicts),
                  overlap=sum(r["main"] for r in conflicts),risks=len(risk),lost_multi=len(lost),union=len(track),
                  persons=len(persons),adverbs=len(adverbs),matched_panel=len(matched),changes=len(changes),
                  unchanged_primary=metrics["sabit","dar"]["n"],unchanged_wrong=metrics["sabit","dar"]["wrong_single"],
                  source_review=len(source))
    require(all(totals[k]==v for k,v in goal["expected"].items()) and
            all(totals[k]==v for k,v in inputs.items() if k in totals),"P522 kapsamı")
    previous=read(RUN/"result.json")
    for r in previous["groups"]:
        if r["mode"]=="dar":
            c=metrics[r["scope"],"dar"]
            require(all(c[f]==r[f] for f in FIELDS[:FIELDS.index("changed")]),"P521 "+r["scope"])
    require(metrics["odak","dar"]["wrong_single"]==89 and metrics["koruma","dar"]["single_hit"]==947,
            "Dar temel")
    for k in MODES:
        for field,v in previous["protection"]["dar"].items():
            if k=="dar" or field in ("persons","adverbs","matched_panel"):
                require(guards[k][field]==v,k+" "+field)
    groups=[]
    for (scope,k),c in metrics.items():
        require(c["n"]==c["active"]+c["silent"]+c["conflict"] and c["active"]==c["multi"]+c["single"] and
                c["single_hit"]==c["retained"]+c["fixed"] and
                c["retained"]+c["lost"]==metrics[scope,"dar"]["single_hit"] and
                c["lost"]==c["new_wrong"] and c["changed"]==c["fixed"]+c["lost"]+c["wrong_again"],
                scope+" "+k)
        groups.append(dict(scope=scope,mode=k,**{f:c[f] for f in FIELDS}))
    summary=[r for r in groups if r["scope"] not in FOUR]
    branches=[r for r in groups if r["scope"] in FOUR]
    export(out/"kosullar.tsv",summary,list(summary[0]))
    export(out/"dallar.tsv",branches,list(branches[0]))
    for name,items in (("odak_89",focus),("koruma_947",keep),("risk_17",track),("degisimler",changes)):
        export(out/(name+".tsv"),items,COLS)
    export(out/"kaynak_incelemesi.tsv",source,COLS+["prior","source_variants"])
    export(out/"celiski_100.tsv",conflicts,list(conflicts[0]))
    protect={k:dict(g) for k,g in guards.items()}
    save(out/"kontroller.json",dict(checks=checks,protection=protect,baseline_equal=True,
                                  controls_equal=True,labels_changed=False,applied=False))
    return dict(phase="P522",source_run=RUN.name,checks=checks,totals=dict(totals),groups=summary,
                branches=branches,protection=protect,agent_draft=True,applied=False,production_changed=False,
                training_applied=False,calibration_applied=False,model_scored=False,independent_evaluation=False,
                labels_changed=False,sealed_test_used=False,scan_seconds=inputs["seconds"],
                review_seconds=perf_counter()-started)
