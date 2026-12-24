"""Tamamlanan P483 kayıtlarını kuralları tekrar çalıştırmadan doğrula."""
from pathlib import Path
import csv
import json
import sys
if not __package__:
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.p483_kok_taniklari.hazirla import (
    A1, HERE, ROOT, RUN, SPLIT, digest, read, require, lines,
)


def audit(out):
    prep = read(HERE/"preparation.json")
    rc, mark = read(out/"receipt.json"), read(out/"tarama.json")
    result = read(out/"result.json")
    goal = read(HERE/"hedefler.json")
    ctrl, cmp = read(out/"kontroller.json"), read(out/"karsilastirma.json")
    totals = result["totals"]
    require(rc["phase"]==prep["phase"]==result["phase"]=="P483" and rc["split"]==prep["split"]==SPLIT
            and prep["a1_contract_id"]==rc["a1_contract_id"]==A1
            and rc["source_run"]==prep["source_run"]==result["source_run"]==RUN.name
            and rc["preparation"]==mark["preparation"]==read(out/"run.json")["preparation"]==digest(HERE/"preparation.json")
            and rc["checkpoint"]==digest(out/"tarama.json") and mark["trace_sha256"]==digest(out/"izler.jsonl")
            and mark["control_sha256"]==digest(out/"birimler.jsonl"), "Koşu kimliği")
    for group in ("sources","package"):
        for key,h in prep[group].items():
            f = (ROOT/key).resolve()
            require(f.is_relative_to(ROOT) and digest(f)==h,key)
    expected = {"izler.jsonl","birimler.jsonl","inceleme.tsv","kontroller.tsv","coklu.tsv","yan_etkiler.tsv","rakipler.tsv","kanit.tsv","taniklar.tsv",
                "acik.tsv","result.json","kontroller.json","karsilastirma.json","SONUC.md"}
    require(set(rc["outputs"])==expected and all(digest(out/k)==v for k,v in rc["outputs"].items()),"Çıktılar")
    require(not any(z[f] for z in (prep,rc,result) for f in ("applied","production_changed","sealed_test_used",
            "training_applied","calibration_applied")) and not result["independent_evaluation"],"Kapsam")
    require(mark["checks"]==ctrl["checks"]==result["checks"] and
            len(set(mark["checks"]))==len(mark["checks"])==prep["inventory"]["checks"]==rc["checks"]
            and totals==rc["split_counts"]==cmp["totals"] and cmp==result["comparison"],"Sayaçlar")
    require(digest(out/"birimler.jsonl")==digest(RUN/"birimler.jsonl"),"P482 birimleri")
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
        p = prior[n,k]
        require(v["proposal"]==p["proposal"] and bool(v["proof"])==bool(p["proof"]),k)
        if v["proposal"]:
            require(v["case"]==p["case"] and v["note"]==p["note"] and v["full"]==paths,k)
        if v["hint"]:
            require(v["branch"]=="K09.2" and set(v["hint"])<set(paths) and paths==v["full"]
                    and not v["proof"]["other_nouns"],k)
        if v["proof"]:
            proof = v["proof"]
            require(proof["previous"]==p["proof"] and v["case"]=="kök türü",k)
            records = proof["records"]
            for x in records:
                require(x["valid"]==bool(x["key"]) and x["document"]!=proof["document"]
                        and (not x["selected"] or x["valid"]) and (x["previous"] or x["selected"]),k)
            for kind in ("NOUN","ADJ"):
                group = [x for x in records if x["kind"]==kind and x["root"]==proof["root"]]
                earlier = [x["sid"] for x in group if x["previous"]]
                require(sorted(earlier)==sorted(proof["previous"][kind]) and
                        sorted(x["sid"] for x in group if x["previous"] and x["valid"])==proof["filtered"][kind]
                        and sorted(x["sid"] for x in group if x["selected"])==proof["expanded"][kind]
                        and len(proof["expanded"][kind])==len({x["document"] for x in group if x["selected"]}),k)
            if v["full"]!=paths:
                kind = json.loads(v["full"][0])[1]
                require(v["branch"]=="K12.2" and len(v["full"])==1 and kind in ("NOUN","ADJ")
                        and v["shape"]==(v["full"] if kind=="NOUN" else paths),k)
                for method in ("filtered","expanded"):
                    pair = proof[method]
                    require(len(pair[kind])>=2 and sum(bool(z) for z in pair.values())==1,k)
        else:
            require(v["full"]==paths,k)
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
    require(len(controls)==347 and result["controls"]==controls==ctrl["rows"] and len(main)==10
            and len({r["position"] for r in main})==10 and ctrl["unresolved"]==[r for r in rows if r["status"]!="uyum"]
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
    require(totals["all_rows"]["old"]["one"]==347 and totals["all_rows"]["old"]["multi"]==10
            and totals["all_rows"]["old"]["preferred"]==348 and totals["all_rows"]["old"]["source"]==122,
            "P482 tabanı")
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
        require(all(q[f]==v[f] for f in ("raw","branch","case","note","hint","proof","old","shape","full","proposal"))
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
    refs = [dict(position=q["position"],**x) for q in evidence for x in q["proof"].get("records",[])]
    require(sum(x["previous"] for x in refs)==121 and study["aligned"]==5 and len(rivals)==6
            and not cmp["extra"],"Tanıklar ve yan öneriler")
    for f,n in (("taniklar.tsv",len(refs)),("inceleme.tsv",389),("kontroller.tsv",347),("acik.tsv",6),("coklu.tsv",10),
                ("rakipler.tsv",len(rivals)),("kanit.tsv",len(evidence)),
                ("yan_etkiler.tsv",len(cmp["extra"]))):
        with (out/f).open(encoding="utf-8-sig",newline="") as file:
            tab = list(csv.reader(file,delimiter="\t"))
        require(len(tab)==n+1 and all(len(row)==len(tab[0]) for row in tab),f)
    print("P483 makbuzu, 10 çoklu soru, 347 tek yol ve 389 soru doğrulandı.")


if __name__=="__main__":
    out = (HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    audit(out)
