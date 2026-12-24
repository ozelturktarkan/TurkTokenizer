"""Tamamlanan P511 kayıtlarını kuralları tekrar çalıştırmadan doğrula."""
from pathlib import Path
import csv
import gzip
import json
from collections import Counter
import sys
if not __package__:
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.p511_bulunma_iyelik.hazirla import (
    A1, HERE, ROOT, RUN, PREV, table, SPLIT, digest, read, require,
)


def audit(out):
    receipt=out/"receipt.json"
    prep = read(HERE/"preparation.json")
    rc, mark = read(receipt), read(out/"tarama.json")
    result = read(out/"result.json")
    goal = read(HERE/"hedefler.json")
    ctrl = read(out/"kontroller.json")
    totals = result["totals"]
    require(rc["phase"]==prep["phase"]==result["phase"]=="P511" and rc["split"]==prep["split"]==SPLIT
            and prep["a1_contract_id"]==rc["a1_contract_id"]==A1
            and rc["source_run"]==prep["source_run"]==result["source_run"]==RUN.name
            and rc["preparation"]==mark["preparation"]==read(out/"run.json")["preparation"]==digest(HERE/"preparation.json")
            and rc["checkpoint"]==digest(out/"tarama.json") and mark["trace_sha256"]==digest(out/"izler.jsonl.gz")
            and mark["control_sha256"]==digest(out/"girdiler.json"), "Koşu kimliği")
    for group in ("sources","package"):
        for key,h in prep[group].items():
            f = (ROOT/key).resolve()
            require(f.is_relative_to(ROOT) and digest(f)==h,key)
    expected = {"izler.jsonl.gz","girdiler.json","kisi_231.tsv","bulunma_19.tsv","karsilastirma_212.tsv","koruma_69.tsv","degisimler.tsv","kontroller.json","result.json","SONUC.md"}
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
    with gzip.open(out/"izler.jsonl.gz","rb") as f:
        frozen=[json.loads(line) for line in f]
    traces={r["address"]:r for r in frozen}
    base={r["address"]:r for r in table(RUN/"konumlar_807.tsv")}
    old_forms=read(RUN/"girdiler.json")["forms"]
    require(len(traces)==len(frozen)==len(base)==inv["positions"]==data["positions"]==807 and
            {a:r["raw"] for a,r in traces.items()}==goal["samples"] and traces.keys()==base.keys() and
            len(data["pairs"])==data["forms"]==inv["forms"] and data["pairs"].keys()==old_forms.keys(),"Adresler")
    for raw,paths in data["pairs"].items():
        for second,third in paths:
            s,t=json.loads(second),json.loads(third)
            require(second in old_forms[raw]["views"] and third in old_forms[raw]["views"] and
                    s[:2]==t[:2] and s[3]==t[3] and len(s[2])==len(t[2]) and
                    [(x[0],y[0],x[1]==y[1]) for x,y in zip(s[2],t[2]) if x!=y]==
                    [("POSS_2_SING","POSS_3_SING",True)],"Kişi zinciri "+raw)
    pair_ids={r["adres"] for r in table(PREV/"kisi_ciftleri_231.tsv")}
    loc_ids={r["adres"] for r in table(PREV/"bulunma_19.tsv")}
    guards={r["address"]:r["choice"] for r in table(RUN/"koruma_69.tsv")}
    notes=read(HERE/"inceleme.json")["notes"]
    pairs=read_tsv("kisi_231.tsv")
    loc=read_tsv("bulunma_19.tsv")
    comp=read_tsv("karsilastirma_212.tsv")
    kept=read_tsv("koruma_69.tsv")
    changed=read_tsv("degisimler.tsv")
    require(len(pairs)==len(pair_ids)==231 and {r["address"] for r in pairs}==pair_ids and
            len(loc)==19 and loc==[r for r in pairs if r["address"] in loc_ids] and
            len(comp)==212 and comp==[r for r in pairs if r["address"] not in loc_ids] and
            changed==[r for r in pairs if r["changed"]=="True"],"Kişi grupları")
    require(len(kept)==69 and {r["address"]:r["retained_choice"] for r in kept}==guards==ctrl["protected"]
            and Counter(r["group"] for r in kept)==totals["overlap"]==
            {"bulunma":2,"karşılaştırma":23,"dışarıda":44},"Koruma")
    def cell(text):
        v=text.replace("\n"," ").replace("\r"," ").replace("\t"," ")
        return "'"+v if v.lstrip().startswith(("=","+","-","@")) else v
    for a,c in traces.items():
        r=base[a]
        group="bulunma" if a in loc_ids else "karşılaştırma" if a in pair_ids else "dışarıda"
        require(c["group"]==group and c["raw"]==r["raw"] and
                bool(data["pairs"][r["raw"]])==(a in pair_ids) and
                (a in pair_ids or not c["person"]) and
                all(cell(c["before"][key])==r[key] for key in ("cue","suggest","evidence")) and
                r["choice"]==r["retained_choice"] and
                (not r["choice"] or r["choice"] in json.loads(r["original_keys"])),a)
    for r in pairs+kept:
        a=r["address"]
        c=traces[a]
        require(all(r[k]==base[a][k] for k in ("raw","word","document","choice","gold","selector",
                "retained_choice","original_keys","views","anchor_views","selected_view","cue","suggest","cue_status","context"))
                and all(r[k]==cell(c[k]) for k in ("group","rule","proof","person","strength"))
                and r["note"]==cell(notes.get(a,"")),a+" tablo")
        anchors=json.loads(r["anchor_views"])
        people=[m for m,_ in json.loads(anchors[0])[2] if m.startswith("POSS_")] if anchors else []
        expected_status=("öneri yok" if not r["person"] else "dayanak yok" if not anchors
                         else "uyum" if people==[r["person"]] else "incele")
        require(r["status"]==expected_status,a+" kaynak")
    for k,items in (("locative",loc),("comparison",comp),("pairs",pairs),("correct",kept),
                    ("previous",[r for r in pairs if r["suggest"]])):
        g=result["groups"][k]
        require(g["n"]==len(items)==inv[k] and g["before"]==Counter(r["cue_status"] for r in items)
                and g["after"]==Counter(r["status"] for r in items)
                and g["changes"]==Counter(r["transition"] for r in items) and
                g["current"]==sum(bool(r["person"]) for r in items) and
                g["previous"]==sum(bool(r["suggest"]) for r in items),k)
    require({a:r["choice"] for a,r in base.items() if r["choice"]}==ctrl["original_choice"] and
            totals["retained"]==len(ctrl["original_choice"])==89 and
            totals["correct"]==totals["correct_kept"]==69 and totals["changed"]==len(changed) and
            totals["guard_conflicts"]==sum(r["status"]=="incele" for r in kept) and
            totals["guard_unlinked"]==sum(r["status"]=="dayanak yok" for r in kept) and
            all(r["gold"]==r["retained_choice"] for r in kept),"Koruma ve çelişki")
    print("P511 · Makbuz, 807 adres, 19 + 212 kişi karşılaştırması, 89 seçim ve 69 koruma doğrulandı.")


if __name__=="__main__":
    out=(HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    audit(out)
