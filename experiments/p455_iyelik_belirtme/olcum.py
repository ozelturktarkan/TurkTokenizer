"""Adayları değiştirmeden kapalı izleri kaynak anahtarlarına ve taslak bağlara bağla."""
from collections import Counter
import csv
from .hazirla import HERE,PREV,RUN,BASE,read,write,lines,require
from .bag import MODES,FLAGS


def agrees(ref,edge):
    return bool(ref and edge and ref["position"]==edge["position"] and ref["key"] in edge["keys"])


def score(q,t):
    paired=agrees(q["action"],t["action"])
    left=(t["left"] or {}).get(t["relation"])
    linked=agrees(q["left"],left)
    head=agrees(q["head"],t["head"])
    verdicts={}
    for m in MODES:
        keys=t["modes"][m]
        hit=q["source"] in keys
        if not q["action"]:
            status="yanlis_nesne" if keys else "disarida"
        elif not keys:
            status="ertele"
        elif not paired:
            status="eylem_farki"
        elif not hit:
            status="yol_farki"
        else:
            status="uyum"
        verdicts[m]=dict(n=len(keys),hit=hit,verdict=status,unique=status=="uyum" and len(keys)==1)
    return dict(position=q["position"],raw=q["raw"],group=q["group"],source=q["source"],
                reason=t["reason"],action=t["action"],expected=q["action"],head=t["head"],relation=t["relation"],
                left=left,action_ok=paired,left_ok=linked,head_ok=head,source_kept=q["source"] in t["kept"],
                branches={b:dict(size=len(t["branches"][b]),hit=q["source"] in t["branches"][b]) for b in FLAGS},
                scores=verdicts,bridge=t["bridge"],common=t["modes"]["ortak"],preference=t["modes"]["tercih"],
                applied=False)


def aggregate(rows):
    return {mode:dict(total=len(rows),verdicts=dict(Counter(r["scores"][mode]["verdict"] for r in rows)),
                      unique=sum(r["scores"][mode]["unique"] for r in rows),
                      multiple=sum(r["scores"][mode]["verdict"]=="uyum" and r["scores"][mode]["n"]>1 for r in rows))
            for mode in MODES}


def prior_checks(goal,ts,checks):
    # K19.1 yeniden çalıştırılmaz. K04 katmanı yalnız yardımcı sözcük için öneri verir.
    saved=read(PREV/"hedefler.json")
    old={t["position"]:t for t in lines(RUN/"izler.jsonl")}
    require(set(old)==set(ts) and all(t["kept"]==ts[pos]["kept"] and not t["applied"]
                                      for pos,t in old.items()),"P454 aday koruması")
    kept=[]
    single=[]
    deferred=[]
    for pos,q in saved["items"].items():
        t=old[pos]
        keys=t["modes"]["tekrar"]
        if q["source"] in keys and q["span"]==t["span"]:
            kept.append(pos)
            if len(keys)==1:
                single.append(pos)
        if not keys:
            deferred.append(pos)
    base=goal["baseline"]
    require(set(kept)==set(base["keep_matches"]) and set(single)==set(base["keep_unique"]) and
            deferred==base["keep_deferred"],"K19.1 kaydı")
    controls=[]
    for pos,q in goal["controls"].items():
        tr=ts[pos]
        controls.append(dict(position=pos,status=q["status"],retained=tr["kept"]==old[pos]["kept"],
                             source_present=q["source"] in tr["kept"],new_object=bool(tr["modes"]["ortak"])))
    extras={pos:dict(retained=ts[pos]["kept"]==old[pos]["kept"],
                     source_kept=q["source"] in ts[pos]["kept"],object=bool(ts[pos]["modes"]["ortak"]))
            for pos,q in saved["extra"].items()}
    cue=goal["cue"]
    tr=ts[cue["address"]]
    source=cue["source"]
    require(old[cue["target"]]["proof"]["virgul"]["key"]==cue["recorded"] and
            cue["target"] in kept and cue["recorded"]!=source and source in tr["kept"],"Önceki dayanak")
    change=dict(target=cue["target"],position=cue["address"],old=cue["recorded"],source=source,
                joint=tr["modes"]["ortak"],preferred=tr["modes"]["tercih"],
                joint_hit=source in tr["modes"]["ortak"],unique=tr["modes"]["ortak"]==[source],
                preference_only=tr["modes"]["tercih"]==[source] and tr["modes"]["ortak"]!=[source],
                old_in_joint=cue["recorded"] in tr["modes"]["ortak"],applied=False)
    return dict(checks=checks,kept=kept,single=single,deferred=deferred,controls=controls,extras=extras,
                cue=change,rerun=False,applied=False)


