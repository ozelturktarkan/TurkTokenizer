"""İz dosyası kapandıktan sonra çift, kaynak ve görev karşılaştırması."""
import csv
from .hazirla import PREV,HERE,RUN,read,lines,write,require
from .bag import MODES


def evaluate(code,q,x,gold,previous):
    words={v["start"]:v for v in x["units"]}
    pair=[words.get(q["start"]),words.get(q["second"])]
    aligned=all(u and u["raw"]==q[k] and u["kind"]=="WORD" for u,k in zip(pair,("left","right")))
    pools=[v["keys"] if v and aligned and v["complete"] else [] for v in pair]
    t=next((v for v in x["traces"] if v["starts"]==[q["start"],q["second"]]),None)
    paths=t["paths"] if t else []
    want=[q["expected_left"],q["expected_right"]]
    src=[q["source_left"],q["source_right"]]
    time=q["usage"]=="zaman"
    available=[key in pool if time else None for key,pool in zip(want,pools)]
    source_available=[key in pool if key is not None else None for key,pool in zip(src,pools)]
    decision={}
    for m in MODES:
        s=t["modes"][m] if t else dict(role="defer",branches=[],accepted=[],kept=pools,applied=False)
        w=s.get("witness")
        proof=None
        if w and code in gold:
            ref=gold[code].get(str(w["start"]))
            if ref and ref["raw"]==w["raw"] and ref["gold_key"]:
                proof=dict(address=ref["address"],key=ref["gold_key"],match=ref["gold_key"] in w["keys"])
        emitted=s["accepted"]
        kept=s["kept"]
        decision[m]=dict(witness=w,source_predicate=proof,role=s["role"],branches=s["branches"],accepted=emitted,kept=kept,
            left_match=time and any(k[0]==want[0] for k in emitted),
            right_match=time and any(k[1]==want[1] for k in emitted),
            pair_match=time and want in emitted,unique=time and emitted==[want],
            wrong_time=bool(emitted) and not time,role_match=s["role"]==q["usage"],
            intact=aligned and all(pools) and kept==pools,
            lost=[bool(available[i]) and want[i] not in kept[i] for i in (0,1)],
            source_kept=[key in kept[i] if source_available[i] else None for i,key in enumerate(src)])
    base=decision["base"]
    require(aligned and t and paths==previous["paths"] and
            all(base[k]==v for k,v in previous["modes"]["joint"].items()),"P448 eşliği "+code)
    prior=previous["cues"].get("predicate") if base["role"]=="zaman" else None
    require(point(base)==(prior["start"] if prior else None),"P448 yargı adresi "+code)
    for m,s in decision.items():
        s["preserved"]=all(s[k]==base[k] for k in ("role","branches","accepted","kept"))
        s["moved"]=point(s)!=point(base)
    cues={}
    if t:
        for name in ("nominal","predicate"):
            i=t["cue"][name]
            if i is not None:
                cues[name]=dict(raw=x["units"][i]["raw"],start=x["units"][i]["start"])
        cues["conjunction"]=t["cue"]["conjunction"]
    return dict(id=code,question=q,aligned=bool(aligned),available=available,source_available=source_available,
                paths=paths,skipped=t["skipped"],enumeration=t["enumeration"],possible=time and want in paths,
                cues=cues,modes=decision,applied=False)


def counts(rows,mode):
    scores=[r["modes"][mode] for r in rows]
    time=[r for r in rows if r["question"]["usage"]=="zaman"]
    other=[r for r in rows if r["question"]["usage"]!="zaman"]
    return dict(n=len(rows),temporal=len(time),other=len(other),aligned=sum(r["aligned"] for r in rows),
        forms=sum(bool(r["paths"]) for r in rows),reachable=sum(r["possible"] for r in time),
        matches=sum(s["pair_match"] for s in scores),unique=sum(s["unique"] for s in scores),
        one_side=[sum(s[k] for s in scores) for k in ("left_match","right_match")],
        false_time=sum(s["wrong_time"] for s in scores),
        other_intact=sum(r["modes"][mode]["intact"] for r in other),
        unbound=sum(not r["modes"][mode]["accepted"] for r in time),
        deferred=sum(s["role"]=="defer" for s in scores),
        lost=[sum(s["lost"][i] for s in scores) for i in (0,1)],
        source_known=[sum(r["source_available"][i] is not None for r in rows) for i in (0,1)],
        source_available=[sum(r["source_available"][i] is True for r in rows) for i in (0,1)],
        source_kept=[sum(s["source_kept"][i] is True for s in scores) for i in (0,1)],
        roles={role:dict(n=sum(r["question"]["usage"]==role for r in rows),
                         correct=sum(r["question"]["usage"]==role and r["modes"][mode]["role_match"]
                                     for r in rows)) for role in ("zaman","tarz","sıfat")})


def income(q,x):
    unit=next((u for u in x["units"] if u["start"]==q["start"] and u["raw"]==q["word"]),None)
    keys=unit["keys"] if unit and unit["complete"] else []
    import json
    noun=[k for k in keys if json.loads(k)==["gelir","NOUN",[],"NOUN"]]
    overlapping=[t for t in x["traces"] if q["start"] in t["starts"]]
    modes={m:dict(linked=any(t["modes"][m]["accepted"] for t in overlapping),
                  kept=bool(noun) and all(noun[0] in t["modes"][m]["kept"][t["starts"].index(q["start"])]
                                          for t in overlapping)) for m in MODES}
    return dict(code=x["code"],position=q["position"],available=bool(noun),modes=modes,applied=False)


def point(s):
    return s["witness"]["start"] if s["witness"] else None


def aligned_source(s):
    return bool(s["source_predicate"] and s["source_predicate"]["match"])


