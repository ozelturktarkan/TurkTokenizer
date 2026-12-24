"""Tamamlanan P512 kayıtlarını kuralları tekrar çalıştırmadan doğrula."""
from pathlib import Path
import csv
import gzip
import json
from collections import Counter
import sys
if not __package__:
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.p512_tamlayan_zarf_bagi.hazirla import (
    A1, HERE, ROOT, RUN, BASE, cohorts, table, SPLIT, digest, read, require,
)


def audit(out):
    receipt=out/"receipt.json"
    prep = read(HERE/"preparation.json")
    rc, mark = read(receipt), read(out/"tarama.json")
    result = read(out/"result.json")
    goal = read(HERE/"hedefler.json")
    ctrl = read(out/"kontroller.json")
    totals = result["totals"]
    require(rc["phase"]==prep["phase"]==result["phase"]=="P512" and rc["split"]==prep["split"]==SPLIT
            and prep["a1_contract_id"]==rc["a1_contract_id"]==A1
            and rc["source_run"]==prep["source_run"]==result["source_run"]==RUN.name
            and rc["preparation"]==mark["preparation"]==read(out/"run.json")["preparation"]==digest(HERE/"preparation.json")
            and rc["checkpoint"]==digest(out/"tarama.json") and mark["trace_sha256"]==digest(out/"izler.jsonl.gz")
            and mark["control_sha256"]==digest(out/"girdiler.json"), "Koşu kimliği")
    for group in ("sources","package"):
        for key,h in prep[group].items():
            f = (ROOT/key).resolve()
            require(f.is_relative_to(ROOT) and digest(f)==h,key)
    expected = {"izler.jsonl.gz","girdiler.json","kisi_231.tsv","ana_46.tsv","tamlayan_37.tsv","zarf_10.tsv","karsilastirma_185.tsv","koruma_69.tsv","degisimler.tsv","kontroller.json","result.json","SONUC.md"}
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
            and not ctrl["applied"] and not data["applied"] and data["source_run"]==RUN.name,
            "Değişiklik sınırı")
    def logs(file):
        with gzip.open(file,"rb") as f:
            records=[json.loads(line) for line in f]
        require(len(records)==807,"İz sayısı")
        return {r["address"]:r for r in records}
    frozen=logs(out/"izler.jsonl.gz")
    before=logs(RUN/"izler.jsonl.gz")
    context=logs(BASE/"izler.jsonl.gz")
    base={r["address"]:r for r in table(BASE/"konumlar_807.tsv")}
    previous={r["address"]:r for r in table(RUN/"kisi_231.tsv")}
    notes=read(HERE/"inceleme.json")["notes"]
    rival,adv=cohorts()
    main=rival|adv
    require(frozen.keys()==before.keys()==context.keys()==base.keys() and
            {a:r["raw"] for a,r in frozen.items()}==goal["samples"] and
            len(frozen)==data["positions"]==inv["positions"]==807 and data["forms"]==538 and
            len(data["lex"])==data["cached"] and len(data["missing"])+data["cached"]==data["neighbors"],
            "Adresler")
    for a,t in frozen.items():
        b=base[a]
        win=t["window"]
        i=t["index"]
        offset=t["offset"]
        require(t["raw"]==b["raw"]==win[i] and data["lex"][t["raw"]]==json.loads(b["original_keys"])
                and " ".join(win[:i]+["["+win[i]+"]"]+win[i+1:]) in context[a]["context"] and
                t["before"]=={k:before[a][k] for k in ("rule","proof","person")} and
                offset in (0,1,2) and t["head"]==(win[i+offset] if offset else "") and
                (a in previous or (not t["person"] and t["attachment"]=="çift dışı")) and
                (b["choice"]==b["retained_choice"] and
                 (not b["choice"] or b["choice"] in json.loads(b["original_keys"]))),a)
    pairs=read_tsv("kisi_231.tsv")
    guards=read_tsv("koruma_69.tsv")
    delta=read_tsv("degisimler.tsv")
    require(len(pairs)==len(previous)==231 and {r["address"] for r in pairs}==previous.keys() and
            delta==[r for r in pairs if r["previous"]!=r["person"]] and
            {r["address"] for r in guards}==set(ctrl["protected"]) and set(notes)==main and
            ctrl["shared"]==sorted(rival&adv) and len(main)==46,"Kapsam")
    def clean(value):
        s=str(value).replace("\r"," ").replace("\n"," ").replace("\t"," ")
        return "'"+s if s.lstrip().startswith(("=","+","-","@")) else s
    for r in pairs+guards:
        a=r["address"]
        b=base[a]
        t=frozen[a]
        expected_group="ana" if a in main else "karşılaştırma" if a in previous else "dışarıda"
        require(r["group"]==expected_group and r["rival"]==str(a in rival)
                and r["adverb_group"]==str(a in adv) and r["note"]==clean(notes.get(a,""))
                and all(r[k]==b[k] for k in ("raw","document","context","selector","choice","retained_choice",
                     "original_keys","views","anchor_views","anchor_tail","gold"))
                and all(r[k]==clean(t[k]) for k in ("reason","person","proximity","attachment","proof",
                     "head","offset","right","adverb","case","owner"))
                and r["previous"]==before[a]["person"],a+" tablo")
        anchors=json.loads(r["anchor_views"])
        people=[m for m,_ in json.loads(anchors[0])[2] if m.startswith("POSS_")] if anchors else []
        for col,k in (("previous","old_status"),("proximity","near_status"),("person","status")):
            verdict=("öneri yok" if not r[col] else "dayanak yok" if not anchors
                     else "uyum" if people==[r[col]] else "incele")
            require(r[k]==verdict,a+" "+k)
    subsets={"pairs":pairs,"correct":guards}
    for k,file,addresses in (("main","ana_46.tsv",main),("comparison","karsilastirma_185.tsv",set(previous)-main),
                             ("rival","tamlayan_37.tsv",rival),("adverb","zarf_10.tsv",adv)):
        subsets[k]=read_tsv(file)
        require(subsets[k]==[r for r in pairs if r["address"] in addresses],file)
    for k,items in subsets.items():
        g=result["groups"][k]
        require(len(items)==inv[k]==g["n"] and g["protected"]==sum(r["selector"]=="match" for r in items)
                and all(Counter(r[col] for r in items)==g[field] for col,field in
                    (("old_status","previous"),("near_status","near"),("status","current"),
                     ("transition","changes"),("attachment","links"),("reason","reasons"))),k)
    require({a:r["choice"] for a,r in base.items() if r["choice"]}==ctrl["original_choice"]
            and {r["address"]:r["retained_choice"] for r in guards}==ctrl["protected"]
            and all(r["retained_choice"]==r["gold"] for r in guards)
            and Counter(r["group"] for r in guards)==totals["overlap"]=={"ana":6,"karşılaştırma":19,"dışarıda":44}
            and totals["correct"]==totals["correct_kept"]==69 and totals["retained"]==len(ctrl["original_choice"])==89
            and totals["guard_conflicts"]==sum(r["status"]=="incele" for r in guards)
            and totals["guard_unlinked"]==sum(r["status"]=="dayanak yok" for r in guards)
            and totals["previous"]==sum(bool(r["previous"]) for r in pairs)==21
            and totals["changed"]==len(delta) and totals["current"]==sum(bool(r["person"]) for r in pairs)
            and totals["lost_agreement"]==sum(r["old_status"]=="uyum" and r["status"]!="uyum" for r in pairs),
            "Öneriler ve koruma")
    print("P512 · Makbuz, 807 adres, 37 + 10 − 1 ana konum, 185 karşılaştırma ve 69 seçim doğrulandı.")


if __name__=="__main__":
    out=(HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    audit(out)
