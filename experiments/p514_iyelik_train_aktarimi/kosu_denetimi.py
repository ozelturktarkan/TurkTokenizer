"""Tamamlanan P514 kayıtlarını kuralları tekrar çalıştırmadan doğrula."""
from pathlib import Path
import csv
import gzip
import json
from collections import Counter
import sys
if not __package__:
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.p514_iyelik_train_aktarimi.hazirla import (
    A1, HERE, ROOT, RUN, table, SPLIT, digest, read, require,
)


def audit(out):
    receipt=out/"receipt.json"
    prep = read(HERE/"preparation.json")
    rc, mark = read(receipt), read(out/"tarama.json")
    result = read(out/"result.json")
    goal = read(HERE/"hedefler.json")
    ctrl = read(out/"kontroller.json")
    totals = result["totals"]
    require(rc["phase"]==prep["phase"]==result["phase"]=="P514" and rc["split"]==prep["split"]==SPLIT
            and prep["a1_contract_id"]==rc["a1_contract_id"]==A1
            and rc["source_run"]==prep["source_run"]==result["source_run"]==RUN.name
            and rc["preparation"]==mark["preparation"]==read(out/"run.json")["preparation"]==digest(HERE/"preparation.json")
            and rc["checkpoint"]==digest(out/"tarama.json") and mark["trace_sha256"]==digest(out/"izler.jsonl.gz")
            and mark["control_sha256"]==digest(out/"girdiler.json"), "Koşu kimliği")
    for group in ("sources","package"):
        for key,h in prep[group].items():
            f = (ROOT/key).resolve()
            require(f.is_relative_to(ROOT) and digest(f)==h,key)
    expected = {'girdiler.json', 'ek_ipuclari.tsv', 'ikinci_ucuncu.tsv', 'karsilastirma_231.tsv', 'result.json', 'kontroller.json', 'kapsam.json', 'SONUC.md', 'kisiler.tsv', 'ikinci_tekil.tsv', 'izler.jsonl.gz', 'koruma_69.tsv'}
    require(set(rc["outputs"])==expected and all(digest(out/k)==v for k,v in rc["outputs"].items()),"Çıktılar")
    require(not any(z[f] for z in (prep,rc,result) for f in ("applied","production_changed","sealed_test_used",
            "training_applied","calibration_applied")) and not result["independent_evaluation"],"Kapsam")
    require(mark["checks"]==ctrl["checks"]==result["checks"] and
            len(set(mark["checks"]))==len(mark["checks"])==prep["inventory"]["checks"]==rc["checks"]
            and totals==rc["split_counts"],"Sayaçlar")
    def read_tsv(name):
        with (out/name).open(encoding="utf-8-sig",newline="") as fp:
            return list(csv.DictReader(fp,delimiter="\t"))

    info=read(out/"girdiler.json")
    coverage=read(out/"kapsam.json")
    inv=prep["inventory"]
    require(coverage==result["coverage"] and ctrl["excluded"]==goal["samples"]
            and info["tokens"]==inv["tokens"]==totals["tokens"] and info["sentences"]==inv["sentences"]
            and info["excluded"]==len(ctrl["excluded"])==totals["excluded"]==807
            and totals["positions"]==sum(coverage["outside"].values())==inv["tokens"]-807
            and totals["correct"]==inv["correct"]-69 and totals["proposals"]==inv["proposals"]-89
            and totals["comparable"]==inv["comparable"]-807==sum(coverage["filter"].values())
            and totals["changed_choices"]==0 and not result["labels_changed"] and not result["model_scored"],
            "Envanter")
    for name,source,count in (("karsilastirma_231.tsv","kisi_231.tsv",231),("koruma_69.tsv","koruma_69.tsv",69)):
        old=read_tsv(name)
        require(digest(out/name)==digest(RUN/source) and len(old)==count and
                {r["address"] for r in old}<=goal["samples"].keys(),name)
    require(len(ctrl["pending"])==3 and set(ctrl["pending"])==
            {r["address"] for r in table(RUN/"erteleme_12.tsv") if not r["person"]},"Ertelemeler")
    p2,p3="POSS_2_SING","POSS_3_SING"
    rows=read_tsv("kisiler.tsv")
    by={r["address"]:r for r in rows}
    require(len(by)==len(rows) and not by.keys() & goal["samples"].keys(),"Dışlanan adres veya tekrar")
    second=[r for r in rows if r["reference"]==p2]
    risks=[r for r in second if r["person"]==p3]
    new=[r for r in rows if r["source"]=="ek bağlam"]
    main=[r for r in rows if r["support"]=="eş çift"]
    clean=[r for r in main if not r["drop"]]
    protected=[r for r in main if r["selector"]=="match"]
    require(second==read_tsv("ikinci_tekil.tsv") and risks==read_tsv("ikinci_ucuncu.tsv")
            and new==read_tsv("ek_ipuclari.tsv") and len(second)==sum(coverage["reference"][p2].values())
            and len(risks)==totals["second_to_third"]+totals["risk_outside"]
            and len(main)==totals["main"]==totals["second"]+totals["third"]
            and len(clean)==totals["clean"] and len(protected)==totals["protected_pairs"],"Tablo ayrımı")
    require(len([r for r in rows if r["source"]])==totals["traced"]==info["traced"]
            and totals["paired"]==totals["comparable"]-coverage["no_pair"],"Çift sayıları")
    traced=set()
    with gzip.open(out/"izler.jsonl.gz","rb") as fp:
        for entry in map(json.loads,fp):
            a=entry["address"]
            r=by[a]
            require(a not in traced and not {"gold","choice","reference","selector","status"} & entry.keys()
                    and all(entry[k]==r[k] for k in ("previous","signal","person","source","proximity"))
                    and json.loads(r["pairs"])==info["pairs"][entry["raw"]],a+" iz")
            traced.add(a)
    require(traced=={r["address"] for r in rows if r["source"]},"İz adresleri")
    for r in main:
        a=r["address"]
        j=0 if r["reference"]==p2 else 1
        options=json.loads(r["pairs"])
        require(a in traced and r["reference"] in (p2,p3) and r["status"]=="multiple"
                and any(p[j]==r["gold"] for p in options)
                and (not r["previous"] or r["previous"]==r["person"]),a+" özgün yol")
        for pair in options:
            x,y=map(json.loads,pair)
            require(x[:2]==y[:2] and x[3]==y[3]=="NOUN" and len(x[2])==len(y[2])
                    and x[2][:-2]==y[2][:-2] and x[2][-1]==y[2][-1]
                    and x[2][-2][0]==p2 and y[2][-2][0]==p3 and x[2][-2][1]==y[2][-2][1],a+" eşleme")
    require(all(not r["previous"] and r["signal"]==r["person"]==p3 for r in new),"Ek yön")
    for name,items in (("all",main),("clean",clean),("protected",protected)):
        for metric in ("proximity","previous","signal","person"):
            for who,opposite in ((p2,p3),(p3,p2)):
                m=result["groups"][name][metric][who]
                counts=Counter(r[metric] for r in items if r["reference"]==who)
                require(m["n"]==sum(counts.values())==m["decided"]+m["abstain"]
                        and m["second"]==counts[p2] and m["third"]==counts[p3]
                        and m["abstain"]==counts[""] and m["wrong"]==counts[opposite]
                        and m["correct"]==counts[who],(name,metric,who))
    main_risks=[r for r in risks if r["support"]=="eş çift"]
    losses=[r["address"] for r in protected if r["person"] and r["person"]!=r["reference"]]
    require(ctrl["second_to_third"]==[r["address"] for r in main_risks]
            and ctrl["added_risks"]==[r["address"] for r in main_risks if r["source"]=="ek bağlam"]
            and ctrl["protected_conflicts"]==losses and totals["protected_conflicts"]==len(losses)
            and totals["extra_wrong"]==len(ctrl["added_risks"]) and totals["second_to_third"]==len(main_risks)
            and totals["third_to_second"]==sum(r["person"]==p2 and r["reference"]==p3 for r in main)
            and totals["extra"]==sum(r["support"]=="eş çift" for r in new)
            and len(main_risks)==result["groups"]["all"]["previous"][p2]["wrong"]+totals["extra_wrong"],
            "Yanlış yön ve koruma")
    print("P514 · Kayıtlar doğrulandı",flush=True)


if __name__=="__main__":
    out=(HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    audit(out)
