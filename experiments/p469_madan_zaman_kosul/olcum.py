"""Görev, yakın bağ, eylem, fiziksel yol ve önceki sonuçları ayrı ölç."""
from experiments.p463_yerel_bag.olcum import tsv
from .hazirla import HERE,RUN,read,lines,require
from .dosya import save


def score(item,v):
    k = item["position"]
    require(v["raw"]==item["raw"] and v["position"]==k,k)
    role = item["branch"]==v["branch"]
    local = role and item["anchor"]==v["anchor"]
    hit = local and v["event"] in item["events"]
    pref,src = item["preferred"],item["source"]
    return dict(**item,found=v["branch"],found_anchor=v["anchor"],found_event=v["event"],
                proposed=v["branch"] is not None,role=role,local=local,match=hit,
                conflict=bool(v["branch"] and not hit),reason=v["reason"],frame=v["frame"],
                candidates=len(v["kept"]),paths=v["supported"],supported=hit and bool(v["supported"]),
                eligible=pref in v["kept"],preferred_pair=(hit and pref in v["supported"]) if pref in v["kept"] else None,
                source_available=src in v["kept"],source_pair=(hit and src in v["supported"]) if src in v["kept"] else None,
                unique=hit and len(v["supported"])==1,applied=False)


def aggregate(rows):
    fields = ("proposed","role","local","match","conflict","eligible","preferred_pair","source_available",
              "source_pair","supported","unique")
    counts = {k:sum(v[k] is True for v in rows) for k in fields}
    return dict(total=len(rows),deferred=len(rows)-counts["proposed"],**counts)


def previous(out,goal,prior):
    old = {x["position"]:x for x in lines(RUN/"izler.jsonl") if not x.get("control_467")}
    require(len(old)==len(prior)==2768 and old.keys()==prior.keys(),"P468 birimleri")
    result = read(RUN/"result.json")
    rows = []
    for r in result["rows"]+result["controls"]:
        k = r["position"]
        v = prior[k]
        hit = bool(r["branch"] and r["branch"]==v["branch"] and r["anchor"]==v["anchor"])
        group = ("kontrol" if not r["branch"] else "uyum" if r["match"] else
                 "uyuşmazlık" if r["conflict"] else "erteleme")
        rows.append(dict(position=k,raw=r["raw"],group=group,branch=r["branch"],found=v["branch"],
                         anchor=r["anchor"],before=old[k]["anchor"],after=v["anchor"],match=hit,
                         same=v==old[k],supported=hit and bool(v["supported"]),
                         preferred_pair=hit and r["preferred"] in v["supported"],reason=v["reason"]))
    ids = {v["position"] for v in rows}
    def count(group,key):
        return sum(x[key] for x in rows if x["group"]==group)
    main = [v for v in rows if v["group"]!="kontrol"]
    changes = [k for k in prior if k not in ids and old[k]!=prior[k]]
    counts = dict(kept=count("uyum","match"),unchanged=count("uyum","same"),
                  fixed=count("uyuşmazlık","match"),resolved=count("erteleme","match"),
                  matched=sum(x["match"] for x in main),supported=sum(x["supported"] for x in main),
                  controls_same=count("kontrol","same"),extra_changed=changes,
                  regressions=[x["position"] for x in main if x["group"]=="uyum" and not x["match"]],
                  changed_wrong=[x["position"] for x in main if not x["same"] and not x["match"]])
    tsv(out/"p468.tsv",list(rows[0]),[list(v.values()) for v in rows])
    return dict(counts=counts,rows=rows)


def summarize(out,checks):
    goal = read(HERE/"hedefler.json")
    traces,prior = {},{}
    for v in lines(out/"izler.jsonl"):
        if v.pop("control_468",False):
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
                  traces=len(traces),extra=len(extra),previous=comp["counts"],control=aggregate(controls))
    by_kind = {k:aggregate([v for v in main if v["kind"]==k]) for k in sorted({v["kind"] for v in main})}
    contrast = dict(totals=totals,extra=extra,previous=comp,by_kind=by_kind,applied=False)
    tests = dict(rows=controls,checks=checks,excluded=goal["excluded"],applied=False)
    fields = ["position","raw","origin","kind","branch","found","anchor","found_anchor","events","found_event","frame","reason",
              "role","local","match","candidates","supported","eligible","preferred_pair","source_available",
              "source_pair","unique"]
    for name,group in (("inceleme",main),("kontroller",controls)):
        tsv(out/(name+".tsv"),fields,[[v[f] for f in fields] for v in group])
    tsv(out/"dallar.tsv",["dal",*totals["main"]],[[b,*v.values()] for b,v in branches.items()])
    save(out/"kontroller.json",tests)
    save(out/"karsilastirma.json",contrast)
    return dict(phase="P469",source_run=RUN.name,totals=totals,rows=main,controls=controls,checks=checks,
                comparison=contrast,agent_draft=True,relation_gold=False,independent_evaluation=False,
                applied=False,training_applied=False,calibration_applied=False,production_changed=False,sealed_test_used=False)
