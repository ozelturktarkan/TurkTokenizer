"""Dalın, bağlantının ve fiziksel yolun uyumunu ayrı ölç."""
from experiments.p453_arac_adi.bag import unpack
from experiments.p463_yerel_bag.olcum import tsv
from .hazirla import HERE,RUN,read,lines,require
from .dosya import save


def score(item,v):
    k = item["position"]
    require(v["raw"]==item["raw"] and v["position"]==k,k)
    role = bool(item["branch"] and item["branch"]==v["branch"])
    hit = role and item["anchor"]==v["anchor"]
    source = item["source"]
    pref = item["preferred"]
    cop = None
    if item["branch"]=="K12.2":
        root,pos,tags,end = unpack(source)
        cop = any(unpack(key)==(root,pos,tags[:-1]+("COP_WHILE",),end) for key in v["supported"])
    return dict(**item, found=v["branch"],found_anchor=v["anchor"],proposed=v["branch"] is not None,
                role=role,match=hit,conflict=bool(v["branch"] and not hit),reason=v["reason"],frame=v["frame"],
                candidates=len(v["kept"]),paths=v["supported"],supported=hit and bool(v["supported"]),
                eligible=pref in v["kept"], preferred_pair=(hit and pref in v["supported"]) if pref in v["kept"] else None,
                source_available=source in v["kept"],source_pair=(hit and source in v["supported"]) if source in v["kept"] else None,
                cop_same_base=cop,unique=hit and len(v["supported"])==1,applied=False)


def aggregate(rows):
    fields = ("proposed","role","match","conflict","eligible","preferred_pair","source_available",
              "source_pair","cop_same_base","supported","unique")
    counts = {k:sum(v[k] is True for v in rows) for k in fields}
    return dict(total=len(rows),deferred=len(rows)-counts["proposed"],**counts)


def previous(out,goal,prior):
    old = {x["position"]:x for x in lines(RUN/"izler.jsonl") if not x.get("control_466")}
    require(len(old)==len(prior)==298 and old.keys()==prior.keys(),"P467 birimleri")
    results = read(RUN/"result.json")
    rows = []
    for v in results["rows"]+results["controls"]:
        k = v["position"]
        trace = prior[k]
        role = bool(v["branch"] and v["branch"]==trace["branch"] and
                    (v["anchor"] is None or trace["anchor"]==v["anchor"]))
        hit = role and bool(set(v["preferred"]) & set(trace["supported"]))
        rows.append(dict(position=k,raw=v["raw"],group=v["group"],branch=v["branch"],prior=v["preferred_pair"],
                         before=old[k]["branch"],after=trace["branch"],match=hit,same=trace==old[k],
                         paths=trace["supported"],reason=trace["reason"]))
    targets = {v["position"] for v in rows}
    kept = [v for v in rows if v["position"] in goal["preserve_467"]]
    retry = [v for v in rows if v["position"] in goal["recheck_467"]]
    other = [v for v in rows if v["group"]!="ana"]
    require((len(kept),len(retry),len(other))==(28,2,6),"P467 grupları")
    counts = dict(kept=sum(v["match"] and v["same"] for v in kept),fixed=sum(v["match"] for v in retry),
                  matched=sum(v["match"] for v in kept+retry),controls_same=sum(v["same"] for v in other),
                  extra_changed=[k for k in prior if k not in targets and old[k]!=prior[k]])
    fields = ["position","raw","group","branch","prior","before","after","match","same","reason"]
    tsv(out/"p467.tsv",fields,[[v[f] for f in fields] for v in rows])
    return dict(counts=counts,rows=rows)


def summarize(out,checks):
    goal = read(HERE/"hedefler.json")
    traces,prior = {},{}
    for v in lines(out/"izler.jsonl"):
        if v.pop("control_467",False):
            prior[v["position"]] = v
        else:
            traces[v["position"]] = v
    results = [score(r,traces[k]) for k,r in goal["items"].items()]
    main = [v for v in results if v["group"]=="ana"]
    controls = [v for v in results if v["group"]!="ana"]
    extra = {k:v for k,v in traces.items() if v["branch"] and k not in goal["items"]}
    texts = read(HERE/"girdiler.json")
    unique = {}
    for v in main:
        unique.setdefault((tuple(texts[v["code"]]),v["index"]),v)
    branches = {b:aggregate([v for v in main if v["branch"]==b]) for b in goal["branches"]}
    comp = previous(out,goal,prior)
    totals = dict(targets=len(main),main=aggregate(main),branches=branches,distinct=aggregate(list(unique.values())),
                  traces=len(traces),extra=len(extra),previous=comp["counts"],control_proposed=controls[0]["proposed"])
    by_kind = {k:aggregate([v for v in main if v["kind"]==k]) for k in sorted({v["kind"] for v in main})}
    contrast = dict(totals=totals,extra=extra,previous=comp,by_kind=by_kind,applied=False)
    tests = dict(rows=controls,checks=checks,excluded=goal["excluded"],applied=False)
    fields = ["position","raw","origin","kind","branch","found","anchor","found_anchor","frame","reason",
              "role","match","candidates","supported","eligible","preferred_pair","source_available",
              "source_pair","cop_same_base","unique"]
    for name,group in (("inceleme",main),("kontroller",controls)):
        tsv(out/(name+".tsv"),fields,[[v[f] for f in fields] for v in group])
    tsv(out/"dallar.tsv",["dal",*totals["main"]],[[b,*v.values()] for b,v in branches.items()])
    save(out/"kontroller.json",tests)
    save(out/"karsilastirma.json",contrast)
    return dict(phase="P468",source_run=RUN.name,totals=totals,rows=main,controls=controls,checks=checks,
                comparison=contrast,agent_draft=True,relation_gold=False,independent_evaluation=False,
                applied=False,training_applied=False,calibration_applied=False,production_changed=False,sealed_test_used=False)
