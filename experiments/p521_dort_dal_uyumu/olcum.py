"""Aday izleri kapandıktan sonra P435 kaynakları ve kayıtlı seçimlerle ölç."""
from collections import Counter
from time import perf_counter
import json
from experiments.p511_bulunma_iyelik.izler import stream
from experiments.p511_bulunma_iyelik.olcum import export
from experiments.p520_yinelemeli_denetim.olcum import PRESENT, GAP, score
from .hazirla import HERE, RUN, PREV, STAGES, LEDGER, OBS, read, table, require
from .bag import FOUR, CLASH, MODES
from .dosya import save

FIELDS = ("n active single multi conflict silent present hit single_hit wrong_single gap outside "
          "selector corrected harmed changed retained lost fixed deferred new_wrong wrong_again "
          "lost_to_wrong lost_to_silent multi_correct multi_wrong multi_missed new_harm removed_harm").split()
DETAIL = ("address raw branch status selector gold anchor context facts notes "
          "E dar genis E_state dar_state genis_state").split()


def pack(v):
    return json.dumps(v,ensure_ascii=False,separators=(",",":"))


def state(paths,ref):
    if tuple(paths)==CLASH:
        return "çelişki"
    if not paths:
        return "sessiz"
    if len(paths)>1:
        return "çoklu"
    if ref["status"] not in PRESENT:
        return "ölçülemedi"
    return "doğru" if paths[0]==ref["gold_key"] else "yanlış"


def transition(previous,current,ref):
    a,b = state(previous,ref),state(current,ref)
    changed = previous!=current
    return dict(changed=int(changed),retained=int(a==b=="doğru"),
                lost=int(a=="doğru" and b!="doğru"),
                fixed=int(a=="yanlış" and b=="doğru"),
                deferred=int(a=="yanlış" and b=="sessiz"),
                new_wrong=int(b=="yanlış" and a!="yanlış"),
                wrong_again=int(a==b=="yanlış" and changed),
                lost_to_wrong=int(a=="doğru" and b=="yanlış"),
                lost_to_silent=int(a=="doğru" and b=="sessiz"),
                multi_correct=int(a=="çoklu" and b=="doğru"),
                multi_wrong=int(a=="çoklu" and b=="yanlış"),
                multi_missed=int(a=="çoklu" and ref["status"] in PRESENT and
                                 ref["gold_key"] in previous and ref["gold_key"] not in current),
                new_harm=int(ref["selector"]=="match" and b=="yanlış" and a!="yanlış"),
                removed_harm=int(ref["selector"]=="match" and a=="yanlış" and b!="yanlış"))


