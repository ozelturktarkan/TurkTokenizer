"""Tamamlanan P513 kayıtlarını kuralları tekrar çalıştırmadan doğrula."""
from pathlib import Path
import csv
import gzip
import json
from collections import Counter
import sys
if not __package__:
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.p513_iyelik_bag_kaniti.hazirla import (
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
    require(rc["phase"]==prep["phase"]==result["phase"]=="P513" and rc["split"]==prep["split"]==SPLIT
            and prep["a1_contract_id"]==rc["a1_contract_id"]==A1
            and rc["source_run"]==prep["source_run"]==result["source_run"]==RUN.name
            and rc["preparation"]==mark["preparation"]==read(out/"run.json")["preparation"]==digest(HERE/"preparation.json")
            and rc["checkpoint"]==digest(out/"tarama.json") and mark["trace_sha256"]==digest(out/"izler.jsonl.gz")
            and mark["control_sha256"]==digest(out/"girdiler.json"), "Koşu kimliği")
    for group in ("sources","package"):
        for key,h in prep[group].items():
            f = (ROOT/key).resolve()
            require(f.is_relative_to(ROOT) and digest(f)==h,key)
    expected = {'izler.jsonl.gz','girdiler.json','kisi_231.tsv','ana_18.tsv','erteleme_12.tsv','bag_kontrol_4.tsv','turetme_2.tsv','karsilastirma_213.tsv','koruma_69.tsv','degisimler.tsv','kontroller.json','result.json','SONUC.md'}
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
    inv=prep["inventory"]
    require(not any(z["labels_changed"] for z in (ctrl,result)) and not result["model_scored"]
            and not ctrl["applied"] and not info["applied"] and info["source_run"]==RUN.name,
            "Değişiklik sınırı")
    def logs(file):
        with gzip.open(file,"rb") as f:
            records=[json.loads(line) for line in f]
        require(len(records)==807,"İz sayısı")
        return {r["address"]:r for r in records}
    traces=logs(out/"izler.jsonl.gz")
    before=logs(RUN/"izler.jsonl.gz")
    base={r["address"]:r for r in table(BASE/"konumlar_807.tsv")}
    previous={r["address"]:r for r in table(RUN/"kisi_231.tsv")}
    notes=read(HERE/"inceleme.json")["notes"]
    pending,controls,paths=cohorts()
    main=pending|controls|paths
    require(traces.keys()==before.keys()==base.keys() and
            {a:r["raw"] for a,r in traces.items()}==goal["samples"] and
            len(traces)==info["positions"]==inv["positions"]==807 and info["forms"]==538,"Adresler")
    for a,t in traces.items():
        b=base[a]
        prior=before[a]
        old=t["before"]
        require(t["raw"]==b["raw"]==prior["raw"] and old=={k:prior[k] for k in
            ("person","proximity","attachment","adverb","right","offset")} and
            (not old["person"] or old["person"]==t["person"]) and
            (not t["person"] or old["person"] or (t["signal"]==t["person"]==old["proximity"]
            and not old["adverb"] and old["attachment"]=="ertelendi" and not old["right"] and not old["offset"])) and
            (a in previous or not (t["person"] or t["signal"])) and
            b["choice"]==b["retained_choice"] and (not b["choice"] or b["choice"] in json.loads(b["original_keys"])),a)
    pairs=read_tsv("kisi_231.tsv")
    guards=read_tsv("koruma_69.tsv")
    delta=read_tsv("degisimler.tsv")
    require(len(pairs)==len(previous)==231 and {r["address"] for r in pairs}==previous.keys() and
            delta==[r for r in pairs if r["previous"]!=r["person"]] and
            {r["address"] for r in guards}==set(ctrl["protected"]) and set(notes)==main,"Kapsam")
    def clean(value):
        s=str(value).replace("\r"," ").replace("\n"," ").replace("\t"," ")
        return "'"+s if s.lstrip().startswith(("=","+","-","@")) else s
    for r in pairs+guards:
        a=r["address"]
        b=base[a]
        t=traces[a]
        group="ana" if a in main else "karşılaştırma" if a in previous else "dışarıda"
        sub="erteleme" if a in pending else "kontrol" if a in controls else "türetme" if a in paths else ""
        require(r["group"]==group and r["subgroup"]==sub and r["note"]==clean(notes.get(a,""))
                and all(r[k]==b[k] for k in ("raw","document","context","selector","choice","retained_choice",
                     "original_keys","views","anchor_views","anchor_tail","gold"))
                and all(r[k]==clean(t[k]) for k in ("reason","person","signal","proof","source","conflict"))
                and r["previous"]==before[a]["person"] and r["proximity"]==before[a]["proximity"]
                and r["old_head"]==clean(before[a]["head"]),a+" tablo")
        anchors=json.loads(r["anchor_views"])
        people=[m for m,_ in json.loads(anchors[0])[2] if m.startswith("POSS_")] if anchors else []
        for col,k in (("previous","old_status"),("proximity","near_status"),("signal","signal_status"),("person","status")):
            verdict=("öneri yok" if not r[col] else "dayanak yok" if not anchors
                     else "uyum" if people==[r[col]] else "incele")
            require(r[k]==verdict,a+" "+k)
    subsets={"pairs":pairs,"correct":guards}
    for k,file,addresses in (("main","ana_18.tsv",main),("comparison","karsilastirma_213.tsv",set(previous)-main),
                             ("pending","erteleme_12.tsv",pending),("controls","bag_kontrol_4.tsv",controls),
                             ("paths","turetme_2.tsv",paths)):
        subsets[k]=read_tsv(file)
        projected=[{field:r[field] for field in pairs[0]} for r in subsets[k]]
        require(projected==[r for r in pairs if r["address"] in addresses],file)
    for k,items in subsets.items():
        g=result["groups"][k]
        require(len(items)==inv[k]==g["n"] and g["protected"]==sum(r["selector"]=="match" for r in items)
                and all(Counter(r[col] for r in items)==g[field] for col,field in
                    (("old_status","previous"),("near_status","near"),("signal_status","signal"),
                     ("status","current"),("transition","changes"),("reason","reasons"))),k)
    forms=read(BASE/"girdiler.json")["forms"]
    for r in subsets["paths"]:
        f=forms[r["raw"]]
        root,_,seq,end=json.loads(r["gold"])
        matches=[]
        via=set()
        for k,v in f["edges"]:
            source,view=json.loads(k),json.loads(v)
            if len(view[2])==2 and view[2][0][0]==r["person"] and view[3]==end:
                via.add(source[0])
            if (len(view[2])==2 and view[2][0][0]==r["person"] and source[3]==view[3]==end and
                    source[2][-2:]==view[2]==seq[-2:]):
                matches.append([k,v])
        require(r["source_root"]==root and json.loads(r["source_tail"])==seq[-2:] and
                json.loads(r["via_roots"])==sorted(via) and
                r["source_present"]==str(r["gold"] in f["keys"]) and not json.loads(r["anchor_views"]) and
                r["status"]=="dayanak yok" and r["direct_path"]=="False" and
                not any(r["gold"] in edge for edge in f["edges"]) and
                json.loads(r["matching_edges"])==matches and r["same_suffix"]==str(bool(matches)),"Türetme")
    require({a:r["choice"] for a,r in base.items() if r["choice"]}==ctrl["original_choice"]
            and {r["address"]:r["retained_choice"] for r in guards}==ctrl["protected"]
            and all(r["retained_choice"]==r["gold"] for r in guards)
            and Counter(r["group"] for r in guards)==totals["overlap"]=={"ana":4,"karşılaştırma":21,"dışarıda":44}
            and totals["correct"]==totals["correct_kept"]==69 and totals["retained"]==len(ctrl["original_choice"])==89
            and totals["guard_conflicts"]==sum(r["status"]=="incele" for r in guards)
            and totals["guard_unlinked"]==sum(r["status"]=="dayanak yok" for r in guards)
            and totals["previous"]==sum(bool(r["previous"]) for r in pairs)==63
            and totals["changed"]==len(delta) and totals["current"]==sum(bool(r["person"]) for r in pairs)
            and totals["recovered"]==sum(r["status"]=="uyum" for r in subsets["pending"])
            and totals["control_hints"]==sum(bool(r["person"]) for r in subsets["controls"])
            and totals["same_suffix"]==sum(r["same_suffix"]=="True" for r in subsets["paths"])
            and totals["lost_agreement"]==sum(r["old_status"]=="uyum" and r["status"]!="uyum" for r in pairs),
            "Öneriler ve koruma")
    print("P513 · Makbuz, 807 adres, 12 + 4 + 2 ana konum, 213 karşılaştırma ve 69 seçim doğrulandı.")


if __name__=="__main__":
    out=(HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    audit(out)
