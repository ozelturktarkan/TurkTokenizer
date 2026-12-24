"""Tamamlanan P481 kayıtlarını kuralları tekrar çalıştırmadan doğrula."""
from pathlib import Path
import csv
import sys
if not __package__:
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.p481_cati_ve_ad_rakibi.hazirla import (
    A1, HERE, ROOT, RUN, SPLIT, digest, read, require, lines,
)


def audit(out):
    prep = read(HERE/"preparation.json")
    rc, mark = read(out/"receipt.json"), read(out/"tarama.json")
    result = read(out/"result.json")
    goal = read(HERE/"hedefler.json")
    ctrl, cmp = read(out/"kontroller.json"), read(out/"karsilastirma.json")
    totals = result["totals"]
    require(rc["phase"]==prep["phase"]==result["phase"]=="P481" and rc["split"]==prep["split"]==SPLIT
            and prep["a1_contract_id"]==rc["a1_contract_id"]==A1
            and rc["source_run"]==prep["source_run"]==result["source_run"]==RUN.name
            and rc["preparation"]==mark["preparation"]==read(out/"run.json")["preparation"]==digest(HERE/"preparation.json")
            and rc["checkpoint"]==digest(out/"tarama.json") and mark["trace_sha256"]==digest(out/"izler.jsonl")
            and mark["control_sha256"]==digest(out/"birimler.jsonl"), "Koşu kimliği")
    for group in ("sources","package"):
        for key,h in prep[group].items():
            f = (ROOT/key).resolve()
            require(f.is_relative_to(ROOT) and digest(f)==h,key)
    expected = {"izler.jsonl","birimler.jsonl","inceleme.tsv","kontroller.tsv","coklu.tsv","yan_etkiler.tsv","rakipler.tsv",
                "acik.tsv","result.json","kontroller.json","karsilastirma.json","SONUC.md"}
    require(set(rc["outputs"])==expected and all(digest(out/k)==v for k,v in rc["outputs"].items()),"Çıktılar")
    require(not any(z[f] for z in (prep,rc,result) for f in ("applied","production_changed","sealed_test_used",
            "training_applied","calibration_applied")) and not result["independent_evaluation"],"Kapsam")
    require(mark["checks"]==ctrl["checks"]==result["checks"] and
            len(set(mark["checks"]))==len(mark["checks"])==prep["inventory"]["checks"]==rc["checks"]
            and totals==rc["split_counts"]==cmp["totals"] and cmp==result["comparison"],"Sayaçlar")
    require(digest(out/"birimler.jsonl")==digest(RUN/"birimler.jsonl"),"P480 birimleri")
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
        if v["review"]:
            alt = set(v["review"]["alternatives"])
            require(v["branch"]=="K16.4" and alt and alt<=set(u["keys"]) and not alt&set(paths)
                    and v["full"]==paths and v["review"]["reason"],k)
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
    require(len(controls)==340 and result["controls"]==controls==ctrl["rows"] and len(main)==17
            and len({r["position"] for r in main})==16 and ctrl["unresolved"]==[r for r in rows if r["status"]!="uyum"]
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
    require(totals["all_rows"]["old"]["one"]==340 and totals["all_rows"]["old"]["multi"]==17
            and totals["all_rows"]["old"]["preferred"]==348 and totals["all_rows"]["old"]["source"]==122,
            "P480 tabanı")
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
    focus = {(q["package"],q["position"]):q for q in goal["focus"]}
    rivals = cmp["rivals"]
    expected = set(focus)|{key for key,v in bank.items() if v["review"]}
    require(len(focus)==9 and len(rivals)==len(expected) and
            {(r["package"],r["position"]) for r in rivals}==expected,"Rakip kapsamı")
    for r in rivals:
        k = r["package"],r["position"]
        v = bank[k]
        q = focus.get(k)
        group = ("inceleme" if q["review"] else q["group"]) if q else "ana" if k in targets else "diğer"
        signal = v["review"] or {}
        require(r["group"]==group and r["flagged"]==bool(signal) and r["raw"]==v["raw"] and
                r["old"]==v["old"] and r["full"]==v["full"] and r["reason"]==signal.get("reason","")
                and r["alternatives"]==signal.get("alternatives",[]),k)
    require(totals["risks"]=={g:sum(r["flagged"] for r in rivals if r["group"]==g)
                              for g in ("inceleme","kontrol","ek","ana","diğer")},"Rakip sayıları")
    for f,n in (("inceleme.tsv",389),("kontroller.tsv",340),("acik.tsv",6),("coklu.tsv",17),("rakipler.tsv",len(rivals)),
                ("yan_etkiler.tsv",len(cmp["extra"]))):
        with (out/f).open(encoding="utf-8-sig",newline="") as file:
            tab = list(csv.reader(file,delimiter="\t"))
        require(len(tab)==n+1 and all(len(row)==len(tab[0]) for row in tab),f)
    print("P481 makbuzu, 17 çoklu soru, 340 tek yol ve 389 soru doğrulandı.")


if __name__=="__main__":
    out = (HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    audit(out)
