"""Tamamlanan P501 kayıtlarını kuralları tekrar çalıştırmadan doğrula."""
from pathlib import Path
import csv
import json
from collections import Counter
import sys
if not __package__:
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.p501_isaret_erisimi.hazirla import (
    A1, HERE, ROOT, RUN, SPLIT, P417, digest, read, require, lines,
)


def audit(out):
    prep = read(HERE/"preparation.json")
    rc, mark = read(out/"receipt.json"), read(out/"tarama.json")
    result = read(out/"result.json")
    goal = read(HERE/"hedefler.json")
    ctrl, cmp = read(out/"kontroller.json"), read(out/"karsilastirma.json")
    totals = result["totals"]
    require(rc["phase"]==prep["phase"]==result["phase"]=="P501" and rc["split"]==prep["split"]==SPLIT
            and prep["a1_contract_id"]==rc["a1_contract_id"]==A1
            and rc["source_run"]==prep["source_run"]==result["source_run"]==RUN.name
            and rc["preparation"]==mark["preparation"]==read(out/"run.json")["preparation"]==digest(HERE/"preparation.json")
            and rc["checkpoint"]==digest(out/"tarama.json") and mark["trace_sha256"]==digest(out/"izler.jsonl")
            and mark["control_sha256"]==digest(out/"girdiler.json"), "Koşu kimliği")
    for group in ("sources","package"):
        for key,h in prep[group].items():
            f = (ROOT/key).resolve()
            require(f.is_relative_to(ROOT) and digest(f)==h,key)
    expected = {"izler.jsonl","girdiler.json","isaretler_98.tsv","dallar_62.tsv","uyusmazlik.tsv","p500_423.tsv","karsilastirma.json","kontroller.json","result.json","SONUC.md"}
    require(set(rc["outputs"])==expected and all(digest(out/k)==v for k,v in rc["outputs"].items()),"Çıktılar")
    require(not any(z[f] for z in (prep,rc,result) for f in ("applied","production_changed","sealed_test_used",
            "training_applied","calibration_applied")) and not result["independent_evaluation"],"Kapsam")
    require(mark["checks"]==ctrl["checks"]==result["checks"] and
            len(set(mark["checks"]))==len(mark["checks"])==prep["inventory"]["checks"]==rc["checks"]
            and totals==rc["split_counts"]==cmp["totals"] and cmp==result["comparison"],"Sayaçlar")
    meta=read(out/"girdiler.json")
    require(not any(obj["applied"] for obj in (meta,ctrl,cmp)) and not meta["model_scored"]
            and not result["model_scored"] and ctrl["excluded"]==goal["excluded"]
            and len(set(goal["excluded"]))==55 and ctrl["held"]==meta["held"]
            and set(meta["held"])<=set(goal["excluded"]),"Kontrol ayrımı")
    inv=prep["inventory"]
    rows=result["rows"]
    features=read(P417/"isaretler.json")["features"]
    rules=read(P417/"dallar.json")["branches"]
    require(len(rows)==len(features)==totals["features"]==98 and totals["uses"]==131
            and len(cmp["branches"])==totals["branches"]==len(rules)==62
            and totals["levels"]=={"B":3,"A":6,"C":3,"Y":44,"S":42}
            and totals["unresolved_features"]==86 and totals["measured"]==12,"Envanter")
    for x,y in zip(features,rows):
        require(all(x[k]==y[k] for k in ("feature","level","label","guard","branches"))
                and (y["a3"] is not None)==(y["level"]=="B") and
                (y["train"] is not None)==(y["level"] in "BAC"),x["feature"])
    for a,b in zip(rules,cmp["branches"]):
        require(a["id"]==b["branch"] and a["requires"]==b["requires"] and
                set(b["missing"])==set(b["syntax"]+b["semantics"]) and
                set(b["observable"]+b["missing"])==set(b["requires"]),a["id"])
    require(meta["cache"]["parent"]==inv["parent"] and meta["cache"]["delta"]==inv["delta"]
            and meta["counts"]==totals["counts"] and meta["counts"]["uygun"]==totals["compared"]
            and sum(meta["counts"].values())==totals["tokens"]==inv["tokens"] and
            totals["sentences"]==inv["sentences"] and totals["with_observable"]==18
            and totals["all_observable"]==0,"TRAIN")
    counts=Counter()
    seen=set()
    masks=Counter()
    held=[]
    for v in lines(out/"izler.jsonl"):
        sid=v["sid"]
        require(sid not in seen,"Cümle tekrarı")
        seen.add(sid)
        for i,z in enumerate(v["positions"]):
            if isinstance(z,str):
                counts[z]+=1
                if z=="kontrol":
                    held.append(f"{sid}/{i}")
            else:
                require(len(z)==4 and all(0<=x<4096 for x in z) and z[3]<8,sid)
                counts["uygun"]+=1
                masks[tuple(z)]+=1
    require(counts==meta["counts"] and len(seen)==inv["sentences"] and sorted(held)==ctrl["held"]
            and totals["mismatches"]==sum(n for (a,b,c,d),n in masks.items() if a!=b or b!=c or (a&7)!=d)
            and totals["any_signal"]==sum(n for (a,b,c,d),n in masks.items() if a)
            and totals["beyond_a3"]==sum(n for (a,b,c,d),n in masks.items() if a&~7),"İzler")
    require(len(meta["flags"])==len(cmp["counts"])==12 and set(meta["flags"])==set(cmp["counts"]),"Bitler")
    for i,key in enumerate(meta["flags"]):
        feature=next(r for r in rows if r["feature"]==key)
        for j,field in enumerate(meta["fields"]):
            expected_count=None if i>=3 and j==3 else sum(n for z,n in masks.items() if z[j]&(1<<i))
            require(feature[field]==cmp["counts"][key][field]==expected_count,key)
        require(feature["diff"]==sum(n for z,n in masks.items() if
                ((z[0]^z[1])|(z[0]^z[2])|((z[0]^z[3])&7))&(1<<i)),key)
    for f,n in (("isaretler_98.tsv",98),("dallar_62.tsv",62),("uyusmazlik.tsv",totals["mismatches"]),
                ("p500_423.tsv",423)):
        with (out/f).open(encoding="utf-8-sig",newline="") as stream:
            grid=list(csv.reader(stream,delimiter="\t"))
        require(len(grid)==n+1 and all(len(r)==len(grid[0])for r in grid),f)
        if f=="p500_423.tsv":
            require(sum(r[4]=="True" for r in grid[1:])==totals["left_plural"] and
                    sum(r[4] in ("True","False")for r in grid[1:])==totals["left_available"],f)
    print("P501 makbuzu, TRAIN izleri, 98 işaret, 62 dal ve P500 bağlantıları doğrulandı.")


if __name__=="__main__":
    out=(HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    audit(out)