def summarize(out,checks,tick):
    start=perf_counter()
    goal=read(HERE/"hedefler.json")
    inputs=read(out/"girdiler.json")
    basis=read(RUN/"result.json")
    old=next(r for r in basis["groups"] if r["mode"]=="E")
    panel={r["address"]:r for r in table(STAGES[-1]/"ana_2339.tsv")}
    persons={r["address"] for r in table(STAGES[-1]/"koruma_1834.tsv")}
    adverbs={a for a,r in panel.items() if r["group"]=="zarf"}
    matched={a for a,r in panel.items() if r["selector"]=="match"}
    conflicts={r["adres"]:r for r in table(PREV/"celiski_incelemesi_100.tsv")}
    require((len(persons),len(adverbs),len(matched),len(conflicts))==(1834,41,257,100),"Kontrol kapsamı")
    metrics={(scope,k):Counter() for scope in ("tümü","ana","diğer",*FOUR) for k in MODES}
    guards={k:Counter() for k in MODES}
    totals=Counter()
    main,kept,clashes,changes=[],[],[],[]
    ledger=iter(stream(LEDGER))
    tick("P435 ile aynı konumlarda tam anahtar ve eski seçici karşılaştırması")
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
                row=rows.pop(i,None)
                if not row:
                    require(a not in persons and a not in panel and a not in conflicts,a+" boş iz")
                    totals["empty"]+=1
                    continue
                require(row["raw"]==ref["raw"] and row["panel"]==(a in panel),a+" girdi")
                totals["records"]+=1
                code=row["branch"]
                if code:
                    require(code in FOUR and row["votes"]==[code],a+" tek dal")
                else:
                    require(row["E"]==row["dar"]==row["genis"],a+" kapsam dışı fark")
                group=("tümü","ana",code) if code else ("tümü","diğer")
                states={k:state(row[k],ref) for k in MODES}
                for k in MODES:
                    paths=row[k]
                    c=Counter(n=1)
                    score(c,paths,ref)
                    c.update(transition(row["E"],paths,ref))
                    for scope in group:
                        metrics[scope,k].update(c)
                    single=len(paths)==1 and tuple(paths)!=CLASH
                    if a in persons:
                        guards[k]["persons"]+=1
                        guards[k]["person_loss"]+=int(single and paths[0] not in row["allowed"])
                    if a in adverbs:
                        guards[k]["adverbs"]+=1
                        guards[k]["adv_loss"]+=int(paths!=[panel[a]["gold"]])
                    if a in matched:
                        guards[k]["matched_panel"]+=1
                        guards[k]["panel_risk"]+=int(single and paths[0]!=panel[a]["gold"])
                require((a in conflicts)==(states["E"]=="çelişki"),a+" çelişki grubu")
                if a in conflicts:
                    b=conflicts[a]
                    require(b["yazım"]==row["raw"] and json.loads(b["E"])==row["E"]==row["dar"]==row["genis"],a+" çelişki")
                    clashes.append(dict(address=a,raw=row["raw"],group=b["grup"],branch=code,
                        main=int(bool(code)),previous=b["inceleme"],E=pack(row["E"]),dar=pack(row["dar"]),
                        genis=pack(row["genis"]),notes=pack(row.get("notes",[]))))
                if code:
                    item=dict(address=a,raw=row["raw"],branch=code,status=ref["status"],selector=ref["selector"],
                              gold=ref["gold_key"] or "",anchor=row["anchor"],context=row["context"],
                              facts=pack(row["facts"]),notes=pack(row["notes"]),
                              **{k:pack(row[k]) for k in MODES},**{k+"_state":states[k] for k in MODES})
                    main.append(item)
                    if states["E"]=="doğru":
                        kept.append(item)
                    if any(row["E"]!=row[k] for k in MODES):
                        changes.append(item)
            require(not rows,sid+" fazla iz")
            if n%9000==0:
                tick(f"Kaynaklar · {n} cümle")
    require(next(ledger,None) is None,"Fazla kaynak")
    for scope in ("tümü","diğer"):
        for k in MODES:
            metrics[scope,k].update(n=totals["empty"],silent=totals["empty"])
    totals.update(sentences=n,primary=len(main),comparison=totals["eligible"]-len(main),protected=len(kept),
                  wrong=metrics["ana","E"]["wrong_single"],conflicts=len(clashes),overlap=sum(r["main"] for r in clashes),
                  persons=len(persons),adverbs=len(adverbs),matched_panel=len(matched),changes=len(changes))
    require(all(totals[k]==v for k,v in goal["expected"].items()) and
            all(totals[k]==inputs[k] for k in ("tokens","sentences","eligible","records","primary","comparison","overlap")),
            "Ölçüm kapsamı")
    for k in MODES:
        require((guards[k]["persons"],guards[k]["adverbs"],guards[k]["matched_panel"])==(1834,41,257),k+" koruma")
    require(guards["E"]==dict(persons=1834,person_loss=0,adverbs=41,adv_loss=10,matched_panel=257,panel_risk=2),"P520 kontrolleri")
    require(all(metrics["tümü","E"][f]==old[f] for f in FIELDS if f in old and f!="new_wrong"),"P520 E sayıları")
    for b in goal["branches"]:
        c=metrics[b["branch"],"E"]
        require((c["n"],c["single"],c["single_hit"],c["wrong_single"],c["corrected"],c["harmed"])==
                tuple(b[f] for f in ("linked_only","single","right","wrong","improvable","at_risk")),b["branch"])
    groups=[]
    for (scope,k),c in metrics.items():
        require(c["n"]==c["active"]+c["silent"]+c["conflict"] and
                c["active"]==c["multi"]+c["single"] and
                c["single_hit"]==c["retained"]+c["fixed"]+c["multi_correct"] and
                c["retained"]+c["lost"]==metrics[scope,"E"]["single_hit"],scope+" "+k)
        groups.append(dict(scope=scope,mode=k,**{f:c[f] for f in FIELDS}))
    summary=[r for r in groups if r["scope"] not in FOUR]
    branches=[r for r in groups if r["scope"] in FOUR]
    export(out/"kosullar.tsv",summary,list(summary[0]))
    export(out/"dallar.tsv",branches,list(branches[0]))
    for name,items in (("ana_11613",main),("koruma_5038",kept),("degisimler",changes)):
        export(out/(name+".tsv"),items,DETAIL)
    export(out/"celiski_100.tsv",clashes,list(clashes[0]))
    protect={k:dict(g) for k,g in guards.items()}
    save(out/"kontroller.json",dict(checks=checks,protection=protect,baseline_equal=True,
                                  controls_equal=True,labels_changed=False,applied=False))
    return dict(phase="P521",source_run=RUN.name,checks=checks,totals=dict(totals),groups=summary,
                branches=branches,protection=protect,agent_draft=True,applied=False,production_changed=False,
                training_applied=False,calibration_applied=False,model_scored=False,independent_evaluation=False,
                labels_changed=False,sealed_test_used=False,scan_seconds=inputs["seconds"],
                review_seconds=perf_counter()-start)
