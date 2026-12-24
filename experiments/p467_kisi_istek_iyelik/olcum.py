"""Hedefler ve önceki tercihler yalnız ölçüm aşamasında okunur."""
from experiments.p463_yerel_bag.olcum import tsv
from .hazirla import HERE, RUN, read, lines, require
from .dosya import save


def score(item,v):
    require(item["raw"]==v["raw"],item["position"])
    expected = item["branch"]
    hit = bool(expected and v["branch"]==expected and
               (item["anchor"] is None or v["anchor"]==item["anchor"]))
    available = bool(set(item["preferred"]) & set(v["kept"]))
    return dict(**item, found=v["branch"], found_anchor=v["anchor"], reason=v["reason"],
                paths=v["supported"], candidates=len(v["kept"]), proposed=v["branch"] is not None,
                match=hit, conflict=bool(v["branch"] and not hit), eligible=available,
                preferred_pair=(hit and bool(set(item["preferred"]) & set(v["supported"]))) if available else None,
                source_supported=(item["source"] in v["supported"]) if item["source"] in v["kept"] else None,
                unique=hit and len(v["supported"])==1, applied=False)


def aggregate(rows):
    counts = {key:sum(v[key] is True for v in rows) for key in
              ("proposed","match","conflict","eligible","preferred_pair","unique")}
    return dict(total=len(rows),deferred=len(rows)-counts["proposed"],**counts)


def previous(out,goal,archive):
    data = read(RUN/"result.json")
    all_items = data["rows"]+data["controls"]
    old = {v["position"]:v for v in lines(RUN/"izler.jsonl")}
    require(old.keys()==archive.keys() and len(old)==187,"P466 kayıtları")
    refs = {v["position"]:v for v in all_items}
    rows = []
    for k,v in refs.items():
        z = archive[k]
        def matches(link):
            return bool(link and all(link[f]==v[f] for f in ("branch","anchor","members","span")))
        link = z["after"]
        hit = matches(link)
        require(z["before"]==v["relation"] and matches(z["before"])==v["match"],k)
        rows.append(dict(position=k,raw=v["raw"],group=v["group"],branch=v["branch"],expected=v["anchor"],
                         before=(z["before"] or {}).get("anchor"),after=(link or {}).get("anchor"),
                         prior=v["match"],match=hit,proposed=bool(link),same=z["same"],
                         supported=hit and bool(z["supported"]),paths=z["supported"]))
    main = [v for v in rows if v["group"]=="ana"]
    keep = [v for v in main if v["position"] in goal["preserve_466"]]
    retry = [v for v in main if v["position"] in goal["recheck_466"]]
    other = [v for v in rows if v["group"]!="ana"]
    require((len(keep),len(retry),len(other))==(12,2,6),"P466 bölümleri")
    counts = dict(kept=sum(v["same"] and v["match"] for v in keep),fixed=sum(v["match"] for v in retry),
                  matched=sum(v["match"] for v in main),supported=sum(v["supported"] for v in main),
                  controls_same=sum(v["same"] for v in other),
                  extra_changed=[k for k,v in archive.items() if k not in refs and not v["same"]])
    fields = ["position","raw","group","branch","expected","before","after","prior","match","same","supported"]
    tsv(out/"p466.tsv",fields,[[v[f] for f in fields] for v in rows])
    return dict(rows=rows,counts=counts)


def summarize(out,checks):
    goal = read(HERE/"hedefler.json")
    traces,archive = {},{}
    for v in lines(out/"izler.jsonl"):
        (archive if v.get("control_466") else traces)[v["position"]] = v
    records = [score(item,traces[k]) for k,item in goal["items"].items()]
    main = [v for v in records if v["group"]=="ana"]
    controls = [v for v in records if v["group"]!="ana"]
    comp = previous(out,goal,archive)
    by = {b:aggregate([v for v in main if v["branch"]==b]) for b in goal["branches"]}
    extra = {k:v for k,v in traces.items() if k not in goal["items"] and v["branch"]}
    totals = dict(targets=len(main),main=aggregate(main),branches=by,traces=len(traces),
                  false_positive=sum(v["proposed"] for v in controls if v["group"]=="karsit"),
                  implicit=next(v["preferred_pair"] for v in controls if v["group"]=="ortuk"),
                  extra=len(extra),previous=comp["counts"])
    contrast = dict(totals=totals,extra=extra,previous=comp,applied=False)
    tests = dict(rows=controls,checks=checks,applied=False)
    fields = ["position","raw","phase","group","branch","found","anchor","found_anchor","reason","match",
              "candidates","eligible","preferred_pair","source_supported","unique"]
    for name,group in (("inceleme",main),("kontroller",controls)):
        tsv(out/(name+".tsv"),fields,[[v[f] for f in fields] for v in group])
    tsv(out/"dallar.tsv",["dal",*totals["main"]],[[b,*v.values()] for b,v in by.items()])
    save(out/"kontroller.json",tests)
    save(out/"karsilastirma.json",contrast)
    return dict(phase="P467",source_run=RUN.name,totals=totals,rows=main,controls=controls,checks=checks,
                comparison=contrast,agent_draft=True,relation_gold=False,independent_evaluation=False,
                applied=False,training_applied=False,calibration_applied=False,production_changed=False,sealed_test_used=False)
