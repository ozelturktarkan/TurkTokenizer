"""Kayıt kapandıktan sonra aynı adresteki soruları ve iki ayrı yol ölçütünü karşılaştır."""
from collections import Counter, defaultdict
from experiments.p463_yerel_bag.olcum import tsv
from .hazirla import HERE, RUN, lines, read, require
from .dosya import save
from .bag import projection


def metrics(row,paths):
    valid = row["status"]=="uyum" and row["size"] is not None
    return dict(paths=paths, count=len(paths), one=valid and len(paths)==1, multi=valid and len(paths)>1,
                preferred=valid and bool(set(paths).intersection(row["preferred"])),
                source=valid and row["source"] in paths)


def counts(rows):
    data = {}
    for m in ("old","full"):
        data[m] = {f:sum(r[m][f] for r in rows) for f in ("one","multi","preferred","source")}
    for f in ("preferred","source"):
        data[f+"_loss"] = [f"P{r['package']} · {r['position']}" for r in rows if r["old"][f] and not r["full"][f]]
    data["changed"] = sum(r["changed"] for r in rows)
    data["questions"] = len(rows)
    return data


def summarize(out,checks):
    goal = read(HERE/"hedefler.json")
    entries = {(e["package"],e["position"]):e for u in lines(out/"birimler.jsonl") for e in u["entries"]}
    bank = {r["position"]:r for r in lines(out/"izler.jsonl")}
    rows,groups = [],defaultdict(list)
    for q in goal["questions"]:
        k = q["position"]
        e,v = entries[q["package"],k],bank[k]
        require(q["raw"]==e["raw"] and q["observed"]==e["branch"],k)
        old = metrics(q,e["paths"])
        full = metrics(q,projection(e,v))
        require(q["size"] is None or q["size"]==old["count"],k)
        r = dict(q,old=old,full=full,state=v["state"],changed=set(old["paths"])!=set(full["paths"]))
        rows.append(r)
        groups[k].append(r)
    paired = []
    for k,qs in groups.items():
        if len(qs)!=2:
            continue
        v = bank[k]
        paired.append(dict(position=k,raw=v["raw"],family=v["family"],state=v["state"],
                           branches=[q["branch"] for q in qs],before=[q["old"]["count"] for q in qs],
                           heads=[q["original_head"] for q in qs],common=v["common"],size=len(v["common"]),
                           changed=v["changed"],both_preferred=bool(v["common"]) and all(q["full"]["preferred"] for q in qs),
                           both_source=bool(v["common"]) and all(q["full"]["source"] for q in qs)))
    controls = [r for r in rows if r["group"]=="çoklu"]
    unresolved = [r for r in rows if r["status"]!="uyum"]
    extra = [v for k,v in bank.items() if len(v["packages"])>=2 and len(groups.get(k,[]))!=2]
    totals = dict(all_rows=counts(rows),double=counts([r for r in rows if r["group"]=="çift"]),controls=counts(controls),
                  paired=len(paired),states=dict(Counter(r["state"] for r in paired)),
                  both_preferred=sum(r["both_preferred"] for r in paired),both_source=sum(r["both_source"] for r in paired),
                  conflicts=sum(v["state"]=="çelişki" for v in bank.values()),others=len(extra),
                  extra_changed=sum(v["changed"] for v in extra),unresolved=len(unresolved),
                  addresses=len(groups),traces=len(entries),units=len(bank))
    keys = ["package","position","raw","branch","group","status","target","original_head","state","changed"]
    fields = ["count","preferred","source","paths"]
    for name,data in (("inceleme",rows),("kontroller",controls),("acik",unresolved)):
        tsv(out/(name+".tsv"),keys+[m+"_"+f for m in ("old","full") for f in fields],
            [[r[k] for k in keys]+[r[m][f] for m in ("old","full") for f in fields] for r in data])
    for name,data,header in (("ciftler",paired,list(paired[0])),
            ("yan_etkiler",extra,["position","raw","branches","packages","state","changed","common"])):
        tsv(out/(name+".tsv"),header,[[r[k] for k in header] for r in data])
    comparison = dict(totals=totals,paired=paired,extra=extra,applied=False)
    save(out/"karsilastirma.json",comparison)
    save(out/"kontroller.json",dict(rows=controls,unresolved=unresolved,checks=checks,excluded=goal["excluded"],applied=False))
    return dict(phase="P479",source_run=RUN.name,totals=totals,checks=checks,rows=rows,controls=controls,
        comparison=comparison,agent_draft=True,relation_gold=False,independent_evaluation=False,
        applied=False,training_applied=False,calibration_applied=False,production_changed=False,sealed_test_used=False)
