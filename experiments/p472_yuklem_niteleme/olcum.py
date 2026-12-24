"""Sabit beklentileri ancak izler yazıldıktan sonra ölç."""
from experiments.p463_yerel_bag.olcum import tsv
from .hazirla import HERE,RUN,read,lines,require
from .dosya import save


def score(r,v):
    k = r["position"]
    require(v["position"]==k and v["raw"]==r["raw"],k)
    proposed = v["branch"] is not None
    role = bool(r["branch"] and r["branch"]==v["branch"])
    linked = role and r["anchor"]==v["anchor"]
    hit = linked and r["kind"]==v["kind"] and r["owner"]==v["owner"]
    eligible = r["preferred"] in v["kept"]
    source_link = hit and r["anchor_source"] in v["anchor_keys"] and (
        not r["owner"] or r["owner_source"] in v["owner_keys"])
    return dict(**r,found=v["branch"],found_kind=v["kind"],found_anchor=v["anchor"],found_owner=v["owner"],
                role=role,linked=linked,match=hit,proposed=proposed,conflict=proposed and not hit,
                reason=v["reason"],supported=hit and bool(v["supported"]),unique=hit and len(v["supported"])==1,
                eligible=eligible,preferred_pair=(hit and r["preferred"] in v["supported"]) if eligible else None,
                anchor_source_pair=source_link,paths=v["supported"],source_available=r["source"] in v["kept"],
                source_pair=hit and r["source"] in v["supported"],applied=False)


def aggregate(rows):
    fields = ("proposed","role","linked","match","conflict","supported","unique",
              "eligible","preferred_pair","anchor_source_pair","source_available","source_pair")
    counts = {k:sum(r[k] is True for r in rows) for k in fields}
    return dict(total=len(rows),deferred=len(rows)-counts["proposed"],**counts)


def previous(out,prior):
    old = {v["position"]:v for v in lines(RUN/"izler.jsonl") if not v.get("control_470")}
    require(old.keys()==prior.keys() and len(old)==525,"P471 kayıtları")
    results = read(RUN/"result.json")
    rows = []
    for r in results["rows"]+results["controls"]:
        k = r["position"]
        v = prior[k]
        hit = bool(r["branch"] and all(r[f]==v[f] for f in ("branch","kind","anchors")))
        rows.append(dict(position=k,raw=v["raw"],group=r["group"],branch=r["branch"],found=v["branch"],
                         prior=r["match"],match=hit,same=old[k]==v,reason=v["reason"],
                         partial=v.get("partial_anchors")==r["anchors"] and bool(r["anchors"]),
                         missing_head=v.get("missing_head")))
    tracked = {r["position"] for r in rows}
    main = [r for r in rows if r["group"]=="ana"]
    counts = dict(kept=sum(x["prior"] and x["match"] for x in main),
        matched=sum(x["match"] for x in main),fixed=sum(x["match"] and not x["prior"] for x in main),
        lost=[x["position"] for x in main if x["prior"] and not x["match"]],
        partial=sum(x["partial"] for x in main),
        deferred=sum(not x["found"] for x in main),
        controls_same=sum(x["same"] for x in rows if x["group"]!="ana"),
        calib=sum(x["match"] for x in rows if x["group"]=="CALIB"),
        negative_proposed=sum(bool(x["found"]) for x in rows if x["group"]=="karşı"),
        extra_changed=[k for k in prior if k not in tracked and old[k]!=prior[k]])
    tsv(out/"p471.tsv",list(rows[0]),[list(x.values()) for x in rows])
    return dict(counts=counts,rows=rows)


def summarize(out,checks):
    goal = read(HERE/"hedefler.json")
    bank,prior = {},{}
    for v in lines(out/"izler.jsonl"):
        (prior if v.pop("control_471",False) else bank)[v["position"]] = v
    results = [score(r,bank[k]) for k,r in goal["items"].items()]
    main = [r for r in results if r["group"]=="ana"]
    controls = [r for r in results if r["group"]!="ana"]
    future = [r for r in controls if r["group"]=="K16.2"]
    extra = {k:v for k,v in bank.items() if v["branch"] and k not in goal["items"]}
    branches = {b:aggregate([r for r in main if r["branch"]==b]) for b in goal["branches"]}
    kinds = {s:aggregate([r for r in main if r["kind"]==s]) for s in sorted({v["kind"] for v in main})}
    comp = previous(out,prior)
    totals = dict(targets=len(main),main=aggregate(main),branches=branches,traces=len(bank),
                  extra=len(extra),previous=comp["counts"],k162=aggregate(future),
                  p445=aggregate([r for r in future if r["p445"]]),
                  false_positives=sum(r["proposed"] for r in controls if r["group"]=="karşı"))
    contrast = dict(totals=totals,extra=extra,previous=comp,by_kind=kinds,applied=False)
    tests = dict(rows=controls,checks=checks,excluded=goal["excluded"],applied=False)
    fields = ["position","raw","group","origin","kind","found_kind","branch","found","anchor","found_anchor",
              "owner","found_owner","p445","role","linked","match","anchor_source_pair","supported","unique",
              "eligible","preferred_pair","source_available","source_pair","reason"]
    for name,group in (("inceleme",main),("kontroller",controls)):
        tsv(out/(name+".tsv"),fields,[[v[f] for f in fields] for v in group])
    tsv(out/"dallar.tsv",["dal",*totals["main"]],[[b,*v.values()] for b,v in branches.items()])
    save(out/"kontroller.json",tests)
    save(out/"karsilastirma.json",contrast)
    return dict(phase="P472",source_run=RUN.name,totals=totals,rows=main,controls=controls,checks=checks,
                comparison=contrast,agent_draft=True,relation_gold=False,independent_evaluation=False,
                applied=False,training_applied=False,calibration_applied=False,production_changed=False,sealed_test_used=False)