def summarize(out,checks):
    traces=list(lines(out/"izler.jsonl"))
    ts={t["position"]:t for t in traces}
    goal=read(HERE/"hedefler.json")
    require(len(ts)==len(traces)==1220,"P453 kapsamı")
    for pos,t in ts.items():
        m=t["modes"]
        require(not t["applied"] and set(m["tercih"])<=set(m["ortak"])<=set(m["obek"])<=set(t["kept"])
                and set(m["komsu"])<=set(m["obek"]) and m["obek"]==t["branches"]["K04.1"],pos)
    rows=[score(q,ts[k]) for k,q in goal["items"].items()]
    objects=[r for r in rows if r["expected"]]
    separate=[r for r in rows if not r["expected"]]
    require(len(rows)==12 and len(objects)==10 and len(separate)==2,"Nesne ve ayrı konumlar")
    controls=prior_checks(goal,ts,checks)
    write(out/"kontroller.json",controls)
    by_group={g:aggregate([r for r in rows if r["group"]==g]) for g in ("nesne","iyelik","kapsam","ilgi")}
    extras={pos:t["modes"]["ortak"] for pos,t in ts.items() if pos not in goal["items"] and t["modes"]["ortak"]}
    changes={}
    for a,b in zip(MODES,MODES[1:]):
        def matches(m):
            return {r["position"] for r in objects if r["scores"][m]["verdict"]=="uyum"}
        changes[b]=dict(gained=sorted(matches(b)-matches(a)),lost=sorted(matches(a)-matches(b)))
    compare=dict(by_group=by_group,objects=aggregate(objects),separate=aggregate(separate),
                 changes=changes,unscored=extras,applied=False)
    write(out/"karsilastirma.json",compare)
    totals=dict(targets=len(rows),traces=len(ts),objects=len(objects),other=len(separate),
                stages=compare["objects"],source_kept=sum(r["source_kept"] for r in rows),
                branches={b:sum(r["branches"][b]["hit"] for r in objects) for b in FLAGS},
                governor=sum(r["action_ok"] for r in objects),
                left_supported=sum(r["left_ok"] for r in objects if r["group"]=="iyelik"),
                head_supported=sum(r["head_ok"] for r in separate),
                overreach=sum(r["scores"]["ortak"]["n"]>0 for r in separate),
                previous_matches=len(controls["kept"]),controls=len(controls["controls"]),extra=len(extras))
    with (out/"inceleme.tsv").open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.writer(f,delimiter="\t")
        w.writerow(["adres","yazım","grup","sol","eylem","baş","gerekçe","K04.1","K04.3",
                    *MODES,"ortak_yol","tercih_yol","kaynak_korundu"])
        for r in rows:
            w.writerow([r["position"],r["raw"],r["group"],*((r[k] or {}).get("raw","") for k in ("left","action","head")),
                        r["reason"],*(r["branches"][b]["size"] for b in FLAGS),
                        *(r["scores"][m]["verdict"] for m in MODES),len(r["common"]),len(r["preference"]),int(r["source_kept"])])
    return dict(phase="P455",checks=checks,totals=totals,rows=rows,controls=controls,comparison=compare,
                agent_draft=True,independent_evaluation=False,applied=False,production_changed=False,
                training_applied=False,calibration_applied=False,sealed_test_used=False)
