"""Kayıt kapandıktan sonra aynı adresteki soruları ve iki ayrı yol ölçütünü karşılaştır."""
from collections import Counter, defaultdict
import json
from experiments.p463_yerel_bag.olcum import tsv
from .hazirla import HERE, RUN, lines, read, require
from .dosya import save
MODES = ('old','shape','full')


def metrics(row,paths):
    valid = row["status"]=="uyum" and row["size"] is not None
    return dict(paths=paths, count=len(paths), one=valid and len(paths)==1, multi=valid and len(paths)>1,
                preferred=valid and bool(set(paths).intersection(row["preferred"])),
                source=valid and row["source"] in paths)


def counts(rows):
    data = dict(questions=len(rows))
    for m in MODES:
        v = {f:sum(r[m][f] for r in rows) for f in ("one","multi","preferred","source")}
        for f in ("preferred","source","one"):
            v[f+"_loss"] = [f"P{r['package']} · {r['position']}" for r in rows if r["old"][f] and not r[m][f]]
        v["changed"] = sum(r["old"]["count"]!=r[m]["count"] for r in rows)
        v["multi_addresses"] = len({r["position"] for r in rows if r[m]["multi"]})
        data[m] = v
    return data


def summarize(out,checks):
    goal = read(HERE/"hedefler.json")
    bank = {(v["package"],v["position"]):v for v in lines(out/"izler.jsonl")}
    rows = []
    groups = defaultdict(list)
    for q in goal["questions"]:
        k = q["position"]
        v = bank[q["package"],k]
        require(q["raw"]==v["raw"] and q["observed"]==v["branch"],k)
        r = dict(q,reasons=v["reasons"])
        for m in MODES:
            r[m] = metrics(q,v[m])
        require(r["old"]==q["baseline"],k)
        rows.append(r)
        groups[k].append(r)
    main = [r for r in rows if r["group"]=="çoklu"]
    controls = [r for r in rows if r["group"]=="korunan"]
    unresolved = [r for r in rows if r["status"]!="uyum"]
    paired = []
    for k,qs in groups.items():
        if len(qs)!=2:
            continue
        paired.append(dict(position=k,raw=qs[0]["raw"],branches=[q["branch"] for q in qs],
                      same=all(set(qs[0][m]["paths"])==set(qs[1][m]["paths"]) for m in MODES)))
    targets = {(r["package"],r["position"]) for r in rows}
    extra = [r for key,r in bank.items() if key not in targets and r["old"]!=r["full"]]
    active = set(map(tuple,goal["active"]))
    ctrl = set(map(tuple,goal["controls"]))
    rivals = []
    evidence = []
    multiple = {(r["package"],r["position"]) for r in main}
    for key,v in bank.items():
        if v["case"] or key in multiple:
            data = dict(package=key[0],position=key[1],raw=v["raw"],branch=v["branch"],case=v["case"],
                        note=v["note"],hint=v["hint"],proof=v["proof"],old=v["old"],shape=v["shape"],full=v["full"],
                        proposal=v["proposal"],main=key in targets,active=key in active,control=key in ctrl)
            evidence.append(data)
            if v["proposal"]:
                rivals.append(data)
    require(len(rivals)>=5,"Beş görev kaydı")
    for name,records in (("kanit",evidence),("rakipler",rivals)):
        tsv(out/(name+".tsv"),list(records[0]),[list(r.values()) for r in records])
    refs = [dict(position=q["position"],**r) for q in evidence for r in q["proof"].get("records",[])]
    require(sum(x["previous"] for x in refs)==121,"Tanık sayısı")
    tsv(out/"taniklar.tsv",list(refs[0]),[list(r.values()) for r in refs])
    risks = [v for v in rivals if v["case"]=="görev"]
    require(len(risks)==5 and all(v["active"] and not v["main"] and not v["control"] for v in risks),"P482 uyarıları")
    proposals = {(r["package"],r["position"]):r["proposal"] for r in rivals if r["case"]=="emir"}
    conflicts = [dict(package=r["package"],position=r["position"],raw=r["raw"],source=r["source"],
                      choice=proposals[r["package"],r["position"]]) for r in rows
                 if (r["package"],r["position"]) in proposals and r["old"]["source"]
                 and r["source"] not in proposals[r["package"],r["position"]]]
    lemmas = []
    for r in main:
        src = json.loads(r["source"])[:2] if r["source"] else None
        matches = {m:any(json.loads(k)[:2]==src for k in r[m]["paths"]) for m in MODES}
        lemmas.append(dict(position=r["position"],source=src,**matches))
    study = dict(warnings=len(risks),command=len(proposals),conflicts=conflicts,lemmas=lemmas,
                 groups=dict(Counter(bank[r["package"],r["position"]]["case"] or "diğer" for r in main)),
                 aligned=sum(bool(bank[r["package"],r["position"]]["proof"]) for r in main))
    totals = dict(study=study,all_rows=counts(rows),main=counts(main),controls=counts(controls),addresses=len(groups),
                  paired=len(paired),divergent=sum(not r["same"] for r in paired),extra_changed=len(extra),
                  unresolved=len(unresolved),traces=len(bank),units=len({k for n,k in bank}))
    keys = ["package","position","raw","branch","group","status","target","original_head","reasons"]
    fields = ["count","preferred","source","paths"]
    for name,data in (("inceleme",rows),("coklu",main),("kontroller",controls),("acik",unresolved)):
        tsv(out/(name+".tsv"),keys+[m+"_"+f for m in MODES for f in fields],
            [[r[k] for k in keys]+[r[m][f] for m in MODES for f in fields] for r in data])
    keys = ["package","position","raw","branch","old","shape","full","reasons"]
    tsv(out/"yan_etkiler.tsv",keys,[[r[k] for k in keys] for r in extra])
    comparison = dict(totals=totals,paired=paired,extra=extra,rivals=rivals,evidence=evidence,applied=False)
    save(out/"karsilastirma.json",comparison)
    save(out/"kontroller.json",dict(rows=controls,unresolved=unresolved,checks=checks,excluded=goal["excluded"],applied=False))
    return dict(phase="P483",source_run=RUN.name,totals=totals,checks=checks,rows=rows,controls=controls,
        comparison=comparison,agent_draft=True,relation_gold=False,independent_evaluation=False,
        applied=False,training_applied=False,calibration_applied=False,production_changed=False,sealed_test_used=False)
