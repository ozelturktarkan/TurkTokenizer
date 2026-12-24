"""Tamamlanan P508 kayıtlarını kuralları tekrar çalıştırmadan doğrula."""
from pathlib import Path
import csv
import gzip
import json
from collections import Counter
import sys
if not __package__:
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.p508_train_lik_aktarimi.hazirla import (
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
    require(rc["phase"]==prep["phase"]==result["phase"]=="P508" and rc["split"]==prep["split"]==SPLIT
            and prep["a1_contract_id"]==rc["a1_contract_id"]==A1
            and rc["source_run"]==prep["source_run"]==result["source_run"]==RUN.name
            and rc["preparation"]==mark["preparation"]==read(out/"run.json")["preparation"]==digest(HERE/"preparation.json")
            and rc["checkpoint"]==digest(out/"tarama.json") and mark["trace_sha256"]==digest(out/"izler.jsonl.gz")
            and mark["control_sha256"]==digest(out/"girdiler.json"), "Koşu kimliği")
    for group in ("sources","package"):
        for key,h in prep[group].items():
            f = (ROOT/key).resolve()
            require(f.is_relative_to(ROOT) and digest(f)==h,key)
    expected = {"izler.jsonl.gz","girdiler.json","konumlar.tsv","kokler.tsv","rakipler.tsv","disarida.tsv","kontroller.json","result.json","SONUC.md"}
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
    require(len(data["pairs"])==inv["registry_pairs"] and data["parent"]==inv["parent"]
            and data["replaced"]+data["unused_delta"]==inv["delta"]
            and len(data["queries"])==inv["queries"] and not data["applied"],"Önbellek")
    seen=set()
    with gzip.open(out/"izler.jsonl.gz","rb") as f:
        for info in map(json.loads,f):
            w=info["raw"]
            require(w not in seen and info["keys"]==sorted(set(info["keys"])),"Yazım veya anahtar")
            seen.add(w)
            for t in info["traces"]:
                require(t["original"] in info["keys"],"Özgün yol")
                if t["view"]:
                    require(t["ids"] and "1" not in t["flags"] and
                            t["source"]==("TDK" if t["lemma"] in data["queries"] else "P21")
                            and t["record"] in data["pairs"] and
                            t["partner"]==data["pairs"][t["record"]]["hard_id"],"Ek kanıtı")
    require(len(seen)==inv["parent"],"İz sayısı")
    details=read_tsv("konumlar.tsv")
    dropped=read_tsv("disarida.tsv")
    roots=read_tsv("kokler.tsv")
    rivals=read_tsv("rakipler.tsv")
    kept={r["address"] for r in details}
    excluded={r["address"] for r in dropped}
    require(ctrl["held"]==goal["samples"] and len(ctrl["held"])==91 and
            set(ctrl["held"])=={r["address"] for r in dropped if r["reason"]=="P507"} and
            not kept & excluded and len(excluded)==len(dropped) and len(kept)==len(details)==totals["details"],
            "Adres ayrımı")
    groups={k:Counter(v) for k,v in result["groups"].items()}
    main,correct,control=groups["all"],groups["correct"],groups["reserved"]
    require(ctrl["drops"]==result["drops"] and ctrl["drop_correct"]==result["drop_correct"] and
            sum(ctrl["ledger"].values())==totals["tokens"]==inv["tokens"] and
            sum(ctrl["choices"].values())==inv["proposals"] and
            sum(ctrl["drops"].values())+main["n"]+control["n"]==inv["comparable"] and
            correct["n"]+control["correct"]+sum(ctrl["drop_correct"].values())==inv["correct"] and
            totals["retained"]==totals["correct"]==correct["n"]==correct["retained"],"Kapsam")
    scored=[r for r in details if r["scope"]=="ana"]
    right=[r for r in scored if r["selector"]=="match"]
    require(len(details)-len(scored)==control["n"] and len(roots)==totals["roots"] and
            sum(int(r["n"]) for r in roots)==sum(r["soft"]=="True" or r["opportunity"]=="True" for r in scored),
            "Konum ve kök dökümleri")
    require(all(r["gold"]==r["choice"] for r in right) and
            {r["address"] for r in right if r["rival"]=="True"}=={r["address"] for r in rivals} and
            len({r["address"] for r in rivals if r["selected_origin"]=="True"})==totals["direct"] and
            all(r["gold"]!=r["new_view"] for r in rivals),"Doğru öneri ve rakipler")
    for subset,counts in ((scored,main),(right,correct),([r for r in scored if r["fresh"]=="True"],groups["fresh"])):
        for k in ("opportunity","soft","supported","aligned","added_hit","native_hit","prior_hit","rival",
                  "from_choice","rewrite_risk","missing_shape","new_pair_aligned","tdk_aligned","p21_aligned"):
            require(sum(r[k]=="True" for r in subset)==counts[k],"Ayrıntı "+k)
    require(len({r["root"] for r in roots if int(r["new_pair_aligned"])})==
            main["roots"].get("new_pair_aligned",0),"Yeni kökler")
    print("P508 · Kaynaklar, koruma grubu, yeni kökler ve çıktı sayıları doğrulandı.")


if __name__=="__main__":
    out=(HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    audit(out)
