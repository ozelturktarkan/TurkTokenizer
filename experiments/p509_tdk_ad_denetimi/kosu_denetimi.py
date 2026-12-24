"""Tam veya kısmi P509 kayıtlarını kuralları tekrar çalıştırmadan doğrula."""
from pathlib import Path
import csv
import gzip
import json
from collections import Counter
import sys
if not __package__:
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.p509_tdk_ad_denetimi.hazirla import (
    A1, HERE, ROOT, RUN, SPLIT, digest, read, require,
)


from experiments.p509_tdk_ad_denetimi.sorgu import checksum,validate


def audit(out,receipt):
    prep = read(HERE/"preparation.json")
    rc, mark = read(receipt), read(out/"tarama.json")
    result = read(out/"result.json")
    goal = read(HERE/"hedefler.json")
    ctrl = read(out/"kontroller.json")
    totals = result["totals"]
    require(rc["phase"]==prep["phase"]==result["phase"]=="P509" and rc["split"]==prep["split"]==SPLIT
            and prep["a1_contract_id"]==rc["a1_contract_id"]==A1
            and rc["source_run"]==prep["source_run"]==result["source_run"]==RUN.name
            and rc["preparation"]==mark["preparation"]==read(out/"run.json")["preparation"]==digest(HERE/"preparation.json")
            and rc["checkpoint"]==digest(out/"tarama.json") and mark["trace_sha256"]==digest(out/"izler.jsonl.gz")
            and mark["control_sha256"]==digest(out/"girdiler.json"), "Koşu kimliği")
    for group in ("sources","package"):
        for key,h in prep[group].items():
            f = (ROOT/key).resolve()
            require(f.is_relative_to(ROOT) and digest(f)==h,key)
    expected = {"izler.jsonl.gz","girdiler.json","tdk.json","adlar_318.tsv","ek_izleri.tsv","konumlar_807.tsv","hedef_90.tsv","kontrol_717.tsv","dogru_69.tsv","kontroller.json","result.json","SONUC.md"}
    require(set(rc["outputs"])==expected and all(digest(out/k)==v for k,v in rc["outputs"].items()),"Çıktılar")
    require(not any(z[f] for z in (prep,rc,result) for f in ("applied","production_changed","sealed_test_used",
            "training_applied","calibration_applied")) and not result["independent_evaluation"],"Kapsam")
    require(mark["checks"]==ctrl["checks"]==result["checks"] and
            len(set(mark["checks"]))==len(mark["checks"])==prep["inventory"]["checks"]==rc["checks"]
            and totals==rc["split_counts"],"Sayaçlar")
    def read_tsv(name):
        with (out/name).open(encoding="utf-8-sig",newline="") as fp:
            return list(csv.DictReader(fp,delimiter="\t"))

    words=goal["queries"]
    inv=prep["inventory"]
    data=read(out/"girdiler.json")
    tdk=read(out/"tdk.json")
    answers=tdk["answers"]
    validate(words,answers)
    require(tdk["checksum"]==checksum(answers) and tdk["preparation"]==rc["preparation"] and
            tdk["pending"]==[w for w in words if w not in answers] and
            len(tdk["pending"])==totals["pending"] and tdk["cached"]+tdk["added"]==len(answers)==totals["answered"]
            and (receipt.name=="receipt.partial.json")==bool(tdk["pending"])
            and ctrl["tdk_hash"]==digest(out/"tdk.json") and ctrl["trace_table_hash"]==digest(out/"ek_izleri.tsv"),
            "TDK kapsamı")
    require(words==data["queries"] and len(words)==len(set(words))==318 and not data["applied"],"Sorgular")
    with gzip.open(out/"izler.jsonl.gz","rb") as f:
        traces={r["raw"]:r for r in map(json.loads,f)}
    require(set(traces)==set(goal["forms"]) and len(traces)==inv["forms"] and
            sum(len(r["keys"]) for r in traces.values())==inv["keys"] and
            sum(len(r["traces"]) for r in traces.values())==inv["traces"],"Sabit izler")
    physical=read_tsv("ek_izleri.tsv")
    names=read_tsv("adlar_318.tsv")
    byword={r["word"]:r for r in names}
    require(len(physical)==inv["traces"] and len(names)==318 and sorted(byword)==words and
            Counter(r["state"] for r in names)==result["states"],"Madde sayımı")
    require(all(r["enabled"]==byword[r["word"]]["supported"] for r in physical),"İz durumu")
    merged=read_tsv("konumlar_807.tsv")
    targets=read_tsv("hedef_90.tsv")
    controls=read_tsv("kontrol_717.tsv")
    correct=read_tsv("dogru_69.tsv")
    with (RUN/"konumlar.tsv").open(encoding="utf-8-sig",newline="") as fp:
        orig={r["address"]:r for r in csv.DictReader(fp,delimiter="\t")
              if r["scope"]=="ana" and r["uncovered"]=="True"}
    require(len(merged)==len(orig)==807 and {r["address"] for r in merged}==set(orig)
            and targets==[r for r in merged if r["group"]=="hedef"]
            and controls==[r for r in merged if r["group"]=="kontrol"]
            and correct==[r for r in controls if r["selector"]=="match"]
            and (len(targets),len(controls),len(correct))==(90,717,69),"Gruplar")
    counts=Counter(r["word"] for r in merged)
    for w,n in byword.items():
        require(counts[w]==int(n["positions"]) and (n["pending"]=="True")==(w not in answers)
                and (n["supported"]=="True")==(n["state"]=="ad destekli"),w)
    for row in merged:
        a=row["address"]
        old=orig[a]
        trace=traces[row["raw"]]
        require(all(old[k]==row[k] for k in ("address","raw","document","status","gold","choice","selector","root"))
                and json.loads(row["original_keys"])==trace["keys"]
                and (not row["choice"] or row["choice"] in trace["keys"])
                and (row["group"]=="hedef")==(old["missing_shape"]=="True")
                and row["word"]==trace["word"] and row["state"]==byword[row["word"]]["state"],a)
        candidates=json.loads(row["new_views"])
        rivals=json.loads(row["rivals"])
        require(not set(candidates).intersection(trace["keys"]) and
                sorted(set(candidates)-{old["gold"]})==rivals and bool(rivals)==(row["rival"]=="True")
                and (row["added_hit"]=="True")==(old["gold"] in candidates),a+" rakip")
    for label,items in (("all",merged),("targets",targets),("controls",controls),("correct",correct)):
        group=result["groups"][label]
        require(len(items)==group["n"] and len({r["word"] for r in items})==group["words"],label)
        if label!="all":
            require([r["address"] for r in items]==ctrl["addresses"][label],label)
        for field in ("pending","supported","aligned","added_hit","mixed","rival","from_choice",
                      "rewrite_risk","only_new_hit","choice_kept"):
            require(sum(r[field]=="True" for r in items)==group[field],label+" "+field)
    require(all(r["gold"]==r["choice"] and r["choice_kept"]=="True" for r in correct) and
            totals["guard_rivals"]==len(ctrl["addresses"]["guard_rivals"]) and
            totals["guard_direct"]==len(ctrl["addresses"]["guard_direct"]),"Koruma")
    print("P509 · 318 ad, 807 konum, koruma ve makbuz doğrulandı.")


if __name__=="__main__":
    out=(HERE/"runs"/(HERE/"LATEST_RUN.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    receipt=out/"receipt.json"
    audit(out,receipt if receipt.exists() else out/"receipt.partial.json")
