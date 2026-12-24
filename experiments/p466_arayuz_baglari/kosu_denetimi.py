"""Tamamlanan K07 kayıtlarını kuralları tekrar çalıştırmadan doğrula."""
from pathlib import Path
import csv
import sys
if not __package__:
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.p466_arayuz_baglari.hazirla import (
    A1, HERE, ROOT, RUN, SPLIT, digest, read, require, lines,
)


def audit(out):
    prep = read(HERE/"preparation.json")
    rc, mark = read(out/"receipt.json"), read(out/"tarama.json")
    result = read(out/"result.json")
    goal = read(HERE/"hedefler.json")
    ctrl, cmp = read(out/"kontroller.json"), read(out/"karsilastirma.json")
    totals = result["totals"]
    require(rc["phase"]==prep["phase"]==result["phase"]=="P466" and rc["split"]==prep["split"]==SPLIT
            and prep["a1_contract_id"]==rc["a1_contract_id"]==A1
            and rc["source_run"]==prep["source_run"]==result["source_run"]==RUN.name
            and rc["preparation"]==mark["preparation"]==read(out/"run.json")["preparation"]==digest(HERE/"preparation.json")
            and rc["checkpoint"]==digest(out/"tarama.json") and mark["trace_sha256"]==digest(out/"izler.jsonl")
            and mark["control_sha256"]==digest(out/"birimler.jsonl"), "Koşu kimliği")
    for group in ("sources","package"):
        for key,h in prep[group].items():
            f = (ROOT/key).resolve()
            require(f.is_relative_to(ROOT) and digest(f)==h,key)
    expected = {"izler.jsonl","birimler.jsonl","inceleme.tsv","kontroller.tsv","dallar.tsv",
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
    bank = {z["position"]:z for z in traces}
    require(len(docs)==len(text)==20 and {x["sid"]:" ".join(u["raw"] for u in x["units"]) for x in docs}==text
            and len(bank)==totals["traces"]==len(traces) and set(bank)=={k for k,u in units.items() if u["word"]},"Metinler")
    for k,v in bank.items():
        require(v["kept"]==units[k]["keys"] and v["raw"]==units[k]["raw"] and not v["applied"]
                and set(v["supported"])<=set(v["kept"]),k)
        link = v["relation"]
        if link:
            require(link["branch"] in goal["branches"] and set(link["anchor_keys"])<=set(units[link["anchor"]]["keys"])
                    and all(addr in units and addr.split("/")[0]==k.split("/")[0] for addr in link["members"]+[link["anchor"]]),k)
    main, others = result["rows"],result["controls"]
    require(len(main)==totals["targets"]==14 and len(others)==6 and others==ctrl["rows"]
            and set(goal["items"])=={r["position"] for r in main+others},"Gruplar")
    for r in main+others:
        k = r["position"]
        v = bank[k]
        link = v["relation"]
        require(all(r[f]==val for f,val in goal["items"][k].items()) and r["relation"]==link
                and r["paths"]==v["supported"] and r["missing"]==(not v["kept"]),k)
        matched = bool(link and all(link[f]==r[f] for f in ("branch","span","members","anchor")))
        require(r["match"]==matched and r["supported"]==bool(matched and r["paths"]),k)
        for key,flag,field in (("source","original_eligible","original_pair"),("preferred","eligible","preferred_pair")):
            exists = v["complete"] and r[key] in v["kept"]
            require(exists==r[flag] and r[field]==((matched and r[key] in r["paths"]) if exists else None),k)
    def verify_count(arr, counts):
        require(counts["total"]==len(arr)==counts["deferred"]+counts["proposed"],"Payda")
        for f in set(counts)-{"total","deferred"}:
            require(counts[f]==sum(r[f] is True for r in arr),f)
    distinct = {}
    for row in main:
        distinct.setdefault((row["text_sha256"],row["branch"],row["position"].split("/")[-1]),row)
    require(len(distinct)==12 and len(totals["branches"])==4,"Tekrarlar")
    verify_count(main,totals["main"])
    verify_count(list(distinct.values()),totals["distinct"])
    for b in goal["branches"]:
        verify_count([r for r in main if r["branch"]==b],totals["branches"][b])
        verify_count([r for r in distinct.values() if r["branch"]==b],totals["distinct_branches"][b])
    verify_count([r for r in others if r["group"]=="ek"],totals["transfer"])
    require(totals["false_clicks"]==sum(r["found"]=="K07.1" for r in others if r["group"]=="karsit")
            and totals["additional"]==len(cmp["additional"]), "Yan etkiler")
    for name,n in (("inceleme.tsv",14),("kontroller.tsv",6),("dallar.tsv",4)):
        with (out/name).open(encoding="utf-8-sig",newline="") as f:
            table = list(csv.reader(f,delimiter="\t"))
        require(len(table)==n+1 and all(len(v)==len(table[0]) for v in table),name)
    print("P466 makbuzu, dört dal, 14 konum ve altı kontrol doğrulandı.")


if __name__=="__main__":
    out = (HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    audit(out)
