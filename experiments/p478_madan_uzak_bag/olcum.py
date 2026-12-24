"""Puanlama hedefleri yalnız tarama kapandıktan sonra açılır."""
from experiments.p463_yerel_bag.olcum import tsv
from .hazirla import HERE,RUN,BANK,read,lines,require
from .dosya import save

MODES = ("old","local","full")


def score(r,t):
    require(r["raw"]==t["raw"] and r["position"]==t["position"],r["position"])
    row = dict(r)
    for mode in MODES:
        v = t[mode]
        match = bool(r["branch"] and r["branch"]==v["branch"] and r["anchor"]==v["anchor"] and v["event"] in r["events"])
        row[mode]=dict(found=v["branch"],head=v["anchor"],event=v["event"],match=match,reason=v["reason"],
            conflict=bool(v["branch"] and not match),deferred=not v["branch"],paths=v["supported"],
            preferred=bool(match and r["preferred"] and r["preferred"] in v["supported"]),
            source_pair=bool(match and r["source"] in v["supported"]),
            unique=match and len(v["supported"])==1)
    require(row["old"]["match"]==r["old_match"] and row["old"]["head"]==r["old_anchor"] and row["old"]["found"]==r["old_branch"],r["position"])
    return row


def counts(rows):
    results = {}
    for mode in MODES:
        scores = [r[mode] for r in rows]
        won = [r["position"] for r in rows if r[mode]["match"] and not r["old_match"]]
        lost = [r["position"] for r in rows if r["old_match"] and not r[mode]["match"]]
        results[mode]=dict(total=len(rows),**{f:sum(z[f] for z in scores) for f in
                           ("match","conflict","deferred","preferred","source_pair","unique")},won=won,lost=lost)
    return results


def check_gaps(spec):
    observed = {}
    for n in {r["package"] for r in spec}:
        observed[n] = {u["address"]:u for x in lines(BANK[n]/"birimler.jsonl") for u in x["units"]}
    rows = []
    for r in spec:
        data = observed[r["package"]]
        v = data[r["address"]]
        require(v["word"] and v["complete"] and data[r["position"]]["raw"]==r["raw"],r["address"])
        if r["kind"]=="baş":
            missing = not v["keys"]
        else:
            require(r["preferred"] and v["keys"],r["position"])
            missing = r["preferred"] not in v["keys"]
        rows.append(dict(r,token=v["raw"],candidates=len(v["keys"]),keys=v["keys"],missing=missing))
    return rows


def summarize(out,checks):
    goal = read(HERE/"hedefler.json")
    bank = {v["position"]:v for v in lines(out/"izler.jsonl")}
    rows = [score(r,bank[k]) for k,r in goal["items"].items()]
    main = [r for r in rows if r["group"]!="kontrol"]
    controls = [r for r in rows if r["group"]=="kontrol"]
    gaps = check_gaps(goal["gaps"])
    extra = []
    for k,t in bank.items():
        if k in goal["items"] or not t["raw"].lower().endswith(("madan","meden")):
            continue
        extra.append(dict(position=k,raw=t["raw"],probe=t["probe"],prior=t["old"]["branch"],
                          now=t["full"]["branch"],head=t["full"]["anchor"],reason=t["full"]["reason"],
                          change=t["old"]!=t["full"]))
    totals = dict(main=counts(main),other=counts(controls),
                  k13=counts([r for r in main if r["branch"]=="K13.3"]),
                  probes=sum(r["probe"] for r in extra),probe_links=sum(bool(r["now"]) for r in extra if r["probe"]),
                  extra=len(extra),changed=sum(r["change"] for r in extra if not r["probe"]),
                  traces=len(bank),missing_heads=sum(r["missing"] for r in gaps if r["kind"]=="baş"),
                  missing_paths=sum(r["missing"] for r in gaps if r["kind"]=="çatı"))
    fields = ["position","raw","group","branch","anchor","events"]
    metrics = ["found","head","event","match","preferred","source_pair","unique","reason"]
    header = fields+[m+"_"+f for m in MODES for f in metrics]
    for file,group in (("inceleme",main),("kontroller",controls),("acik",[r for r in main if not r["full"]["match"]])):
        tsv(out/(file+".tsv"),header,[[r[f] for f in fields]+[r[m][f] for m in MODES for f in metrics] for r in group])
    for file,group in (("ek_oneriler",extra),("aday_eksikleri",gaps)):
        fields = list(group[0])
        tsv(out/(file+".tsv"),fields,[[r[f] for f in fields] for r in group])
    comparison = dict(totals=totals,extra=extra,gaps=gaps,applied=False)
    save(out/"karsilastirma.json",comparison)
    save(out/"kontroller.json",dict(rows=controls,checks=checks,excluded=goal["excluded"],applied=False))
    return dict(phase="P478",source_run=RUN.name,totals=totals,checks=checks,rows=main,controls=controls,
        comparison=comparison,agent_draft=True,relation_gold=False,independent_evaluation=False,
        applied=False,training_applied=False,calibration_applied=False,production_changed=False,sealed_test_used=False)
