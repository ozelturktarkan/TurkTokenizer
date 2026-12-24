"""Tamamlanan P482 kayıtlarını kuralları tekrar çalıştırmadan doğrula."""
from pathlib import Path
import csv
import json
import sys
if not __package__:
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.p482_kok_ve_gorev.hazirla import (
    A1, HERE, ROOT, RUN, SPLIT, digest, read, require, lines,
)


def audit(out):
    prep = read(HERE/"preparation.json")
    rc, mark = read(out/"receipt.json"), read(out/"tarama.json")
    result = read(out/"result.json")
    goal = read(HERE/"hedefler.json")
    ctrl, cmp = read(out/"kontroller.json"), read(out/"karsilastirma.json")
    totals = result["totals"]
    require(rc["phase"]==prep["phase"]==result["phase"]=="P482" and rc["split"]==prep["split"]==SPLIT
            and prep["a1_contract_id"]==rc["a1_contract_id"]==A1
            and rc["source_run"]==prep["source_run"]==result["source_run"]==RUN.name
            and rc["preparation"]==mark["preparation"]==read(out/"run.json")["preparation"]==digest(HERE/"preparation.json")
            and rc["checkpoint"]==digest(out/"tarama.json") and mark["trace_sha256"]==digest(out/"izler.jsonl")
            and mark["control_sha256"]==digest(out/"birimler.jsonl"), "Koşu kimliği")
    for group in ("sources","package"):
        for key,h in prep[group].items():
            f = (ROOT/key).resolve()
            require(f.is_relative_to(ROOT) and digest(f)==h,key)
    expected = {"izler.jsonl","birimler.jsonl","inceleme.tsv","kontroller.tsv","coklu.tsv","yan_etkiler.tsv","rakipler.tsv","kanit.tsv",
                "acik.tsv","result.json","kontroller.json","karsilastirma.json","SONUC.md"}
    require(set(rc["outputs"])==expected and all(digest(out/k)==v for k,v in rc["outputs"].items()),"Çıktılar")
    require(not any(z[f] for z in (prep,rc,result) for f in ("applied","production_changed","sealed_test_used",
            "training_applied","calibration_applied")) and not result["independent_evaluation"],"Kapsam")
    require(mark["checks"]==ctrl["checks"]==result["checks"] and
            len(set(mark["checks"]))==len(mark["checks"])==prep["inventory"]["checks"]==rc["checks"]
            and totals==rc["split_counts"]==cmp["totals"] and cmp==result["comparison"],"Sayaçlar")
    require(digest(out/"birimler.jsonl")==digest(RUN/"birimler.jsonl"),"P481 birimleri")
    prior = {(r["package"],r["position"]):r for r in lines(RUN/"izler.jsonl")}
    data = {(v["package"],v["position"]):v for r in lines(out/"birimler.jsonl") for v in r["entries"]}
    traces = list(lines(out/"izler.jsonl"))
    bank = {(r["package"],r["position"]):r for r in traces}
    require(len(traces)==len(bank)==len(data)==totals["traces"]==6834 and bank.keys()==data.keys()
            and prior.keys()==data.keys() and len({k for n,k in prior})==totals["units"]==5913 and ctrl["excluded"]==goal["excluded"]
            and len(ctrl["excluded"])==55 and not {k for n,k in prior}&set(ctrl["excluded"]),"Kapsam")
    for (n,k),v in bank.items():
        u = data[n,k]
        paths = prior[n,k]["full"]
        risk = prior[n,k]["review"]
        prop = set(v["proposal"])
        if risk:
            require(v["case"]=="görev" and v["proposal"]==risk["alternatives"] and v["note"]==risk["reason"]
                    and v["full"]==paths and prop<=set(u["keys"]) and not prop&set(paths),k)
        elif prop:
            require(v["case"]=="emir" and prop<set(paths) and v["full"]==paths,k)
        if v["case"] in ("emir","ek sırası"):
            require(v["full"]==paths,k)
        if v["shape"]!=v["full"]:
            proof = v["proof"]
            require(v["case"]=="kök türü" and set(proof)=={"NOUN","ADJ"} and
                    sum(bool(z) for z in proof.values())==1 and max(len(set(z)) for z in proof.values())>=2,k)
        if paths!=v["shape"]:
            require(v["branch"]=="K16.4" and v["case"]=="çatı" and v["shape"]==v["full"],k)
        require(v["old"]==paths and u["branch"]==v["branch"] and u["raw"]==v["raw"] and not v["applied"],k)
        require(set(v["full"])<=set(v["shape"])<=set(paths)<=set(u["keys"]) and
                bool(paths)==bool(v["full"]) and (v["old"]!=v["full"])==bool(v["reasons"]),k)
        if len(paths)<2:
            require(paths==v["shape"]==v["full"],k)
    rows = result["rows"]
    require(len(rows)==len(goal["questions"])==389 and len({r["position"] for r in rows})==totals["addresses"]==365,
            "Envanter")
    modes = ("old","shape","full")
    groups = {}
    for r,q in zip(rows,goal["questions"]):
        k = q["position"]
        groups.setdefault(k,[]).append(r)
        e = bank[q["package"],k]
        require(all(r[f]==x for f,x in q.items()) and r["observed"]==e["branch"] and r["raw"]==e["raw"]
                and r["old"]==q["baseline"] and r["reasons"]==e["reasons"],k)
        for m in modes:
            z = r[m]
            ok = r["status"]=="uyum" and r["size"] is not None
            require(z["paths"]==e[m] and z["count"]==len(z["paths"]) and z["one"]==(ok and z["count"]==1)
                    and z["multi"]==(ok and z["count"]>1)
                    and z["source"]==(ok and r["source"] in z["paths"])
                    and z["preferred"]==(ok and bool(set(r["preferred"])&set(z["paths"]))),k)
    controls = [r for r in rows if r["group"]=="korunan"]
    main = [r for r in rows if r["group"]=="çoklu"]
    require(len(controls)==346 and result["controls"]==controls==ctrl["rows"] and len(main)==11
            and len({r["position"] for r in main})==11 and ctrl["unresolved"]==[r for r in rows if r["status"]!="uyum"]
            and len(ctrl["unresolved"])==totals["unresolved"]==6,"Gruplar")
    for name,group in (("all_rows",rows),("main",main),("controls",controls)):
        t = totals[name]
        require(t["questions"]==len(group),name)
        for m in modes:
            a = t[m]
            require(all(a[f]==sum(r[m][f] for r in group) for f in ("one","multi","source","preferred"))
                    and a["changed"]==sum(r["old"]["count"]!=r[m]["count"] for r in group)
                    and a["multi_addresses"]==len({r["position"] for r in group if r[m]["multi"]}),name)
            for f in ("preferred","source","one"):
                require(a[f+"_loss"]==[f"P{r['package']} · {r['position']}" for r in group
                                       if r["old"][f] and not r[m][f]],name)
    require(totals["all_rows"]["old"]["one"]==346 and totals["all_rows"]["old"]["multi"]==11
            and totals["all_rows"]["old"]["preferred"]==348 and totals["all_rows"]["old"]["source"]==122,
            "P481 tabanı")
    pairs = cmp["paired"]
    require(len(pairs)==totals["paired"]==24 and {r["position"] for r in pairs}==
            {k for k,g in groups.items() if len(g)==2} and
            totals["divergent"]==sum(not r["same"] for r in pairs),"Çiftler")
    for r in pairs:
        x,y = groups[r["position"]]
        require(r["same"]==all(set(x[m]["paths"])==set(y[m]["paths"]) for m in modes),r["position"])
    targets = {(r["package"],r["position"]) for r in rows}
    require(cmp["extra"]==[v for k,v in bank.items() if k not in targets and v["old"]!=v["full"]]
            and len(cmp["extra"])==totals["extra_changed"],"Diğer izler")
    active = set(map(tuple,goal["active"]))
    context = set(map(tuple,goal["controls"]))
    multi = {(r["package"],r["position"]) for r in main}
    evidence = cmp["evidence"]
    keys = {(q["package"],q["position"]) for q in evidence}
    require(len(keys)==len(evidence) and keys==multi|{k for k,v in bank.items() if v["case"]},"Kanıt tablosu")
    for q in evidence:
        key = q["package"],q["position"]
        v = bank[key]
        require(all(q[f]==v[f] for f in ("raw","branch","case","note","proof","old","shape","full","proposal"))
                and q["main"]==(key in targets) and q["active"]==(key in active) and q["control"]==(key in context),key)
    rivals = cmp["rivals"]
    warnings = [q for q in rivals if q["case"]=="görev"]
    commands = {(q["package"],q["position"]):q["proposal"] for q in rivals if q["case"]=="emir"}
    require(rivals==[q for q in evidence if q["proposal"]] and len(warnings)==5
            and all(q["active"] and not q["main"] and not q["control"] for q in warnings)
            and len(active)==95 and len(context)==63,"Öneri kapsamı")
    study = totals["study"]
    counts = {}
    for key in multi:
        category = bank[key]["case"] or "diğer"
        counts[category] = counts.get(category,0)+1
    conflicts = []
    for r in rows:
        key = r["package"],r["position"]
        if key in commands and r["old"]["source"] and r["source"] not in commands[key]:
            conflicts.append(dict(package=key[0],position=key[1],raw=r["raw"],source=r["source"],choice=commands[key]))
    lemmas = []
    for r in main:
        source = json.loads(r["source"])[:2] if r["source"] else None
        supported = {m:source in [json.loads(k)[:2] for k in bank[r["package"],r["position"]][m]] for m in modes}
        lemmas.append(dict(position=r["position"],source=source,**supported))
    require(study==dict(warnings=5,command=len(commands),conflicts=conflicts,groups=counts,lemmas=lemmas,
                        aligned=sum(bool(bank[k]["proof"]) for k in multi)),"Öneri sayıları")
    for f,n in (("inceleme.tsv",389),("kontroller.tsv",346),("acik.tsv",6),("coklu.tsv",11),
                ("rakipler.tsv",len(rivals)),("kanit.tsv",len(evidence)),
                ("yan_etkiler.tsv",len(cmp["extra"]))):
        with (out/f).open(encoding="utf-8-sig",newline="") as file:
            tab = list(csv.reader(file,delimiter="\t"))
        require(len(tab)==n+1 and all(len(row)==len(tab[0]) for row in tab),f)
    print("P482 makbuzu, 11 çoklu soru, 346 tek yol ve 389 soru doğrulandı.")


if __name__=="__main__":
    out = (HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    audit(out)
