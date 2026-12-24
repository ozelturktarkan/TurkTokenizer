"""Tamamlanan P499 kayıtlarını kuralları tekrar çalıştırmadan doğrula."""
from pathlib import Path
import csv
import json
from collections import Counter
import sys
if not __package__:
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.p499_tamlayan_ve_sayi.hazirla import (
    A1, HERE, ROOT, RUN, SPLIT, EDGES, digest, read, require, lines,
)


def audit(out):
    prep = read(HERE/"preparation.json")
    rc, mark = read(out/"receipt.json"), read(out/"tarama.json")
    result = read(out/"result.json")
    goal = read(HERE/"hedefler.json")
    ctrl, cmp = read(out/"kontroller.json"), read(out/"karsilastirma.json")
    totals = result["totals"]
    require(rc["phase"]==prep["phase"]==result["phase"]=="P499" and rc["split"]==prep["split"]==SPLIT
            and prep["a1_contract_id"]==rc["a1_contract_id"]==A1
            and rc["source_run"]==prep["source_run"]==result["source_run"]==RUN.name
            and rc["preparation"]==mark["preparation"]==read(out/"run.json")["preparation"]==digest(HERE/"preparation.json")
            and rc["checkpoint"]==digest(out/"tarama.json") and mark["trace_sha256"]==digest(out/"izler.jsonl")
            and mark["control_sha256"]==digest(out/"baglar.jsonl"), "Koşu kimliği")
    for group in ("sources","package"):
        for key,h in prep[group].items():
            f = (ROOT/key).resolve()
            require(f.is_relative_to(ROOT) and digest(f)==h,key)
    expected = {"izler.jsonl","baglar.jsonl","baglantilar.tsv","dallar.tsv","kayiplar.tsv","denetimler.tsv","aileler.tsv","karsilastirma.json","kontroller.json","result.json","SONUC.md"}
    require(set(rc["outputs"])==expected and all(digest(out/k)==v for k,v in rc["outputs"].items()),"Çıktılar")
    require(not any(z[f] for z in (prep,rc,result) for f in ("applied","production_changed","sealed_test_used",
            "training_applied","calibration_applied")) and not result["independent_evaluation"],"Kapsam")
    require(mark["checks"]==ctrl["checks"]==result["checks"] and
            len(set(mark["checks"]))==len(mark["checks"])==prep["inventory"]["checks"]==rc["checks"]
            and totals==rc["split_counts"]==cmp["totals"] and cmp==result["comparison"],"Sayaçlar")
    require(not cmp["applied"] and not ctrl["applied"] and ctrl["rows"]==result["controls"]
            and ctrl["excluded"]==goal["excluded"] and len(set(goal["excluded"]))==55,"Kapsam")
    old=list(lines(RUN/"baglar.jsonl"))
    data=list(lines(out/"baglar.jsonl"))
    refs={tuple(r["addresses"]):r for r in lines(EDGES)}
    focus=[v for v in data if v["detail"]]
    require(len(old)==len(data)==len(refs)==totals["links"]==3532
            and len(focus)==len(result["rows"])==totals["focus"]==423 and totals["other"]==3109,"Bağ sayısı")
    for v,past in zip(data,old):
        ids=v["positions"]
        require(not v["applied"] and ids==past["positions"] and v["raw"]==past["raw"]
                and v["pairs"]==past["valid"] and bool(v["detail"])==bool(past["plural"])
                and not set(ids).intersection(goal["excluded"]),ids)
        if v["detail"]:
            m=v["detail"]["modes"]
            require(m["once"]==list(range(len(v["pairs"]))) and v["gate"]=="hypothesis"
                    and [v["pairs"][j] for j in m["ilgi"]]==past["plural"]
                    and set(m["zorla"])<=set(m["ilgi"]) and m["temkinli"] in ([],m["ilgi"]),ids)
    for v,row in zip(focus,result["rows"]):
        ref=refs[tuple(v["positions"])]
        d=v["detail"]
        require(v["positions"]==[row["left"],row["right"]] and row["source"]==[ref["left"]["gold_key"],ref["right"]["gold_key"]]
                and set(d["exact"])<=set(d["second"])<=set(ref["left"]["keys"]),"Kaynak")
        eligible=all(ref[k]["status"] in ("unique","multiple") for k in ("left","right"))
        require((row["status"]=="mevcut")==eligible,"Karşılaştırma kapsamı")
        for name,indices in d["modes"].items():
            offered=[v["pairs"][i]for i in indices]
            require(len(set(indices))==len(indices) and row["modes"][name]==dict(count=len(offered),
                    hit=(row["source"] in offered) if eligible else None),"Çift")
        for g in d["groups"]:
            require(all(set(ks)<=set(g["available"][c]) for c,ks in g["linked"].items())
                    and all(set(ks)<=set(ref["right"]["keys"])for ks in g["available"].values()),"Aile")
    rows=result["rows"]
    require(totals["status"]==Counter(v["status"]for v in rows) and
            totals["affected"]==sum(bool(v["losses"])for v in rows) and
            totals["losses"]==Counter(t for v in rows for t in v["losses"]) and
            totals["families"]==sum(len(v["detail"]["groups"])for v in focus),"Ölçüm")
    for name,t in totals["modes"].items():
        values=[v["modes"][name] for v in rows]
        require(t["pairs"]==sum(x["count"]for x in values) and t["hit"]==sum(x["hit"] is True for x in values)
                and t["active"]==sum(bool(x["count"])for x in values) and
                t["lost"]==totals["modes"]["once"]["hit"]-t["hit"] and
                t["single_hit"]==sum(x["count"]==1 and x["hit"] is True for x in values)
                and t["single_miss"]==sum(x["count"]==1 and x["hit"] is False for x in values),name)
    require(totals["modes"]["ilgi"]["pairs"]==1206 and totals["signals"]["mixed"]==6
            and all(n==sum(v[k] is True for v in rows)for k,n in totals["signals"].items()),"K05.4")
    require([v["code"] for v in cmp["branches"]]==goal["branches"][:3],"Dallar")
    for v in cmp["branches"]:
        code=v["code"]
        require(v["links"]==sum(code in r["codes"]for r in rows) and
                v["pairs"]==sum(len(r["detail"]["branches"][code])for r in focus)
                and v["source_pairs"]==sum(code in r["source_codes"]for r in rows),code)
    records=list(lines(out/"izler.jsonl"))
    require(len(records)==len(ctrl["rows"])==13 and not any(v["applied"]for v in records)
            and {v["position"] for v in records}==set(goal["numbers"]+goal["persons"])
            and Counter(v["group"]for v in ctrl["rows"])=={"sayı":6,"tekil kontrol":1,"ikinci kişi":6},"Kontroller")
    for v,r in zip(records,ctrl["rows"]):
        require(v["position"]==r["position"] and len(v["paths"])==r["paths"],"Kontrol adresi")
    for f,n in (("baglantilar.tsv",423),("aileler.tsv",totals["families"]),("dallar.tsv",3),
                ("kayiplar.tsv",totals["affected"]),("denetimler.tsv",13)):
        with (out/f).open(encoding="utf-8-sig",newline="") as file:
            tab = list(csv.reader(file,delimiter="\t"))
        require(len(tab)==n+1 and all(len(row)==len(tab[0]) for row in tab),f)
    print("P499 makbuzu, 423 bağlantı, 3.109 karşılaştırma ve 13 kontrol doğrulandı.")


if __name__=="__main__":
    out = (HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    audit(out)
