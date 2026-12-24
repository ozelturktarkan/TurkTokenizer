"""Tamamlanan P510 kayıtlarını kuralları tekrar çalıştırmadan doğrula."""
from pathlib import Path
import csv
import gzip
import json
from collections import Counter
import sys
if not __package__:
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.p510_kok_siniri_cekim.hazirla import (
    A1, HERE, ROOT, RUN, SPLIT, digest, read, require,
)


def audit(out):
    receipt=out/"receipt.json"
    prep = read(HERE/"preparation.json")
    rc, mark = read(receipt), read(out/"tarama.json")
    result = read(out/"result.json")
    goal = read(HERE/"hedefler.json")
    ctrl = read(out/"kontroller.json")
    totals = result["totals"]
    require(rc["phase"]==prep["phase"]==result["phase"]=="P510" and rc["split"]==prep["split"]==SPLIT
            and prep["a1_contract_id"]==rc["a1_contract_id"]==A1
            and rc["source_run"]==prep["source_run"]==result["source_run"]==RUN.name
            and rc["preparation"]==mark["preparation"]==read(out/"run.json")["preparation"]==digest(HERE/"preparation.json")
            and rc["checkpoint"]==digest(out/"tarama.json") and mark["trace_sha256"]==digest(out/"izler.jsonl.gz")
            and mark["control_sha256"]==digest(out/"girdiler.json"), "Koşu kimliği")
    for group in ("sources","package"):
        for key,h in prep[group].items():
            f = (ROOT/key).resolve()
            require(f.is_relative_to(ROOT) and digest(f)==h,key)
    expected = {"izler.jsonl.gz","girdiler.json","sinirlar.tsv","konumlar_807.tsv","kaynak_630.tsv","coklu_57.tsv","koruma_69.tsv","secimler_89.tsv","kisi_6.tsv","kontroller.json","result.json","SONUC.md"}
    require(set(rc["outputs"])==expected and all(digest(out/k)==v for k,v in rc["outputs"].items()),"Çıktılar")
    require(not any(z[f] for z in (prep,rc,result) for f in ("applied","production_changed","sealed_test_used",
            "training_applied","calibration_applied")) and not result["independent_evaluation"],"Kapsam")
    require(mark["checks"]==ctrl["checks"]==result["checks"] and
            len(set(mark["checks"]))==len(mark["checks"])==prep["inventory"]["checks"]==rc["checks"]
            and totals==rc["split_counts"],"Sayaçlar")
    def read_tsv(name):
        with (out/name).open(encoding="utf-8-sig",newline="") as fp:
            return list(csv.DictReader(fp,delimiter="\t"))

    data=read(out/"girdiler.json")
    inv=prep["inventory"]
    require(not any(z["labels_changed"] for z in (ctrl,result)) and not result["model_scored"]
            and not data["applied"] and data["source_run"]==RUN.name,"Değişiklik sınırı")
    traces=read_tsv("sinirlar.tsv")
    with gzip.open(out/"izler.jsonl.gz","rb") as f:
        frozen=[json.loads(line) for line in f]
    blind={v["address"]:v for v in frozen}
    require(len(traces)==len(data["paths"])==inv["traces"] and len(data["forms"])==inv["forms"]
            and len(blind)==len(frozen)==inv["positions"] and
            {a:v["raw"] for a,v in blind.items()}==goal["samples"],"Kayıt kapsamı")
    ledger={}
    for r in traces:
        raw=r["raw"]
        src=json.loads(r["original"])
        alt=json.loads(r["view"])
        n=int(r["cut"])
        require(src[2][:n]==json.loads(r["prefix"]) and
                src[2][n:]==json.loads(r["tail"])==alt[2] and src[3]==alt[3]==r["end"]
                and alt[:2]==[r["word"],"NOUN"] and r["original"] in data["forms"][raw]["keys"],
                "Zincir "+raw)
        if r["enabled"]=="True":
            ledger.setdefault(raw,set()).add((r["original"],r["view"]))
    for raw,info in data["forms"].items():
        require(ledger.get(raw,set())==set(map(tuple,info["edges"])) and
                {v for _,v in info["edges"]}==set(info["views"]),raw)
    with (RUN/"konumlar_807.tsv").open(encoding="utf-8-sig",newline="") as fp:
        old={r["address"]:r for r in csv.DictReader(fp,delimiter="\t")}
    rows=read_tsv("konumlar_807.tsv")
    current={r["address"]:r for r in rows}
    require(len(rows)==len(current)==807 and current.keys()==old.keys()==blind.keys(),"Adres eşlemesi")
    def cell(v):
        text=v.replace("\r"," ").replace("\n"," ").replace("\t"," ")
        return "'"+text if text.lstrip().startswith(("=","+","-","@")) else text
    for a,r in current.items():
        base=old[a]
        require(all(r[k]==base[k] for k in ("raw","word","document","group","gold","choice","original_keys","selector"))
                and r["retained_choice"]==base["choice"] and r["views"]==base["new_views"]
                and r["direct"]==base["from_gold"] and r["exact"]==base["correct"]
                and (not r["choice"] or r["choice"] in json.loads(r["original_keys"]))
                and all(r[k]==cell(blind[a][k]) for k in ("cue","suggest","evidence","context")),a)
    groups={"all":rows,"direct":[r for r in rows if r["direct"]=="True"],
            "controls":[r for r in rows if r["group"]=="kontrol"],
            "targets":[r for r in rows if r["group"]=="hedef"],
            "multiple":[r for r in rows if old[r["address"]]["mixed"]=="True"],
            "correct":[r for r in rows if r["selector"]=="match"],
            "choices":[r for r in rows if r["choice"]],
            "focus":[r for r in rows if r["address"] in ctrl["focus"]]}
    for k,file in (("direct","kaynak_630.tsv"),("multiple","coklu_57.tsv"),
                   ("correct","koruma_69.tsv"),("choices","secimler_89.tsv")):
        require(read_tsv(file)==groups[k],k)
    focus=read_tsv("kisi_6.tsv")
    require(len(focus)==6 and {r["address"] for r in focus}==set(read(HERE/"inceleme.json")["notes"]) and
            all(r["label_changed"]=="False" and r["cue"]==blind[r["address"]]["cue"] for r in focus)
            and Counter(r["raw"] for r in focus)=={"başkanlığında":5,"uzaklığında":1},"Kişi kayıtları")
    for k,items in groups.items():
        g=result["groups"][k]
        require(len(items)==g["n"]==inv.get(k,807),k+" boyut")
        for field in ("direct","anchor","boundary_only","additional_tail","person","case","other",
                      "exact","kept","split_hit","rewrite_risk","indirect_risk"):
            require(sum(r[field]=="True" for r in items)==g[field],k+" "+field)
    require(totals["correct_kept"]==totals["correct"]==69 and totals["retained"]==89 and
            {r["address"]:r["choice"] for r in groups["choices"]}==ctrl["original_choice"]
            and totals["boundary_only"]+totals["also_other_tails"]==630 and
            sum(result["multiple_axes"].values())==57,"Koruma")
    print("P510 · Makbuz, 807 konum, çekim zincirleri, 89 seçim ve altı bağlam doğrulandı.")


if __name__=="__main__":
    out=(HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    audit(out)
