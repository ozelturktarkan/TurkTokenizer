"""İlişki ve fiziksel desteği ayrı say. Eski CALIB örnekleri ana paydaya girmez."""
from experiments.p463_yerel_bag.olcum import tsv
from .hazirla import HERE,RUN,read,lines,require
from .dosya import save


def score(r,v):
    k = r["position"]
    require(v["position"]==k and v["raw"]==r["raw"],k)
    b = r["branch"]
    proposed = v["branch"] is not None
    role = bool(b and b==v["branch"])
    linked = role and r["anchors"]==v["anchors"]
    hit = linked and r["kind"]==v["kind"]
    eligible = r["preferred"] is not None and r["preferred"] in v["kept"]
    physical = b in ("K01.2","K15.4")
    sources = r["anchor_sources"]
    have = bool(sources) and all(sources)
    return dict(**r,found=v["branch"],found_kind=v["kind"],found_anchors=v["anchors"],
                role=role,linked=linked,match=hit,proposed=proposed,conflict=proposed and not hit,
                reason=v["reason"],physical=physical,supported=(hit and bool(v["supported"])) if physical else None,
                unique=(hit and len(v["supported"])==1) if physical else None,
                eligible=eligible,preferred_pair=(hit and r["preferred"] in v["supported"]) if eligible else None,
                anchor_source_pair=(hit and all(x in keys for x,keys in zip(sources,v["anchor_keys"]))) if have else None,
                paths=v["supported"],source_available=r["source"] in v["kept"],applied=False)


def aggregate(rows):
    fields = ("proposed","role","linked","match","conflict","physical","supported","unique",
              "eligible","preferred_pair","anchor_source_pair","source_available")
    counts = {k:sum(r[k] is True for r in rows) for k in fields}
    return dict(total=len(rows),deferred=len(rows)-counts["proposed"],**counts)


def old_bank():
    return {v["position"]:v for v in lines(RUN/"izler.jsonl")
            if not v.get("control_468") and not v.get("control_469")}


def previous(out,goal,prior):
    old = old_bank()
    require(old.keys()==prior.keys() and len(old)==717,"P470 kayıtları")
    results = read(RUN/"result.json")
    records = []
    for r in results["rows"]+results["controls"]:
        k = r["position"]
        v = prior[k]
        hit = bool(r["branch"] and r["branch"]==v["branch"] and r["anchor"]==v["anchor"]
                   and r["person"]==v["person"] and r["secondary"]==v["secondary"]
                   and (r["branch"]=="K13.5" or r["kind"]==v["kind"]))
        records.append(dict(position=k,raw=v["raw"],group=r["group"],branch=r["branch"],found=v["branch"],
                       prior=r["match"],match=hit,same=old[k]==v,anchor=v["anchor"],person=v["person"],
                       preferred_pair=(hit and r["preferred"] in v["supported"]) if r["eligible"] else None,
                       reason=v["reason"]))
    tracked = {r["position"] for r in records}
    group = [r for r in records if r["group"]=="ana"]
    controls = [r for r in records if r["group"]!="ana"]
    extra = {k:dict(before=old[k],after=prior[k],source=src,
                    source_before=src in old[k]["supported"],source_after=src in prior[k]["supported"])
             for k,src in goal["extra_sources"].items()}
    counts = dict(kept=sum(x["prior"] and x["match"] for x in group),
        matched=sum(x["match"] for x in group),fixed=sum(x["match"] and not x["prior"] for x in group),
        lost=[x["position"] for x in group if x["prior"] and not x["match"]],
        controls_same=sum(x["same"] for x in controls),controls_proposed=sum(bool(x["found"]) for x in controls),
        preferred_pair=sum(x["preferred_pair"] is True for x in group),
        extra_changed=[k for k in prior if k not in tracked and old[k]!=prior[k]])
    tsv(out/"p470.tsv",list(records[0]),[list(x.values()) for x in records])
    return dict(counts=counts,rows=records,extra=extra)


def summarize(out,checks):
    goal = read(HERE/"hedefler.json")
    bank,prior = {},{}
    for v in lines(out/"izler.jsonl"):
        (prior if v.pop("control_470",False) else bank)[v["position"]] = v
    results = [score(r,bank[k]) for k,r in goal["items"].items()]
    main = [r for r in results if r["group"]=="ana"]
    controls = [r for r in results if r["group"]!="ana"]
    calib = [r for r in controls if r["group"]=="CALIB"]
    extra = {k:v for k,v in bank.items() if v["branch"] and k not in goal["items"]}
    branches = {b:aggregate([r for r in main if r["branch"]==b]) for b in goal["branches"]}
    kinds = {s:aggregate([r for r in main if r["kind"]==s]) for s in sorted({v["kind"] for v in main})}
    comp = previous(out,goal,prior)
    totals = dict(targets=len(main),main=aggregate(main),branches=branches,traces=len(bank),
                  extra=len(extra),previous=comp["counts"],calib=aggregate(calib),
                  false_positives=sum(r["proposed"] for r in controls if r["group"]=="karşı"))
    contrast = dict(totals=totals,extra=extra,previous=comp,by_kind=kinds,applied=False)
    tests = dict(rows=controls,checks=checks,excluded=goal["excluded"],applied=False)
    fields = ["position","raw","group","kind","found_kind","branch","found","anchors","found_anchors",
              "role","linked","match","anchor_source_pair","physical","supported","unique","eligible","preferred_pair","reason"]
    for name,group in (("inceleme",main),("kontroller",controls)):
        tsv(out/(name+".tsv"),fields,[[v[f] for f in fields] for v in group])
    tsv(out/"dallar.tsv",["dal",*totals["main"]],[[b,*v.values()] for b,v in branches.items()])
    save(out/"kontroller.json",tests)
    save(out/"karsilastirma.json",contrast)
    return dict(phase="P471",source_run=RUN.name,totals=totals,rows=main,controls=controls,checks=checks,
                comparison=contrast,agent_draft=True,relation_gold=False,independent_evaluation=False,
                applied=False,training_applied=False,calibration_applied=False,production_changed=False,sealed_test_used=False)
