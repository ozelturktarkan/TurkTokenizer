"""P470. Önceden kaydedilen beklentiler yalnız tarama kapandıktan sonra okunur."""
from experiments.p463_yerel_bag.olcum import tsv
from .hazirla import HERE,RUN,EARLIER,read,lines,require
from .dosya import save


def score(r,v):
    k = r["position"]
    require(v["position"]==k and v["raw"]==r["raw"],k)
    b = r["branch"]
    proposed = v["branch"] is not None
    role = bool(b and b==v["branch"])
    anchor = role and r["anchor"]==v["anchor"]
    hit = (anchor and r["secondary"]==v["secondary"] and r["person"]==v["person"]
           and (b=="K13.5" or r["kind"]==v["kind"]))
    eligible = r["preferred"] is not None and r["preferred"] in v["kept"]
    physical = b not in ("K10.1",None)
    return dict(**r,found=v["branch"],found_kind=v["kind"],found_anchor=v["anchor"],
                found_secondary=v["secondary"],found_person=v["person"],subject=v["subject"],
                role=role,linked=anchor,match=hit,proposed=proposed,conflict=proposed and not hit,
                reason=v["reason"],physical=physical,supported=(hit and bool(v["supported"])) if physical else None,
                unique=(hit and len(v["supported"])==1) if physical else None,
                eligible=eligible,preferred_pair=(hit and r["preferred"] in v["supported"]) if eligible else None,
                anchor_source_pair=hit and r["anchor_source"] in v["anchor_keys"],paths=v["supported"],
                source_available=r["source"] in v["kept"],applied=False)


def aggregate(rows):
    fields = ("proposed","role","linked","match","conflict","physical","supported","unique",
              "eligible","preferred_pair","anchor_source_pair","source_available")
    counts = {k:sum(r[k] is True for r in rows) for k in fields}
    return dict(total=len(rows),deferred=len(rows)-counts["proposed"],**counts)


def split(out):
    traces = {470:{},469:{},468:{}}
    for v in lines(out/"izler.jsonl"):
        n = 469 if v.pop("control_469",False) else 468 if v.pop("control_468",False) else 470
        k = v["position"]
        require(k not in traces[n],k)
        traces[n][k] = v
    return traces


def previous(out,goal,traces):
    old = split_previous()
    results = read(RUN/"result.json")
    past = read(EARLIER/"result.json")
    prior = {v["position"]:v for v in results["comparison"]["previous"]["rows"]}
    records = []
    extra = {}
    metrics = {}
    for n,data in ((469,results),(468,past)):
        require(traces[n].keys()==old[n].keys(),n)
        rows = []
        for r in data["rows"]+data["controls"]:
            k = r["position"]
            v = traces[n][k]
            z = old[n][k]
            main = r["group"]=="ana"
            if n==469:
                before = r["match"]
                hit = v["branch"]==r["branch"] and v["anchor"]==r["anchor"] and v["event"] in r["events"]
                sources = goal["event_sources"][k]
                source = hit and sources[v["event"]] in v["event_keys"]
                previous_source = before and sources[z["event"]] in z["event_keys"]
                resulting,initial = v["event"],z["event"]
            else:
                before = prior[k]["match"]
                hit = bool(r["branch"] and v["branch"]==r["branch"] and v["anchor"]==r["anchor"])
                resulting,initial = v["anchor"],z["anchor"]
                src = goal["regression_sources"].get(k)
                source = (hit and src in v["anchor_keys"]) if src else None
                previous_source = (before and src in z["anchor_keys"]) if src else None
            rows.append(dict(phase=n,position=k,raw=v["raw"],main=main,prior=before,match=hit,
                             before=initial,after=resulting,source_before=previous_source,source_pair=source,
                             same=z==v,reason=v["reason"]))
        group = [r for r in rows if r["main"]]
        controls = [r for r in rows if not r["main"]]
        tracked = {r["position"] for r in rows}
        extra[n] = [k for k in traces[n] if k not in tracked and old[n][k]!=traces[n][k]]
        metrics[str(n)] = dict(total=len(group),prior=sum(x["prior"] for x in group),
            kept=sum(x["prior"] and x["match"] for x in group),
            matched=sum(x["match"] for x in group),fixed=sum(x["match"] and not x["prior"] for x in group),
            lost=[x["position"] for x in group if x["prior"] and not x["match"]],
            source_before=sum(x["source_before"] is True for x in group),
            source_pair=sum(x["source_pair"] is True for x in group),
            source_total=sum(x["source_pair"] is not None for x in group),
            controls_same=sum(x["same"] for x in controls),controls=len(controls),extra_changed=extra[n])
        records.extend(rows)
    tsv(out/"p469.tsv",list(records[0]),[list(x.values()) for x in records])
    return dict(counts=metrics,rows=records)


def split_previous():
    old = {469:{},468:{}}
    for v in lines(RUN/"izler.jsonl"):
        old[468 if v.pop("control_468",False) else 469][v["position"]] = v
    return old


def summarize(out,checks):
    goal = read(HERE/"hedefler.json")
    traces = split(out)
    bank = traces[470]
    results = [score(r,bank[k]) for k,r in goal["items"].items()]
    main = [r for r in results if r["group"]=="ana"]
    controls = [r for r in results if r["group"]!="ana"]
    extra = {k:v for k,v in bank.items() if v["branch"] and k not in goal["items"]}
    branches = {b:aggregate([r for r in main if r["branch"]==b]) for b in goal["branches"]}
    kinds = {s:aggregate([r for r in main if r["kind"]==s]) for s in sorted({v["kind"] for v in main})}
    comp = previous(out,goal,traces)
    totals = dict(targets=len(main),main=aggregate(main),branches=branches,traces=len(bank),
                  extra=len(extra),previous=comp["counts"],false_positives=sum(r["proposed"] for r in controls))
    contrast = dict(totals=totals,extra=extra,previous=comp,by_kind=kinds,applied=False)
    tests = dict(rows=controls,checks=checks,excluded=goal["excluded"],applied=False)
    fields = ["position","raw","origin","kind","found_kind","branch","found","anchor","found_anchor",
              "secondary","found_secondary","person","found_person","subject","role","linked","match",
              "anchor_source_pair","physical","supported","unique","eligible","preferred_pair","reason"]
    for name,group in (("inceleme",main),("kontroller",controls)):
        tsv(out/(name+".tsv"),fields,[[v[f] for f in fields] for v in group])
    tsv(out/"dallar.tsv",["dal",*totals["main"]],[[b,*v.values()] for b,v in branches.items()])
    save(out/"kontroller.json",tests)
    save(out/"karsilastirma.json",contrast)
    return dict(phase="P470",source_run=RUN.name,totals=totals,rows=main,controls=controls,checks=checks,
                comparison=contrast,agent_draft=True,relation_gold=False,independent_evaluation=False,
                applied=False,training_applied=False,calibration_applied=False,production_changed=False,sealed_test_used=False)
