"""Hedefleri izler kapandıktan sonra aç. İlişki, önceki metin ve adayları ayrı say."""
from experiments.p463_yerel_bag.olcum import tsv
from .hazirla import HERE,RUN,read,lines,require
from .dosya import save


def score(r,v):
    k = r["position"]
    require(v["position"]==k and v["raw"]==r["raw"],k)
    role = bool(r["branch"] and r["branch"]==v["branch"])
    linked = role and r["anchor"]==v["anchor"]
    hit = linked and r["kind"]==v["kind"] and r["bridge"]==v["bridge"]
    local = bool(r["branch"] and all(r[f]==v["local"][f] for f in ("branch","kind","anchor","bridge")))
    eligible = r["preferred"] in v["kept"]
    cross = any(a and a.split("/")[0]!=r["code"] for a in (r["anchor"],r["bridge"]))
    return dict(**r,found=v["branch"],found_kind=v["kind"],found_anchor=v["anchor"],found_bridge=v["bridge"],
                proposed=bool(v["branch"]),role=role,linked=linked,match=hit,local=local,cross=cross,
                gain=hit and not local,loss=local and not hit,conflict=bool(v["branch"]) and not hit,
                supported=hit and bool(v["supported"]),unique=hit and len(v["supported"])==1,
                eligible=eligible,preferred_pair=(hit and r["preferred"] in v["supported"]) if eligible else None,
                paths=v["supported"],source_available=r["source"] in v["kept"],
                source_pair=hit and r["source"] in v["supported"],missing_links=v["missing_links"],
                links_available=hit and not v["missing_links"],reason=v["reason"],applied=False)


def aggregate(rows):
    fields = ("proposed","role","linked","match","conflict","local","cross","gain","loss",
              "supported","unique","eligible","preferred_pair","source_available","source_pair","links_available")
    counts = {k:sum(r[k] is True for r in rows) for k in fields}
    return dict(total=len(rows),deferred=len(rows)-counts["proposed"],**counts)


def previous(out,prior):
    old = {v["position"]:v for v in lines(RUN/"izler.jsonl") if not v.get("control_472")}
    require(old.keys()==prior.keys() and len(old)==469,"P473 birimleri")
    data = read(RUN/"result.json")
    rows = []
    for k,v in prior.items():
        require({f:z for f,z in v.items() if f!="context_hint"}==old[k],k)
    for r in data["rows"]+data["controls"]:
        k = r["position"]
        v = prior[k]
        hit = bool(r["branch"] and all(r[f]==v[f] for f in ("branch","kind","anchor","actor","person")))
        hint = v.get("context_hint",{})
        compatible = bool(hint and all(r[f]==hint[f] for f in ("branch","person","anchor")))
        require(hit==r["match"],k)
        rows.append(dict(position=k,raw=r["raw"],group=r["group"],branch=r["branch"],found=v["branch"],
                         prior=r["match"],match=hit,eligible=r["eligible"],preferred_pair=r["preferred_pair"],
                         hint=hint.get("branch"),hint_anchor=hint.get("anchor"),compatible=compatible,
                         missing_tag=bool(r["branch"] and not r["tag_available"]),past=v["past"]))
    tracked = {r["position"] for r in rows}
    counts = dict(kept=sum(x["match"] for x in rows),preferred=sum(x["preferred_pair"] is True for x in rows),
                  hints=sum(bool(x["hint"]) for x in rows),partial=sum(x["compatible"] and not x["match"] for x in rows),
                  missing=sum(x["missing_tag"] for x in rows),extra_hints=[k for k,v in prior.items()
                  if k not in tracked and v.get("context_hint")],negative_hints=sum(bool(r["hint"]) for r in rows if r["group"]!="ana"))
    tsv(out/"p473.tsv",list(rows[0]),[list(x.values()) for x in rows])
    return dict(counts=counts,rows=rows)


def summarize(out,checks):
    goal = read(HERE/"hedefler.json")
    bank,prior = {},{}
    for v in lines(out/"izler.jsonl"):
        (prior if v.pop("control_473",False) else bank)[v["position"]] = v
    results = [score(r,bank[k]) for k,r in goal["items"].items()]
    main = [r for r in results if r["group"]=="ana"]
    controls = [r for r in results if r["group"]!="ana"]
    extra = {k:v for k,v in bank.items() if v["branch"] and k not in goal["items"]}
    branches = {b:aggregate([r for r in main if r["branch"]==b]) for b in goal["branches"]}
    comp = previous(out,prior)
    totals = dict(targets=len(main),main=aggregate(main),branches=branches,traces=len(bank),
                  extra=len(extra),previous=comp["counts"],cross=aggregate([r for r in main if r["cross"]]),
                  direct=aggregate([r for r in controls if r["group"]=="açık tamlayan"]),
                  false_positives=sum(r["proposed"] for r in controls if r["group"]=="karşı"))
    contrast = dict(totals=totals,extra=extra,previous=comp,applied=False)
    tests = dict(rows=controls,checks=checks,excluded=goal["excluded"],applied=False)
    fields = ["position","raw","group","origin","kind","found_kind","branch","found","anchor","found_anchor",
              "bridge","found_bridge","role","linked","match","cross","local","gain","loss","missing_links",
              "links_available","supported","unique","eligible","preferred_pair","source_available","source_pair","reason"]
    for name,group in (("inceleme",main),("kontroller",controls)):
        tsv(out/(name+".tsv"),fields,[[v[f] for f in fields] for v in group])
    tsv(out/"dallar.tsv",["dal",*totals["main"]],[[b,*v.values()] for b,v in branches.items()])
    save(out/"kontroller.json",tests)
    save(out/"karsilastirma.json",contrast)
    return dict(phase="P474",source_run=RUN.name,totals=totals,rows=main,controls=controls,checks=checks,
                comparison=contrast,agent_draft=True,relation_gold=False,independent_evaluation=False,
                applied=False,training_applied=False,calibration_applied=False,production_changed=False,sealed_test_used=False)