def design_result(code,q,x):
    # Eksik çift, olumsuz kontrolü kendiliğinden geçemez.
    t=x["traces"][0] if len(x["traces"])==1 else None
    scores={}
    for m in MODES:
        s=t["modes"][m] if t else None
        w=s["witness"] if s else None
        matches=bool(s and ((q["target"] is None and s["role"]=="defer" and not w) or
                     (w and s["role"]=="zaman" and s["accepted"] and
                      (w["raw"],w["start"])==(q["target"],q["start"]))))
        scores[m]=dict(witness=w,match=matches)
    return dict(code=code,question=q,modes=scores,traces=len(x["traces"]))


def metrics(batch,m):
    report=counts(batch,m)
    old=[r for r in batch if r["modes"]["base"]["pair_match"]]
    other=[r for r in batch if r["question"]["usage"]!="zaman"]
    def ids(group,test):
        return [r["id"] for r in group if test(r["modes"][m])]
    return dict(report,prior=len(old),held=ids(old,lambda v:v["preserved"]),
                broken=ids(old,lambda v:not v["preserved"]),
                protected_other=ids(other,lambda v:v["preserved"] and v["intact"]),
                changed_predicate=ids(old,lambda v:v["moved"]),
                source_excluded=[[r["id"] for r in batch if r["modes"][m]["source_kept"][j] is False]
                                 for j in (0,1)])


def totals_for(rows,ctl,design,targets):
    old=[r for r in rows if r["id"] in targets["gold"] and r["modes"]["base"]["pair_match"]]
    review=targets["review"]
    safe=[r for r in old if r["id"] not in review]
    require(len(safe)==22 and len(old)==27 and
            sorted(r["id"] for r in old if not aligned_source(r["modes"]["base"]))==review,
            "P448 ana TRAIN karşılaştırması")
    grouped={}
    for split in ("TRAIN","CALIB"):
        batch=[r for r in rows if r["question"]["split"]==split]
        grouped[split]={m:metrics(batch,m) for m in MODES}
    predicate={}
    controls={}
    for m in MODES:
        def pick(pool,fn):
            return [r["id"] for r in pool if fn(r["modes"][m])]
        predicate[m]=dict(
            target_matches=pick(rows,lambda s:s["target_match"]),
            recovered=pick([r for r in rows if r["id"] in targets["deferred"]],lambda s:s["pair_match"]),
            reviewed=pick([r for r in old if r["id"] in review],aligned_source),
            compatible=pick(old,aligned_source),
            stable=pick(safe,lambda s:aligned_source(s) and not s["moved"]),
            changed=pick(safe,lambda s:s["moved"] or not aligned_source(s)))
        controls[m]=dict(n=len(ctl),available=sum(r["available"] for r in ctl),
            kept=sum(r["modes"][m]["kept"] for r in ctl),linked=sum(r["modes"][m]["linked"] for r in ctl),
            design=len(design),matched=sum(r["modes"][m]["match"] for r in design),
            missed=[r["code"] for r in design if not r["modes"][m]["match"]])
    return dict(groups=grouped,predicate=predicate,controls=controls)


def summarize(out,checks):
    notes=read(PREV/"beklentiler.json")["items"]
    neg=read(PREV/"ayri_kontrol.json")["items"]
    prior={r["id"]:r for r in read(RUN/"result.json")["rows"]}
    goal=read(HERE/"hedefler.json")
    inputs=read(HERE/"girdiler.json")
    records={r["code"]:r for r in lines(out/"izler.jsonl")}
    require(len(records)==64 and set(records)==set(notes)|set(neg)|set(goal["design"]),"64 kayıt")
    rows=[evaluate(c,q,records[c],goal["gold"],prior[c]) for c,q in notes.items()]
    for r in rows:
        expected=goal["anchors"].get(r["id"])
        r["anchor"]=expected
        for s in r["modes"].values():
            s["target_match"]=None if not expected else (
                s["pair_match"] and point(s)==expected["start"] and aligned_source(s))
    ctl=[income(q,records[c]) for c,q in neg.items()]
    design=[design_result(c,q,records[c]) for c,q in goal["design"].items()]
    write(out/"kontroller.json",dict(phase="P449",income=ctl,design=design,include_in_main=False,applied=False))
    totals=totals_for(rows,ctl,design,goal)
    write(out/"karsilastirma.json",dict(phase="P449",rows=rows,agent_draft=True,applied=False))
    with (out/"inceleme.tsv").open("w",encoding="utf-8-sig",newline="") as f:
        tab=csv.writer(f,delimiter="\t",lineterminator="\n")
        tab.writerow(["Kod","Küme","Alan","Adres","Çift","Arşiv görevi","Koşul","Görev","Dallar",
            "Yargı","Başlangıç","Kanıt","Destekleyen yol","Kaynakla uyum","Aynı çift","Tek çift",
            "P448 dalları ve yolları aynı","Yargı değişti","Sol kaynak kaldı","Sağ kaynak kaldı","Cümle"])
        for r in rows:
            q=r["question"]
            for m,s in r["modes"].items():
                w=s["witness"] or {}
                tab.writerow([r["id"],q["split"],q["domain"],q["position"],q["pair"],q["usage"],m,
                    s["role"],",".join(s["branches"]),w.get("raw"),w.get("start"),w.get("kind"),
                    len(w.get("keys",[])),(s["source_predicate"] or {}).get("match"),s["pair_match"],
                    s["unique"],s["preserved"],s["moved"],*s["source_kept"],inputs[r["id"]]])
    return dict(phase="P449",source_run=RUN.name,totals=totals,rows=rows,checks=checks,
                review=goal["review"],deferred=goal["deferred"],design=design,agent_draft=True,
                independent_evaluation=False,applied=False)
