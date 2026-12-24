"""Tamamlanan P517 kayıtlarını kuralları tekrar çalıştırmadan doğrula."""
from pathlib import Path
import csv
import gzip
import json
from collections import Counter
import sys
if not __package__:
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.p517_tamlayan_tek_yol.hazirla import (
    A1, HERE, ROOT, RUN, PREV, BASE, LEDGER, table, SPLIT, digest, read, require,
)


from experiments.p511_bulunma_iyelik.olcum import cell


def audit(out):
    receipt=out/"receipt.json"
    prep = read(HERE/"preparation.json")
    rc, mark = read(receipt), read(out/"tarama.json")
    result = read(out/"result.json")
    goal = read(HERE/"hedefler.json")
    ctrl = read(out/"kontroller.json")
    totals = result["totals"]
    require(rc["phase"]==prep["phase"]==result["phase"]=="P517" and rc["split"]==prep["split"]==SPLIT
            and prep["a1_contract_id"]==rc["a1_contract_id"]==A1
            and rc["source_run"]==prep["source_run"]==result["source_run"]==RUN.name
            and rc["preparation"]==mark["preparation"]==read(out/"run.json")["preparation"]==digest(HERE/"preparation.json")
            and rc["checkpoint"]==digest(out/"tarama.json") and mark["trace_sha256"]==digest(out/"izler.jsonl.gz")
            and mark["control_sha256"]==digest(out/"girdiler.json"), "Koşu kimliği")
    for group in ("sources","package"):
        for key,h in prep[group].items():
            f = (ROOT/key).resolve()
            require(f.is_relative_to(ROOT) and digest(f)==h,key)
    expected = {'ana_1059.tsv', 'yeni_oneriler.tsv', 'girdiler.json', 'eski_ters_8.tsv', 'kontroller.json', 'SONUC.md', 'dis_169.tsv', 'result.json', 'izler.jsonl.gz', 'koruma_1786.tsv'}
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
    inv=goal["expected"]
    require(inputs["source_run"]==RUN.name and inputs["traced"]==inv["traced"]==19252
            and inputs["excluded"]==807 and all(inputs[k]==before[k] for k in ("order","sentences","tokens","traced"))
            and not result["model_scored"] and not result["labels_changed"] and not ctrl["applied"],"İz kapsamı")
    def traces(folder):
        with gzip.open(folder/"izler.jsonl.gz","rb") as fp:
            rows=list(map(json.loads,fp))
        require(len(rows)==19252,"İz sayısı")
        return {r["address"]:r for r in rows}
    old,now=traces(RUN),traces(out)
    src={r["address"]:r for r in table(BASE/"kisiler.tsv") if r["source"]}
    require(len(src)==19252 and src.keys()==now.keys()==old.keys()
            and not src.keys() & read(BASE.parents[1]/"hedefler.json")["samples"].keys(),"Adresler")
    p2,p3="POSS_2_SING","POSS_3_SING"
    paired={a for a,r in src.items() if r["support"]=="eş çift"}
    waiting={a for a,r in old.items() if not r["person"] and r["raw_hint"]}
    main=waiting&paired
    outside=waiting-paired
    clean={a for a in main if not src[a]["drop"]}
    protected={a for a in paired if old[a]["person"]==src[a]["reference"]}
    wrong={a for a in main if old[a]["raw_hint"]!=src[a]["reference"]}
    matched={a for a in src if src[a]["selector"]=="match"}
    require([len(z) for z in (paired,main,clean,outside,protected,wrong,matched,main&matched,outside&matched)]==
            [16869,1059,995,169,1786,8,1805,106,16],"Paydalar")
    require(waiting=={r["adres"] for r in table(PREV/"ertelenen_1228.tsv")} and
            len(protected)==sum(src[a]["reference"]==p2 for a in protected)+1776,"P516 grupları")
    wanted={r["owner_address"] for r in now.values() if r["owner_address"]}
    with gzip.open(LEDGER,"rb") as fp:
        owners={r["address"]:r for r in map(json.loads,fp) if r["address"] in wanted}
    require(owners.keys()==wanted,"Sol başvurular")
    strong=set()
    new=set()
    clashes=set()
    for a,t in now.items():
        prev=old[a]
        require(not {"reference","owner_key","gold","section","selector","choice","owner_status","support"} & t.keys()
                and prev["person"]==t["previous"] and t["raw"]==src[a]["raw"]==prev["raw"]
                and t["raw_hint"]==prev["raw_hint"],a+" girdi")
        sid,slot=a.rsplit("/",1)
        distance=prev["gap"]+1 if prev["raw_hint"]==p2 and prev["gap"]>0 else 1
        j=int(slot)-distance
        left=t["owner_address"]
        require(left==(f"{sid}/{j}" if j>=0 else "") and t["direct"]==(distance==1)
                and (not left or owners[left]["raw"]==t["owner"]),a+" tamlayan")
        paths=set(t["paths"])
        alternatives=set(t["rivals"])
        require(not paths & alternatives and (distance!=1 or paths|alternatives==set(prev["left_keys"])),a+" yollar")
        identities=set()
        for k in paths|alternatives:
            root,start,ev,end=json.loads(k)
            has=bool(root and start and end in ("NOUN","PROPN","PRON") and ev and ev[-1][0]=="CASE_GEN")
            require(has==(k in paths),a+" ilgi olayı")
            if has:
                identities.add((root,start,end))
        require(identities==set(map(tuple,t["identities"])),a+" tek anahtar")
        if t["signal"]:
            require(t["signal"]==t["raw_hint"]==p3 and paths and not alternatives and len(identities)==1
                    and next(iter(identities))[2]!="PRON" and t["decision"]=="yol desteği"
                    and t["reason"] in ("tek yol","yalnız iç iyelik kişisi farklı") and t["direct"]
                    and set(prev["target_keys"])=={v[1] for v in json.loads(src[a]["pairs"])},a+" destek")
            if not prev["person"]:
                new.add(a)
            elif prev["person"]!=t["signal"]:
                clashes.add(a)
        require(t["person"]==(prev["person"] or t["signal"]) and t["conflict"]==(a in clashes)
                and t["source"]==("P516" if prev["person"] else "P517" if a in new else "çekimser")
                and t["narrow"]==(t["signal"] if t["complete_target"] else ""),a+" öneri")
        if left and owners[left]["status"] in ("unique","multiple") and owners[left]["gold_key"] in paths:
            strong.add(a)
        if a in matched:
            require(src[a]["choice"]==src[a]["gold"] and src[a]["gold"],a+" eski seçim")
    require(new<=waiting and all(now[a]["person"]==src[a]["reference"] for a in protected),"Koruma")
    for key,addresses in (("protected",protected),("main",main),("outside",outside),("new",new),
                          ("old_reverse",wrong),("conflicts",clashes),
                          ("second_lost",{a for a in new&main if src[a]["reference"]==p2})):
        require(set(ctrl[key])==addresses and len(ctrl[key])==len(addresses),key)
    merged={}
    for f,addresses in (("ana_1059",main),("dis_169",outside),("koruma_1786",protected),
                        ("eski_ters_8",wrong),("yeni_oneriler",new)):
        rows=read_tsv(f+".tsv")
        require(len(rows)==len(addresses) and {r["address"] for r in rows}==addresses,f)
        for r in rows:
            a=r["address"]
            t=now[a]
            o=owners.get(t["owner_address"])
            require((a not in merged or merged[a]==r) and
                    all(r[k]==src[a][k] for k in ("raw","gold","choice","document","context","drop","reference","support","selector"))
                    and all(r[k]==cell(t[k]) for k in ("previous","person","raw_hint","signal","narrow","source","reason",
                           "decision","direct","owner","owner_address","left","other_identity","same_identity","complete_target"))
                    and all(json.loads(r[k])==t[k] for k in ("identities","paths","rivals"))
                    and r["retained_choice"]==r["choice"] and r["owner_key"]==((o["gold_key"] or "") if o else "")
                    and r["owner_status"]==(o["status"] if o else "") and
                    (r["owner_check"]=="tam ilgi yolu")==bool(a in strong),a+" tablo")
            merged[a]=r
    for name,addresses in (("main",main),("clean",clean),("reverse",wrong),("paired",paired)):
        fields=("previous","person") if name=="paired" else ("raw_hint","signal","narrow")
        for field in fields:
            chosen={a for a in addresses if now[a][field]}
            same={a for a in chosen if now[a][field]==src[a]["reference"]}
            second={a for a in addresses if src[a]["reference"]==p2}
            failures=chosen-same
            require(result["metrics"][name][field]==dict(n=len(addresses),decided=len(chosen),deferred=len(addresses-chosen),
                    agreement=len(same),reverse=len(failures),constant_third=len(chosen-second),second_total=len(second),
                    second_right=len(same&second),second_lost=len(second&failures),third_lost=len(failures-second),
                    owner_exact=len(strong&chosen),both=len(strong&same),matched_risk=len(failures&matched)),(name,field))
    for name,addresses in (("main",main),("outside",outside),("protected",protected),("matched",matched),("new",new),("reverse",wrong)):
        group=result["groups"][name]
        require(group["n"]==len(addresses) and group["added"]==len(addresses&new) and
                group["reasons"]==Counter(now[a]["reason"] for a in addresses) and
                group["decisions"]==Counter(now[a]["decision"] for a in addresses) and
                group["conflicts"]==len(addresses&clashes) and group["kept"]==sum(bool(old[a]["person"]) for a in addresses)
                and (name=="matched" or group["owner"]==Counter(merged[a]["owner_check"] for a in addresses)),name)
    expected_counts=dict(inv)
    expected_counts.update(kept=len(protected),new=len(new),new_main=len(new&main),
        new_agreement=sum(src[a]["reference"]==p3 for a in new&main),
        new_reverse=sum(src[a]["reference"]==p2 for a in new&main),
        new_outside=len(new&outside),new_on_matches=len(new&matched),changed_choices=0)
    require(expected_counts==totals,"Özet")
    print("P517 · Kayıtlar doğrulandı",flush=True)


if __name__=="__main__":
    out=(HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    audit(out)
