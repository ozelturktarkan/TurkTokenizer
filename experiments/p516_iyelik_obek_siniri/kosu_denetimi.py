"""Tamamlanan P516 kayıtlarını kuralları tekrar çalıştırmadan doğrula."""
from pathlib import Path
import csv
import gzip
import json
from collections import Counter
import sys
if not __package__:
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.p516_iyelik_obek_siniri.hazirla import (
    A1, HERE, ROOT, RUN, PREV, BASE, table, SPLIT, digest, read, require,
)


def audit(out):
    receipt=out/"receipt.json"
    prep = read(HERE/"preparation.json")
    rc, mark = read(receipt), read(out/"tarama.json")
    result = read(out/"result.json")
    goal = read(HERE/"hedefler.json")
    ctrl = read(out/"kontroller.json")
    totals = result["totals"]
    require(rc["phase"]==prep["phase"]==result["phase"]=="P516" and rc["split"]==prep["split"]==SPLIT
            and prep["a1_contract_id"]==rc["a1_contract_id"]==A1
            and rc["source_run"]==prep["source_run"]==result["source_run"]==RUN.name
            and rc["preparation"]==mark["preparation"]==read(out/"run.json")["preparation"]==digest(HERE/"preparation.json")
            and rc["checkpoint"]==digest(out/"tarama.json") and mark["trace_sha256"]==digest(out/"izler.jsonl.gz")
            and mark["control_sha256"]==digest(out/"girdiler.json"), "Koşu kimliği")
    for group in ("sources","package"):
        for key,h in prep[group].items():
            f = (ROOT/key).resolve()
            require(f.is_relative_to(ROOT) and digest(f)==h,key)
    expected = {'result.json', 'uzak_10.tsv', 'izler.jsonl.gz', 'girdiler.json', 'koruma_1785.tsv', 'degisimler.tsv', 'kontroller.json', 'ana_disi_140.tsv', 'ana_18.tsv', 'kalan_125.tsv', 'uyusmazlik_8.tsv', 'SONUC.md', 'dur_7.tsv'}
    require(set(rc["outputs"])==expected and all(digest(out/k)==v for k,v in rc["outputs"].items()),"Çıktılar")
    require(not any(z[f] for z in (prep,rc,result) for f in ("applied","production_changed","sealed_test_used",
            "training_applied","calibration_applied")) and not result["independent_evaluation"],"Kapsam")
    require(mark["checks"]==ctrl["checks"]==result["checks"] and
            len(set(mark["checks"]))==len(mark["checks"])==prep["inventory"]["checks"]==rc["checks"]
            and totals==rc["split_counts"],"Sayaçlar")
    def read_tsv(name):
        with (out/name).open(encoding="utf-8-sig",newline="") as fp:
            return list(csv.DictReader(fp,delimiter="\t"))

    inputs=read(out/"girdiler.json")
    before=read(RUN/"girdiler.json")
    require(inputs["source_run"]==RUN.name and inputs["traced"]==goal["expected"]["traced"]==19252
            and inputs["excluded"]==807 and all(inputs[k]==before[k] for k in ("order","sentences","tokens","traced"))
            and not result["model_scored"] and not result["labels_changed"] and not ctrl["applied"],"İz kapsamı")
    def traces(folder):
        with gzip.open(folder/"izler.jsonl.gz","rb") as fp:
            rows=list(map(json.loads,fp))
        require(len(rows)==19252,"İz uzunluğu")
        return {r["address"]:r for r in rows}
    prev,now=traces(RUN),traces(out)
    src={r["address"]:r for r in table(BASE/"kisiler.tsv") if r["source"]}
    require(len(src)==19252 and prev.keys()==now.keys()==src.keys() and
            not src.keys() & read(BASE.parents[1]/"hedefler.json")["samples"].keys(),"İz adresleri")
    p2,p3="POSS_2_SING","POSS_3_SING"
    paired={a for a,r in src.items() if r["support"]=="eş çift"}
    remote={a for a in paired if prev[a]["loose"] and not prev[a]["person"]}
    risks={a for a in paired if prev[a]["person"] and prev[a]["person"]!=src[a]["reference"]}
    second={a for a in paired if prev[a]["person"]==src[a]["reference"]==p2}
    third={a for a in paired if prev[a]["person"]==src[a]["reference"]==p3}
    protected=second|third
    remaining={a for a in paired if src[a]["reference"]==p2 and not prev[a]["person"]}
    outside={a for a in src.keys()-paired if prev[a]["person"]}
    dur=set(read(PREV/"kosu_incelemesi.json")["predicate"]["surname"])
    matched={a for a,r in src.items() if r["selector"]=="match"}
    require([len(x) for x in (paired,remote,risks,second,third,remaining,outside,dur,matched,paired&matched,outside&matched)]
            ==[16869,10,8,10,1775,125,140,7,1805,1627,9] and not protected & (remote|risks),"Ana kontroller")
    effects={}
    clashes=set()
    added=set()
    for a,r in src.items():
        t=now[a]
        old=prev[a]["person"]
        raw=t["raw_hint"]
        require(t["raw"]==r["raw"]==prev[a]["raw"] and t["previous"]==old and
                not {"reference","support","selector","choice","gold","section","prior_note","left_source"} & t.keys()
                and raw in ("",p2,p3) and t["signal"] in ("",raw) and t["person"]==(old or t["signal"]),a+" kişi")
        if old and raw and raw!=old:
            clashes.add(a)
        if not old and t["signal"]:
            added.add(a)
        require(t["conflict"]==(a in clashes) and
                t["source"]==("P515" if old else "öbek" if a in added else "çekimser"),a+" birleştirme")
        if t["signal"]:
            require(t["closed"] and t["gap"]==1 and t["reason"] in
                    ("içte ikinci kişi, dışta ilgi","belirleyici ve çoğul ad","sıfat ve ad"),a+" ek karar")
        ps=json.loads(r["pairs"])
        links=set(t["target_keys"])
        require(bool(raw)==bool(links) and links<={pair[0 if raw==p2 else 1] for pair in ps},a+" hedef yolları")
        supported=[pair for pair in ps if links.intersection(pair)]
        effects[a]=("işaret yok" if not raw else "çift dışı" if a not in paired else "uyum" if r["gold"] in links else
                    "ters yön" if any(r["gold"] in pair for pair in supported) else "başka çift")
        if a in matched:
            require(r["choice"]==r["gold"] and bool(r["choice"]),a+" seçim")
    affected={a for a in matched if effects[a]=="ters yön"}
    for k,addresses in (("remote",remote),("risks",risks),("second",second),("third",third),("deferred",remaining),
                        ("surname",dur),("outside_protected",outside&matched),("new",added),("conflicts",clashes),
                        ("matched_raw_reverse",affected)):
        require(len(ctrl[k])==len(addresses) and set(ctrl[k])==addresses,k)
    for file,addresses in (("ana_18",remote|risks),("uzak_10",remote),("uyusmazlik_8",risks),
                           ("koruma_1785",protected),("kalan_125",remaining),("ana_disi_140",outside),
                           ("dur_7",dur),("degisimler",clashes|added)):
        rows=read_tsv(file+".tsv")
        require(len(rows)==len(addresses) and {r["address"] for r in rows}==addresses,file)
        for row in rows:
            a=row["address"]
            t,r=now[a],src[a]
            require(all(row[k]==r[k] for k in ("raw","support","reference","choice","gold","pairs","document",
                       "selector","drop","context")) and row["retained_choice"]==r["choice"] and
                    row["pair_status"]==effects[a] and row["prior_reason"]==prev[a]["reason"]
                    and all(row[k]==str(t[k]) for k in ("previous","signal","person","raw_hint","source","conflict",
                                                          "closed","reason","rival"))
                    and all(json.loads(row[k])==t[k] for k in ("target_keys","anchor_keys","left_keys")),a+" tablo")
    require(all(now[a]["person"]==src[a]["reference"] for a in protected),"Kayıp uyum")
    good={a for a in paired if now[a]["person"]==src[a]["reference"]}
    wrong={a for a in paired-good if now[a]["person"]}
    for name,addresses in (("main",remote|risks),("remote",remote),("risks",risks),("protected",protected),
                          ("second",second),("third",third),("deferred",remaining),("outside",outside),("surname",dur),
                          ("paired",paired),("added",added),("matches",matched),("clean",{a for a in paired if not src[a]["drop"]})):
        g=result["groups"][name]
        require(g["n"]==len(addresses) and g["raw"]==Counter(effects[a] for a in addresses)
                and g["reasons"]==Counter(now[a]["reason"] for a in addresses)
                and g["agreement"]==len(addresses&good) and g["disagreement"]==len(addresses&wrong)
                and g["added"]==len(added&addresses) and g["conflict"]==len(clashes&addresses)
                and g["unchanged"]==len(addresses-added)
                and g["abstain"]==sum(not now[a]["person"] for a in addresses)
                and g["raw_second"]==sum(now[a]["raw_hint"]==p2 for a in addresses)
                and g["raw_third"]==sum(now[a]["raw_hint"]==p3 for a in addresses)
                and g["eligible"]==sum(bool(now[a]["signal"]) for a in addresses),name)
    expected_counts=dict(goal["expected"])
    expected_counts.pop("excluded")
    expected_counts.update(kept=len(protected&good),protected_conflicts=len(protected&clashes),
                           matched_raw_reverse=len(affected),new=len(added),new_agreement=len(added&good),
                           new_reverse=len(added&wrong),new_outside=len(added-paired),
                           new_on_matches=len(added&matched),changed_choices=0)
    require(totals==expected_counts,"Toplamlar")
    print("P516 · Kayıtlar doğrulandı",flush=True)


if __name__=="__main__":
    out=(HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    audit(out)
