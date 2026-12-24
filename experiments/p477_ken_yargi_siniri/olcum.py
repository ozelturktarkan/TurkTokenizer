"""Puanlama hedefleri yalnız tarama kapandıktan sonra açılır."""
from experiments.p463_yerel_bag.olcum import tsv
from .hazirla import HERE,RUN,read,lines,require
from .dosya import save

MODES = ("old","local","full")


def score(r,t):
    require(r["raw"]==t["raw"] and r["position"]==t["position"],r["position"])
    row = dict(r)
    for mode in MODES:
        v = t[mode]
        match = bool(r["branch"] and r["branch"]==v["branch"] and r["anchor"]==v["anchor"])
        row[mode]=dict(found=v["branch"],head=v["anchor"],match=match,reason=v["reason"],
            conflict=bool(v["branch"] and not match),deferred=not v["branch"],paths=v["supported"],
            preferred=bool(match and r["preferred"] and r["preferred"] in v["supported"]),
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
                           ("match","conflict","deferred","preferred","unique")},won=won,lost=lost)
    return results


def summarize(out,checks):
    goal = read(HERE/"hedefler.json")
    bank = {v["position"]:v for v in lines(out/"izler.jsonl")}
    rows = [score(r,bank[k]) for k,r in goal["items"].items()]
    main = [r for r in rows if r["branch"]=="K12.1"]
    controls = [r for r in rows if r["branch"]!="K12.1"]
    extra = []
    for k,t in bank.items():
        if k not in goal["items"] and any(t[m]["branch"] for m in MODES):
            extra.append(dict(position=k,raw=t["raw"],prior=t["old"]["branch"],now=t["full"]["branch"],
                         previous=t["old"]["anchor"],head=t["full"]["anchor"],change=t["old"]!=t["full"]))
    totals = dict(main=counts(main),other=counts([r for r in controls if r["group"]=="diğer"]),
                  regression=counts([r for r in main if r["group"]=="kayıp"]),
                  remaining=counts([r for r in main if r["group"]=="açık"]),
                  cross=counts([r for r in main if r["kind"]=="next_record"]),
                  control_proposed=any(r["full"]["found"] for r in controls if r["group"]=="karşı"),
                  extra=len(extra),changed=sum(r["change"] for r in extra),traces=len(bank))
    fields = ["position","raw","group","kind","branch","anchor"]
    metrics = ["found","head","match","preferred","unique","reason"]
    header = fields+[m+"_"+f for m in MODES for f in metrics]
    for file,group in (("inceleme",main),("kontroller",controls),("acik",[r for r in main if not r["full"]["match"]])):
        tsv(out/(file+".tsv"),header,[[r[f] for f in fields]+[r[m][f] for m in MODES for f in metrics] for r in group])
    fields = ["position","raw","prior","now","previous","head","change"]
    tsv(out/"ek_oneriler.tsv",fields,[[r[f] for f in fields]for r in extra])
    comparison = dict(totals=totals,extra=extra,applied=False)
    save(out/"karsilastirma.json",comparison)
    save(out/"kontroller.json",dict(rows=controls,checks=checks,excluded=goal["excluded"],applied=False))
    return dict(phase="P477",source_run=RUN.name,totals=totals,checks=checks,rows=main,controls=controls,
        comparison=comparison,agent_draft=True,relation_gold=False,independent_evaluation=False,
        applied=False,training_applied=False,calibration_applied=False,production_changed=False,sealed_test_used=False)
