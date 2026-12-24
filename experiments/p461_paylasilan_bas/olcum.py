"""Kayıtlı adaylar üzerinde ilişki ve yol uyumunu ayrı say."""
from collections import Counter
import csv
import io
from .dosya import atomic,save
from .hazirla import HERE,RUN,read,lines,require
from .bag import ACC,ABL,MODES,unpack


def score(item,t):
    left,conj,right,verb=item["positions"]
    def matches(q,address,keys):
        return q["position"]==address and q["source"] in keys
    a=t["action"]
    ends=t["left"]==item["left"] and t["right"]==item["right"]
    address=bool(a and ends and a["position"]==item["action"])
    reference=unpack(right["source"])[2][-1]
    require(reference in (ACC,ABL),"Sağ öğenin dış hâli")
    sl=matches(left,t["left"],t["left_keys"])
    sr=matches(right,t["right"],t["right_keys"])
    sv=bool(a and matches(verb,a["position"],a["keys"]))
    prior=item["prior_317"]
    scores={}
    for m in MODES:
        active=t["modes"][m]
        link=active and ends and t["case"]==reference and (m=="hal" or address)
        scores[m]=dict(proposed=active,match=link,conflict=active and not link,
                       left=active and sl,right=active and sr,pair=active and sl and sr,
                       verb=bool(m!="hal" and active and sv),triple=bool(m!="hal" and link and sl and sr and sv),
                       earlier=(active and ends and prior in t["left_keys"]) if prior else None)
    return dict(**item,relation=t,reference_case=reference,scores=scores,
                echo_317=any(prior in e["keys"] for e in t["echo"]) if prior else None,applied=False)


def aggregate(rows):
    result={}
    for m in MODES:
        scores=[r["scores"][m]for r in rows]
        sums={f:sum(x[f] for x in scores) for f in ("proposed","match","conflict","left","right","pair","verb","triple")}
        result[m]=dict(total=len(rows),deferred=len(rows)-sums["proposed"],
                       earlier=sum(x["earlier"] is True for x in scores),**sums)
    return result


def table(rows):
    out=io.StringIO()
    w=csv.writer(out,delimiter="\t",lineterminator="\n")
    w.writerow(["bağlaç","kalıp","sol","sağ","eylem","bulunan_sol","bulunan_sağ","bulunan_eylem",
                "hâl","görev","ara_öbek","dal","gerekçe",*MODES,"sol_yol","sağ_yol","eylem_yolu",
                "üç_yol","P317","diğer_komut","sol_aday","sağ_aday","eylem_adayı"])
    for r in rows:
        t=r["relation"]
        a=t["action"]
        v=r["scores"]["ortak"]
        w.writerow([r["conjunction"],r["raw"],r["left"],r["right"],r["action"],t["left"],t["right"],
                    a["position"] if a else None,t["case"],t["role"]," ".join(a["gap"]) if a else "",
                    t["branch"],t["reason"],*(int(r["scores"][m]["match"])for m in MODES),
                    *(int(v[f])for f in ("left","right","verb","triple")),v["earlier"],r["echo_317"],
                    len(t["left_keys"]),len(t["right_keys"]),len(a["keys"])if a else 0])
    return "\ufeff"+out.getvalue()


def summarize(out,checks):
    goal=read(HERE/"hedefler.json")
    prior=read(RUN/"kontroller.json")
    old={r["position"]:r for r in lines(RUN/"izler.jsonl")}
    data=list(lines(out/"izler.jsonl"))
    traces={r["position"]:r for r in data}
    require(len(data)==len(traces)==len(old)==1220 and traces.keys()==old.keys(),"İzler")
    for k,t in traces.items():
        require({f:x for f,x in t.items() if f!="relation"}==old[k],k)
    candidates={k:t["relation"] for k,t in traces.items() if t["relation"]}
    require(len(candidates)==sum(goal["conjunctions"].values()),"Bağlaç sayısı")
    items=goal["items"]
    rows=[score(q,candidates[k]) for k,q in items.items()]
    patterns={}
    for r in rows:
        patterns.setdefault(r["raw"],[]).append(r)
    groups={name:dict(positions=[r["conjunction"] for r in seq],stages=aggregate(seq))
            for name,seq in patterns.items()}
    matched={mode:sum(all(r["scores"][mode]["match"] for r in seq) for seq in patterns.values())
             for mode in MODES}
    negative=goal["separate_predicates"][2]["position"]
    counted=goal["counted_control"][2]["position"]
    control=candidates[negative]
    count=traces[counted]
    require(count["context"] and count["context"]["kind"]=="sayilan_ad","P460 sayılan ad")
    remaining={k:t for k,t in candidates.items() if k not in items and k!=negative}
    extra=sorted(k for k,t in remaining.items() if t["branch"])
    side=dict(checks=checks,previous=prior,prior_rerun=False,applied=False,retained=len(traces),
              negative=dict(position=negative,trace=control,avoided=not control["branch"]),
              counted=dict(position=counted,prior=count["context"],source=goal["counted_control"][2]["source"],
                           used_as_conjunction=bool(count["relation"])),
              remaining=sorted(remaining),unscored=extra,previous_main=goal["prior_focus"],
              previous_comparison=goal["prior_comparison"])
    stages=aggregate(rows)
    stats=dict(stages=stages,patterns=groups,matched_patterns=matched,
               by_case={c:aggregate([r for r in rows if r["reference_case"]==c]) for c in (ACC,ABL)},
               echo_317=[r["conjunction"] for r in rows if r["echo_317"]],
               extra_reasons=dict(Counter(t["reason"]for t in remaining.values())),
               newly_linked=[r["conjunction"]for r in rows if r["scores"]["ortak"]["match"]
                             and not r["scores"]["bitisik"]["match"]],applied=False)
    totals=dict(targets=len(rows),patterns=len(groups),traces=len(traces),conjunctions=len(candidates),
                stages=stages,matched_patterns=matched,extra=len(extra),negative_clear=side["negative"]["avoided"],
                echo_317=len(stats["echo_317"]))
    atomic(out/"inceleme.tsv",table(rows))
    save(out/"kontroller.json",side)
    save(out/"karsilastirma.json",stats)
    return dict(phase="P461",totals=totals,rows=rows,checks=checks,comparison=stats,controls=side,agent_draft=True,
                role_only=True,independent_evaluation=False,relation_gold=False,applied=False,
                training_applied=False,calibration_applied=False,production_changed=False,sealed_test_used=False)
