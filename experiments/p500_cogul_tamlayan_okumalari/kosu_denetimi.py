"""Tamamlanan P500 kayıtlarını kuralları tekrar çalıştırmadan doğrula."""
from pathlib import Path
import csv
import json
from collections import Counter
import sys
if not __package__:
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.p500_cogul_tamlayan_okumalari.hazirla import (
    A1, HERE, ROOT, RUN, SPLIT, EDGES, digest, read, require, lines,
)


def audit(out):
    prep = read(HERE/"preparation.json")
    rc, mark = read(out/"receipt.json"), read(out/"tarama.json")
    result = read(out/"result.json")
    goal = read(HERE/"hedefler.json")
    ctrl, cmp = read(out/"kontroller.json"), read(out/"karsilastirma.json")
    totals = result["totals"]
    require(rc["phase"]==prep["phase"]==result["phase"]=="P500" and rc["split"]==prep["split"]==SPLIT
            and prep["a1_contract_id"]==rc["a1_contract_id"]==A1
            and rc["source_run"]==prep["source_run"]==result["source_run"]==RUN.name
            and rc["preparation"]==mark["preparation"]==read(out/"run.json")["preparation"]==digest(HERE/"preparation.json")
            and rc["checkpoint"]==digest(out/"tarama.json") and mark["trace_sha256"]==digest(out/"izler.jsonl")
            and mark["control_sha256"]==digest(out/"baglar.jsonl"), "Koşu kimliği")
    for group in ("sources","package"):
        for key,h in prep[group].items():
            f = (ROOT/key).resolve()
            require(f.is_relative_to(ROOT) and digest(f)==h,key)
    expected = {"izler.jsonl","baglar.jsonl","baglantilar.tsv","aday_ciftleri.tsv","ayrisma_36.tsv","etki.tsv","koruma.tsv","karsilastirma.json","kontroller.json","result.json","SONUC.md"}
    require(set(rc["outputs"])==expected and all(digest(out/k)==v for k,v in rc["outputs"].items()),"Çıktılar")
    require(not any(z[f] for z in (prep,rc,result) for f in ("applied","production_changed","sealed_test_used",
            "training_applied","calibration_applied")) and not result["independent_evaluation"],"Kapsam")
    require(mark["checks"]==ctrl["checks"]==result["checks"] and
            len(set(mark["checks"]))==len(mark["checks"])==prep["inventory"]["checks"]==rc["checks"]
            and totals==rc["split_counts"]==cmp["totals"] and cmp==result["comparison"],"Sayaçlar")
    require(not cmp["applied"] and not ctrl["applied"] and ctrl["rows"]==result["controls"]
            and ctrl["excluded"]==goal["excluded"] and len(set(goal["excluded"]))==55,"Kapsam")
    archive=read(RUN/"result.json")
    require(ctrl["rows"]==archive["controls"] and digest(out/"izler.jsonl")==digest(RUN/"izler.jsonl")
            and len(ctrl["rows"])==totals["controls"]==13,"13 eski kontrol")
    old=list(lines(RUN/"baglar.jsonl"))
    data=list(lines(out/"baglar.jsonl"))
    candidates={tuple(r["addresses"]):(set(r["left"]["keys"]),set(r["right"]["keys"])) for r in lines(EDGES)}
    require(len(old)==len(data)==len(candidates)==totals["links"]==3532,"Kayıt sayısı")
    focus=[]
    for r,v in zip(data,old):
        ids=r["positions"]
        require(not r["applied"] and not set(ids).intersection(goal["excluded"]) and ids==v["positions"]
                and r["raw"]==v["raw"] and r["pairs"]==v["pairs"] and
                (r["extra"] is None)==(v["detail"] is None),ids)
        if r["extra"] is not None:
            focus.append(r)
    rows=result["rows"]
    require(len(focus)==totals["focus"]==len(rows)==len(archive["rows"])==423
            and len(data)-len(focus)==totals["other"]==3109,"Kapsam")
    witnesses=0
    for v,row,ref in zip(focus,rows,archive["rows"]):
        ids=v["positions"]
        require([row["left"],row["right"]]==[ref["left"],ref["right"]]==ids and
                row["status"]==ref["status"] and row["modes"]["once"]==ref["modes"]["once"]
                and bool(row["group"])==(ref["modes"]["once"]["hit"] is False),ids)
        base=set(map(tuple,v["pairs"]))
        pools={m:set(base) for m in goal["modes"]}
        source=tuple(ref["source"])
        available=ref["status"]=="mevcut"
        kinds={"sol_eylem","sag_eylem","zamir","zamir_eylem","yan"}
        require(set(v["extra"])==kinds,"Türler")
        side=set()
        left,right=candidates[tuple(ids)]
        for code,records in v["extra"].items():
            for a,b,i in records:
                require(0<=i<len(v["pairs"]) and a in left and b in right and (a,b) not in base,ids)
                x,y=v["pairs"][i]
                if code in ("sol_eylem","zamir"):
                    require(y==b and x!=a,ids)
                if code in ("sag_eylem","yan"):
                    require(x==a and y!=b,ids)
                if code=="zamir_eylem":
                    require([a,y,i] in v["extra"]["zamir"] or (a,y) in base or
                            any(a==k and y==h for k,h,_ in v["extra"]["zamir"]),ids)
                witnesses+=1
                if code=="yan":
                    side.add((a,b))
                else:
                    pools["ortak"].add((a,b))
                    if code!="zamir_eylem":
                        pools["zamir" if code=="zamir" else "eylem"].add((a,b))
        require(not side.intersection(pools["ortak"]) and
                row["side"]==dict(count=len(side),hit=source in side if available else None),ids)
        for name,pairs in pools.items():
            require(row["modes"][name]==dict(count=len(pairs),hit=source in pairs if available else None),ids)
        require(row["added"]==len(pools["ortak"]-base) and
                row["narrow_loss"]==("ilgi seçimi" in ref["losses"]),ids)
    require(totals["witnesses"]==witnesses and totals["status"]==Counter(v["status"] for v in rows)
            and totals["old_miss"]==sum(bool(v["group"]) for v in rows)==36
            and totals["narrow_kept"]==5 and totals["clauses"]==sum(v["side"]["count"]for v in rows)
            and totals["clause_links"]==sum(bool(v["side"]["count"])for v in rows)
            and totals["clause_match"]==sum(v["side"]["hit"] is True for v in rows)
            and totals["unresolved"]==sum(v["side"]["hit"] is False and v["modes"]["ortak"]["hit"] is False
                                       for v in rows),"Sayaçlar")
    require({v["group"]:v["total"] for v in cmp["groups"]}==Counter(r["group"]for r in rows if r["group"]),
            "Önceki gruplar")
    for g in cmp["groups"]:
        group=[v for v in rows if v["group"]==g["group"]]
        require(g["joint"]==sum(v["modes"]["ortak"]["hit"]for v in group)
                and g["side"]==sum(v["side"]["hit"]for v in group),"Grup")
    for mode in goal["modes"]:
        t=totals["modes"][mode]
        outcomes=[(r["modes"]["once"],r["modes"][mode])for r in rows]
        require(t["pairs"]==sum(b["count"] for a,b in outcomes)
                and t["hit"]==sum(b["hit"] is True for a,b in outcomes)==357+t["gain"]
                and t["lost"]==0 and t["changed"]==sum(a["count"]<b["count"]for a,b in outcomes)
                and t["opened"]==sum(a["count"]==1<b["count"] for a,b in outcomes)
                and t["opened_match"]==sum(a["count"]==1<b["count"] and a["hit"] is True for a,b in outcomes)
                and t["single_hit"]==sum(b["count"]==1 and b["hit"] is True for a,b in outcomes)
                and t["single_miss"]==sum(b["count"]==1 and b["hit"] is False for a,b in outcomes),mode)
    for f,n in (("baglantilar.tsv",423),("ayrisma_36.tsv",36),("aday_ciftleri.tsv",witnesses),
                ("etki.tsv",4),("koruma.tsv",13)):
        with (out/f).open(encoding="utf-8-sig",newline="") as file:
            tab = list(csv.reader(file,delimiter="\t"))
        require(len(tab)==n+1 and all(len(row)==len(tab[0]) for row in tab),f)
    print("P500 makbuzu, 423 odak, 36 ayrışma ve 13 kontrol doğrulandı.")


if __name__=="__main__":
    out = (HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    audit(out)
