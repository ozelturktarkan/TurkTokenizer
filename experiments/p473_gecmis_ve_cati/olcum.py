"""Kip, çatı, kişi, katılımcı adresleri ve desteklenen yollar ayrı sayılır."""
from experiments.p453_arac_adi.bag import unpack
from experiments.p463_yerel_bag.olcum import tsv
from .hazirla import HERE,RUN,read,lines,require
from .dosya import save


def score(r,v):
    k = r["position"]
    require(v["position"]==k and v["raw"]==r["raw"],k)
    proposed = v["branch"] is not None
    role = bool(r["branch"] and r["branch"]==v["branch"])
    linked = role and r["anchor"]==v["anchor"]
    hit = linked and all(r[f]==v[f] for f in ("actor","person","kind"))
    eligible = r["preferred"] in v["kept"]
    tags = {"K09.4":"TAM_PAST","K17.1":"VOICE_CAUS","K17.2":"VOICE_PASS","K17.3":"VOICE_REFL"}
    available = bool(r["branch"] and any(tags[r["branch"]] in unpack(x)[2] for x in v["kept"]))
    return dict(**r,found=v["branch"],found_kind=v["kind"],found_anchor=v["anchor"],found_actor=v["actor"],
                found_person=v["person"],role=role,linked=linked,match=hit,proposed=proposed,
                conflict=proposed and not hit,reason=v["reason"],supported=hit and bool(v["supported"]),
                unique=hit and len(v["supported"])==1,eligible=eligible,
                preferred_pair=(hit and r["preferred"] in v["supported"]) if eligible else None,
                paths=v["supported"],source_available=r["source"] in v["kept"],
                source_pair=hit and r["source"] in v["supported"],tag_available=available,
                technical_present=r["technical"] in v["kept"],missing_links=v["missing_links"],
                links_available=hit and not v["missing_links"],past_found=v["past"],
                past_pair=r["past"] and r["preferred"] in v["past_keys"],
                joint=hit and r["past"] and r["preferred"] in v["past_keys"] and r["preferred"] in v["supported"],
                applied=False)


def aggregate(rows):
    fields = ("proposed","role","linked","match","conflict","supported","unique",
              "eligible","preferred_pair","source_available","source_pair","tag_available","links_available",
              "past","past_found","past_pair","joint")
    counts = {k:sum(r[k] is True for r in rows) for k in fields}
    return dict(total=len(rows),deferred=len(rows)-counts["proposed"],**counts)


def previous(out,prior):
    old = {v["position"]:v for v in lines(RUN/"izler.jsonl") if not v.get("control_471")}
    require(old.keys()==prior.keys() and len(old)==723,"P472 kayıtları")
    results = read(RUN/"result.json")
    rows = []
    for r in results["rows"]+results["controls"]:
        k = r["position"]
        v = prior[k]
        hit = bool(r["branch"] and all(r[f]==v[f] for f in ("branch","kind","anchor","owner")))
        partial = bool(r["owner"] and r["owner"]==v.get("partial_owner") and r["anchor"]==v.get("partial_anchor"))
        rows.append(dict(position=k,raw=v["raw"],group=r["group"],branch=r["branch"],found=v["branch"],
                         prior=r["match"],match=hit,same=old[k]==v,reason=v["reason"],anchor=v["anchor"],
                         partial=partial,partial_owner=v.get("partial_owner"),partial_anchor=v.get("partial_anchor"),
                         eligible=r["eligible"],preferred_pair=hit and r["preferred"] in v["supported"]))
    tracked = {r["position"] for r in rows}
    main = [r for r in rows if r["group"]=="ana"]
    controls = [r for r in rows if r["group"]=="K16.2"]
    counts = dict(kept=sum(x["prior"] and x["match"] for x in main),
        matched=sum(x["match"] for x in main),fixed=sum(x["match"] and not x["prior"] for x in main),
        lost=[x["position"] for x in main if x["prior"] and not x["match"]],
        preferred_pair=sum(x["preferred_pair"] for x in main),partial=sum(x["partial"] for x in main),
        deferred=sum(not x["found"] for x in main),
        future=sum(x["match"] for x in controls),future_kept=sum(x["prior"] and x["match"] for x in controls),
        negative_proposed=sum(bool(x["found"]) for x in rows if x["group"]=="karşı"),
        extra_changed=[k for k in prior if k not in tracked and old[k]!=prior[k]],
        extra_after=sum(bool(v["branch"]) for k,v in prior.items() if k not in tracked))
    tsv(out/"p472.tsv",list(rows[0]),[list(x.values()) for x in rows])
    return dict(counts=counts,rows=rows)


def summarize(out,checks):
    goal = read(HERE/"hedefler.json")
    bank,prior = {},{}
    for v in lines(out/"izler.jsonl"):
        (prior if v.pop("control_472",False) else bank)[v["position"]] = v
    results = [score(r,bank[k]) for k,r in goal["items"].items()]
    main = [r for r in results if r["group"]=="ana"]
    controls = [r for r in results if r["group"]!="ana"]
    extra = {k:v for k,v in bank.items() if (v["branch"] or v["past"]) and k not in goal["items"]}
    branches = {b:aggregate([r for r in main if r["branch"]==b]) for b in goal["branches"]}
    kinds = {s:aggregate([r for r in main if r["kind"]==s]) for s in sorted({v["kind"] for v in main})}
    comp = previous(out,prior)
    totals = dict(targets=len(main),main=aggregate(main),branches=branches,traces=len(bank),
                  extra=len(extra),previous=comp["counts"],past=aggregate([r for r in main if r["past"]]),
                  overlap=aggregate([r for r in main if r["past"] and r["branch"]!="K09.4"]),
                  false_positives=sum(r["proposed"] or r["past_found"] for r in controls),
                  unexpected_past=sum(r["past_found"] and not r["past"] for r in main))
    contrast = dict(totals=totals,extra=extra,previous=comp,by_kind=kinds,applied=False)
    tests = dict(rows=controls,checks=checks,excluded=goal["excluded"],applied=False)
    fields = ["position","raw","group","origin","kind","found_kind","branch","found","anchor","found_anchor",
              "actor","found_actor","person","found_person","role","linked","match","missing_links",
              "links_available","tag_available","supported","unique","eligible","preferred_pair",
              "source_available","source_pair","technical_present","past","past_found","past_pair","joint","reason"]
    for name,group in (("inceleme",main),("kontroller",controls)):
        tsv(out/(name+".tsv"),fields,[[v[f] for f in fields] for v in group])
    tsv(out/"dallar.tsv",["dal",*totals["main"]],[[b,*v.values()] for b,v in branches.items()])
    save(out/"kontroller.json",tests)
    save(out/"karsilastirma.json",contrast)
    return dict(phase="P473",source_run=RUN.name,totals=totals,rows=main,controls=controls,checks=checks,
                comparison=contrast,agent_draft=True,relation_gold=False,independent_evaluation=False,
                applied=False,training_applied=False,calibration_applied=False,production_changed=False,sealed_test_used=False)
