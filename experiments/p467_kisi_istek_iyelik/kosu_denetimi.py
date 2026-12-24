"""Tamamlanan K07 kayıtlarını kuralları tekrar çalıştırmadan doğrula."""
from pathlib import Path
import csv
import sys
if not __package__:
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.p467_kisi_istek_iyelik.hazirla import (
    A1, HERE, ROOT, RUN, SPLIT, digest, read, require, lines,
)


def audit(out):
    prep = read(HERE/"preparation.json")
    rc, mark = read(out/"receipt.json"), read(out/"tarama.json")
    result = read(out/"result.json")
    goal = read(HERE/"hedefler.json")
    ctrl, cmp = read(out/"kontroller.json"), read(out/"karsilastirma.json")
    totals = result["totals"]
    require(rc["phase"]==prep["phase"]==result["phase"]=="P467" and rc["split"]==prep["split"]==SPLIT
            and prep["a1_contract_id"]==rc["a1_contract_id"]==A1
            and rc["source_run"]==prep["source_run"]==result["source_run"]==RUN.name
            and rc["preparation"]==mark["preparation"]==read(out/"run.json")["preparation"]==digest(HERE/"preparation.json")
            and rc["checkpoint"]==digest(out/"tarama.json") and mark["trace_sha256"]==digest(out/"izler.jsonl")
            and mark["control_sha256"]==digest(out/"birimler.jsonl"), "Koşu kimliği")
    for group in ("sources","package"):
        for key,h in prep[group].items():
            f = (ROOT/key).resolve()
            require(f.is_relative_to(ROOT) and digest(f)==h,key)
    expected = {"izler.jsonl","birimler.jsonl","inceleme.tsv","kontroller.tsv","dallar.tsv","p466.tsv",
                "result.json","kontroller.json","karsilastirma.json","SONUC.md"}
    require(set(rc["outputs"])==expected and all(digest(out/k)==v for k,v in rc["outputs"].items()),"Çıktılar")
    require(not any(z[f] for z in (prep,rc,result) for f in ("applied","production_changed","sealed_test_used",
            "training_applied","calibration_applied")) and not result["independent_evaluation"],"Kapsam")
    require(mark["checks"]==ctrl["checks"]==result["checks"] and
            len(set(mark["checks"]))==len(mark["checks"])==prep["inventory"]["checks"]==rc["checks"]
            and totals==rc["split_counts"]==cmp["totals"] and cmp==result["comparison"],"Sayaçlar")
    docs = list(lines(out/"birimler.jsonl"))
    text = read(HERE/"girdiler.json")
    units = {u["address"]:u for x in docs for u in x["units"]}
    traces = list(lines(out/"izler.jsonl"))
    bank = {z["position"]:z for z in traces if not z.get("control_466")}
    archive = {z["position"]:z for z in traces if z.get("control_466")}
    old = {v["position"]:v for v in lines(RUN/"izler.jsonl")}
    before = {u["address"]:u for x in lines(RUN/"birimler.jsonl") for u in x["units"]}
    require(len(docs)==len(text)==33 and {x["code"]:[u["raw"] for u in x["units"]] for x in docs}==text
            and len(bank)==totals["traces"]==len(traces)-187 and set(bank)==set(units)
            and archive.keys()==old.keys() and len(old)==187,"Metinler")
    for k,v in bank.items():
        require(v["kept"]==units[k]["keys"] and v["raw"]==units[k]["raw"] and not v["applied"]
                and set(v["supported"])<=set(v["kept"]) and bool(v["branch"])==bool(v["supported"]),k)
        if v["branch"]:
            require(set(v["supported"])<=set(v["forms"][v["branch"]]),k)
    for k,v in archive.items():
        require(v["before"]==old[k]["relation"] and not v["applied"] and
                set(v["supported"])<=set(old[k]["kept"]) and v["same"]==
                (v["before"]==v["after"] and v["supported"]==old[k]["supported"]),k)
        if v["after"]:
            j = v["after"]["anchor"]
            require(j.split("/")[0]==k.split("/")[0] and
                    set(v["after"]["anchor_keys"])<=set(before[j]["keys"]),k)
    main, others = result["rows"],result["controls"]
    require(len(main)==totals["targets"]==30 and len(others)==6 and others==ctrl["rows"]
            and set(goal["items"])=={r["position"] for r in main+others},"Gruplar")
    for r in main+others:
        k = r["position"]
        v = bank[k]
        require(all(r[f]==val for f,val in goal["items"][k].items()) and r["found"]==v["branch"]
                and r["paths"]==v["supported"] and r["found_anchor"]==v["anchor"],k)
        matched = bool(r["branch"] and r["branch"]==v["branch"] and
                       (r["anchor"] is None or r["anchor"]==v["anchor"]))
        exists = bool(set(r["preferred"]) & set(v["kept"]))
        require(r["match"]==matched and r["eligible"]==exists and r["preferred_pair"]==
                ((matched and bool(set(r["preferred"]) & set(v["supported"]))) if exists else None),k)
    def verify_count(arr, counts):
        require(counts["total"]==len(arr)==counts["deferred"]+counts["proposed"],"Payda")
        for f in set(counts)-{"total","deferred"}:
            require(counts[f]==sum(r[f] is True for r in arr),f)
    verify_count(main,totals["main"])
    for b in goal["branches"]:
        verify_count([r for r in main if r["branch"]==b],totals["branches"][b])
    require(totals["false_positive"]==sum(r["proposed"] for r in others if r["group"]=="karsit")
            and totals["extra"]==len(cmp["extra"]) and len(totals["branches"])==4,"Yan etkiler")
    old_results = read(RUN/"result.json")
    targets = {v["position"]:v for v in old_results["rows"]+old_results["controls"]}
    rows = {v["position"]:v for v in cmp["previous"]["rows"]}
    require(len(rows)==20 and rows.keys()==targets.keys(),"P466 hedefleri")
    for k,v in rows.items():
        link = archive[k]["after"]
        hit = bool(link and all(link[f]==targets[k][f] for f in ("branch","members","span","anchor")))
        require(v["match"]==hit and v["same"]==archive[k]["same"] and
                v["paths"]==archive[k]["supported"] and v["prior"]==targets[k]["match"],k)
    pr = totals["previous"]
    require(pr==cmp["previous"]["counts"] and pr["fixed"]==sum(rows[k]["match"] for k in goal["recheck_466"])
            and pr["kept"]==sum(rows[k]["match"] and rows[k]["same"] for k in goal["preserve_466"])
            and pr["matched"]==sum(v["match"] for v in rows.values() if v["group"]=="ana")
            and pr["supported"]==sum(v["supported"] for v in rows.values() if v["group"]=="ana"),"P466 sayımları")
    for name,n in (("inceleme.tsv",30),("kontroller.tsv",6),("dallar.tsv",4),("p466.tsv",20)):
        with (out/name).open(encoding="utf-8-sig",newline="") as f:
            table = list(csv.reader(f,delimiter="\t"))
        require(len(table)==n+1 and all(len(v)==len(table[0]) for v in table),name)
    print("P467 makbuzu, dört dal, 30 hedef, altı kontrol ve P466 izleri doğrulandı.")


if __name__=="__main__":
    out = (HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    audit(out)
