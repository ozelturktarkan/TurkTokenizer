"""Tamamlanan P497 kayıtlarını kuralları tekrar çalıştırmadan doğrula."""
from pathlib import Path
import csv
import json
from collections import Counter
import sys
if not __package__:
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.p497_ortak_dal_denetimi.hazirla import (
    A1, HERE, ROOT, RUN, SPLIT, digest, read, require, lines,
)


def audit(out):
    prep = read(HERE/"preparation.json")
    rc, mark = read(out/"receipt.json"), read(out/"tarama.json")
    result = read(out/"result.json")
    goal = read(HERE/"hedefler.json")
    ctrl, cmp = read(out/"kontroller.json"), read(out/"karsilastirma.json")
    totals = result["totals"]
    require(rc["phase"]==prep["phase"]==result["phase"]=="P497" and rc["split"]==prep["split"]==SPLIT
            and prep["a1_contract_id"]==rc["a1_contract_id"]==A1
            and rc["source_run"]==prep["source_run"]==result["source_run"]==RUN.name
            and rc["preparation"]==mark["preparation"]==read(out/"run.json")["preparation"]==digest(HERE/"preparation.json")
            and rc["checkpoint"]==digest(out/"tarama.json") and mark["trace_sha256"]==digest(out/"izler.jsonl")
            and mark["control_sha256"]==digest(out/"baglar.jsonl"), "Koşu kimliği")
    for group in ("sources","package"):
        for key,h in prep[group].items():
            f = (ROOT/key).resolve()
            require(f.is_relative_to(ROOT) and digest(f)==h,key)
    expected = {"izler.jsonl","baglar.jsonl","dallar.tsv","adresler.tsv","uyarilar.tsv","kesisimler.tsv","bag_kontrol.tsv","koruma.tsv","karsilastirma.json","kontroller.json","result.json","SONUC.md"}
    require(set(rc["outputs"])==expected and all(digest(out/k)==v for k,v in rc["outputs"].items()),"Çıktılar")
    require(not any(z[f] for z in (prep,rc,result) for f in ("applied","production_changed","sealed_test_used",
            "training_applied","calibration_applied")) and not result["independent_evaluation"],"Kapsam")
    require(mark["checks"]==ctrl["checks"]==result["checks"] and
            len(set(mark["checks"]))==len(mark["checks"])==prep["inventory"]["checks"]==rc["checks"]
            and totals==rc["split_counts"]==cmp["totals"] and cmp==result["comparison"],"Sayaçlar")
    records=list(lines(out/"izler.jsonl"))
    links=list(lines(out/"baglar.jsonl"))
    require(len(records)==totals["inputs"]==393 and len(links)==totals["links"]==3532
            and not cmp["applied"] and not ctrl["applied"],"Kapsam")
    anchors={v["anchor"] for v in records}
    require(anchors=={k for vs in goal["anchors"].values() for k in vs} and len(anchors)==totals["anchors"]==310
            and len(set(goal["excluded"]))==55 and ctrl["excluded"]==goal["excluded"]
            and not anchors.intersection(goal["excluded"]),"Adresler")
    require(Counter(r["split"] for r in records)=={"TRAIN":385,"CALIB":8}
            and len({r["anchor"] for r in records if r["split"]=="CALIB"})==4,"Bölümler")
    groups={}
    for r in records:
        pos=r["position"]
        groups.setdefault((r["split"],pos),[]).append(r)
        require(not r["applied"] and r["anchor"] in goal["anchors"][str(r["package"])]
                and pos not in goal["excluded"] and set(r["paths"])<=set(r["keys"]),pos)
        available=set()
        for e in r["evidence"]:
            code=e["code"]
            given=set(r["branches"][code])
            missing=set(e["missing"])
            bad=set(e["mismatch"])
            good=set(e["valid"])
            require(code in goal["branches"] and len(given)==e["offered"] and missing==given-set(r["keys"])
                    and bad|good==given-missing and not bad&good,pos)
            available.update(good)
        require(r["paths"]==([] if r["state"]=="incele" else sorted(available)),pos)
    entries=result["rows"]
    require(len(entries)==len(groups)==totals["targets"] and len({(v["split"],v["position"]) for v in entries})==len(groups),
            "Tekil ölçümler")
    old={v["position"]:v for v in lines(RUN/"izler.jsonl")}
    require(len(old)==totals["current"]==5966 and totals["offered"]==293
            and sum(bool(v["modes"]["context"])for v in old.values())==293,"P496")
    for v in entries:
        pos=v["position"]
        rs=groups[v["split"],pos]
        active=[set(r["paths"]) for r in rs if r["paths"]]
        match=old.get(pos)
        same=bool(v["split"]=="TRAIN" and match and all(r["raw"]==match["raw"] for r in rs))
        require(v["same"]==same and v["p496"]==(match["modes"]["context"] if same else [])
                and len(active)==v["active"] and [r["package"] for r in rs]==v["packages"],pos)
        if v["state"] in ("yazım ayrışması","iz uyuşmazlığı") or not active:
            require(not v["paths"],pos)
        else:
            require(set(v["paths"])==set.intersection(*active),pos)
    train=[r for r in entries if r["split"]=="TRAIN"]
    require(totals["states"]==Counter(r["state"] for r in train) and totals["overlap"]==Counter(r["overlap"] for r in train)
            and totals["train"]==len(train) and totals["calib"]==len(entries)-len(train)
            and totals["single"]==sum(len(r["paths"])==1 for r in train)
            and totals["multiple"]==sum(len(r["paths"])>1 for r in train)
            and totals["active"]==totals["single"]+totals["multiple"]
            and totals["reviews"]==sum(r["state"] in ("incele","bağ yok") for r in records),"Kesişimler")
    require(len(cmp["branches"])==totals["branches"]==26 and
            {r["code"] for r in cmp["branches"]}==set(goal["branches"]),"Dal envanteri")
    require(len(cmp["pairs"])==len({tuple(r["positions"]) for r in links})==3532 and
            totals["link_status"]==Counter(r["status"] for r in cmp["pairs"])
            and totals["pair_count"]==sum(len(r["pairs"]) for r in links)
            and totals["rejected_pairs"]==sum(r["unmatched"] for r in links),"Bağ sayıları")
    for a,b in zip(links,cmp["pairs"]):
        require(not a["applied"] and [b["left"],b["right"]]==a["positions"]
                and set(map(tuple,a["plural"]))<=set(map(tuple,a["valid"]))<=set(map(tuple,a["pairs"]))
                and len(a["valid"])==b["valid"] and len(a["plural"])==b["plural"]
                and b["prior"]==b["valid"]+a["unmatched"],"Çift bütünlüğü")
    require(ctrl["rows"]==result["controls"] and totals["controls"]==Counter(r["group"] for r in ctrl["rows"])
            and totals["controls"]=={"çoklu":10,"açık ilişki":6,"varlık":60}
            and all(r["baseline"]==old[r["position"]]["modes"]["context"] for r in ctrl["rows"]),"Koruma")
    for f,n in (("dallar.tsv",26),("adresler.tsv",len(entries)),("uyarilar.tsv",totals["reviews"]),
                ("kesisimler.tsv",len(cmp["overlaps"])),("bag_kontrol.tsv",3532),("koruma.tsv",76)):
        with (out/f).open(encoding="utf-8-sig",newline="") as file:
            tab = list(csv.reader(file,delimiter="\t"))
        require(len(tab)==n+1 and all(len(row)==len(tab[0]) for row in tab),f)
    print("P497 makbuzu, 26 dal, 310 ana adres ve 3.532 bağlantı doğrulandı.")


if __name__=="__main__":
    out = (HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    audit(out)
