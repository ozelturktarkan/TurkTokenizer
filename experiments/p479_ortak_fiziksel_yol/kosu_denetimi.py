"""Tamamlanan P479 kayıtlarını kuralları tekrar çalıştırmadan doğrula."""
from pathlib import Path
import csv
import sys
if not __package__:
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.p479_ortak_fiziksel_yol.hazirla import (
    A1, HERE, ROOT, RUN, SPLIT, digest, read, require, lines,
)


def audit(out):
    prep = read(HERE/"preparation.json")
    rc, mark = read(out/"receipt.json"), read(out/"tarama.json")
    result = read(out/"result.json")
    goal = read(HERE/"hedefler.json")
    ctrl, cmp = read(out/"kontroller.json"), read(out/"karsilastirma.json")
    totals = result["totals"]
    require(rc["phase"]==prep["phase"]==result["phase"]=="P479" and rc["split"]==prep["split"]==SPLIT
            and prep["a1_contract_id"]==rc["a1_contract_id"]==A1
            and rc["source_run"]==prep["source_run"]==result["source_run"]==RUN.name
            and rc["preparation"]==mark["preparation"]==read(out/"run.json")["preparation"]==digest(HERE/"preparation.json")
            and rc["checkpoint"]==digest(out/"tarama.json") and mark["trace_sha256"]==digest(out/"izler.jsonl")
            and mark["control_sha256"]==digest(out/"birimler.jsonl"), "Koşu kimliği")
    for group in ("sources","package"):
        for key,h in prep[group].items():
            f = (ROOT/key).resolve()
            require(f.is_relative_to(ROOT) and digest(f)==h,key)
    expected = {"izler.jsonl","birimler.jsonl","inceleme.tsv","kontroller.tsv","ciftler.tsv","yan_etkiler.tsv",
                "acik.tsv","result.json","kontroller.json","karsilastirma.json","SONUC.md"}
    require(set(rc["outputs"])==expected and all(digest(out/k)==v for k,v in rc["outputs"].items()),"Çıktılar")
    require(not any(z[f] for z in (prep,rc,result) for f in ("applied","production_changed","sealed_test_used",
            "training_applied","calibration_applied")) and not result["independent_evaluation"],"Kapsam")
    require(mark["checks"]==ctrl["checks"]==result["checks"] and
            len(set(mark["checks"]))==len(mark["checks"])==prep["inventory"]["checks"]==rc["checks"]
            and totals==rc["split_counts"]==cmp["totals"] and cmp==result["comparison"],"Sayaçlar")
    units = list(lines(out/"birimler.jsonl"))
    traces = list(lines(out/"izler.jsonl"))
    bank = {v["position"]:v for v in traces}
    data = {(r["package"],r["position"]):r for u in units for r in u["entries"]}
    require(len(traces)==len(bank)==len(units)==totals["units"]==5913 and
            len(data)==totals["traces"]==sum(len(u["entries"]) for u in units)==6834
            and ctrl["excluded"]==goal["excluded"] and len(ctrl["excluded"])==55
            and not bank.keys()&set(ctrl["excluded"]),"Kapsam")
    for u in units:
        k = u["position"]
        v = bank[k]
        active = [r for r in u["entries"] if r["branch"]]
        require(all(z["position"]==k and z["raw"]==v["raw"] and z["context"]==u["entries"][0]["context"]
                    and set(z["paths"])<=set(z["keys"])==set(u["entries"][0]["keys"]) for z in u["entries"]),k)
        require(not v["applied"] and v["branches"]==[z["branch"] for z in active]
                and v["packages"]==[z["package"] for z in active],k)
        valid = len(active)==2 and set(v["branches"]) in ({"K12.1","K10.2"},{"K16.3","K17.2"})
        ready = valid and all(z["complete"] and z["paths"] for z in active)
        common = set(active[0]["paths"]) & set(active[1]["paths"]) if ready else set()
        require(v["common"]==sorted(common) and v["changed"]==bool(common and
                any(set(z["paths"])!=common for z in active)),k)
        if ready:
            expected_state = "çelişki" if not common else "tek yol" if len(common)==1 else "çoklu yol"
            require(v["state"]==expected_state,k)
    rows = result["rows"]
    require(len(rows)==len(goal["questions"])==389 and len({r["position"] for r in rows})==totals["addresses"]==365,
            "Envanter")
    for r,q in zip(rows,goal["questions"]):
        k = r["position"]
        e,v = data[q["package"],k],bank[k]
        require(all(r[f]==x for f,x in q.items()) and r["observed"]==e["branch"] and r["raw"]==v["raw"],k)
        require(r["old"]["paths"]==e["paths"] and r["full"]["paths"]==
                (v["common"] if e["branch"] and v["common"] else e["paths"]),k)
        require(set(r["full"]["paths"])<=set(r["old"]["paths"]) and
                r["changed"]==(set(r["full"]["paths"])!=set(r["old"]["paths"])),k)
        for m in ("old","full"):
            z = r[m]
            ok = r["status"]=="uyum" and r["size"] is not None
            require(z["count"]==len(z["paths"]) and z["one"]==(ok and z["count"]==1)
                    and z["multi"]==(ok and z["count"]>1)
                    and z["source"]==(ok and r["source"] in z["paths"])
                    and z["preferred"]==(ok and bool(set(r["preferred"])&set(z["paths"]))),k)
    controls = [r for r in rows if r["group"]=="çoklu"]
    pairs = [r for r in rows if r["group"]=="çift"]
    keys = {r["position"] for r in pairs}
    require(len(controls)==29 and result["controls"]==controls==ctrl["rows"] and len(pairs)==48
            and len(keys)==totals["paired"]==len(cmp["paired"])==24
            and keys=={v["position"] for v in cmp["paired"]}
            and ctrl["unresolved"]==[r for r in rows if r["status"]!="uyum"]
            and len(ctrl["unresolved"])==totals["unresolved"]==6,"Gruplar")
    for name,group in (("all_rows",rows),("double",pairs),("controls",controls)):
        t = totals[name]
        require(t["questions"]==len(group) and t["changed"]==sum(r["changed"] for r in group),name)
        for m in ("old","full"):
            require(all(t[m][f]==sum(r[m][f] for r in group) for f in ("one","multi","source","preferred")),name)
        for f in ("preferred","source"):
            require(t[f+"_loss"]==[f"P{r['package']} · {r['position']}" for r in group
                                    if r["old"][f] and not r["full"][f]],name)
    require(totals["all_rows"]["old"]["one"]==304 and totals["all_rows"]["old"]["multi"]==53
            and totals["controls"]["old"]["multi"]==29,"P478 tabanı")
    for v in cmp["paired"]:
        k = v["position"]
        linked = [r for r in pairs if r["position"]==k]
        require(len(linked)==2 and v["common"]==bank[k]["common"] and v["state"]==bank[k]["state"]
                and v["both_preferred"]==bool(v["common"] and all(r["full"]["preferred"] for r in linked))
                and v["both_source"]==bool(v["common"] and all(r["full"]["source"] for r in linked)),k)
    require(cmp["extra"]==[v for k,v in bank.items() if len(v["packages"])>=2 and k not in keys]
            and len(cmp["extra"])==totals["others"]
            and totals["extra_changed"]==sum(r["changed"] for r in cmp["extra"])
            and totals["conflicts"]==sum(r["state"]=="çelişki" for r in traces),"Yan etkiler")
    for f,n in (("inceleme.tsv",389),("kontroller.tsv",29),("acik.tsv",6),("ciftler.tsv",24),
                ("yan_etkiler.tsv",len(cmp["extra"]))):
        with (out/f).open(encoding="utf-8-sig",newline="") as file:
            tab = list(csv.reader(file,delimiter="\t"))
        require(len(tab)==n+1 and all(len(row)==len(tab[0]) for row in tab),f)
    print("P479 makbuzu, 389 soru, 24 çift ve 29 kontrol doğrulandı.")


if __name__=="__main__":
    out = (HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    audit(out)
