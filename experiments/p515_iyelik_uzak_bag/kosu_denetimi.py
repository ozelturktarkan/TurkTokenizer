"""Tamamlanan P515 kayıtlarını kuralları tekrar çalıştırmadan doğrula."""
from pathlib import Path
import csv
import gzip
import json
from collections import Counter
import sys
if not __package__:
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.p515_iyelik_uzak_bag.hazirla import (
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
    require(rc["phase"]==prep["phase"]==result["phase"]=="P515" and rc["split"]==prep["split"]==SPLIT
            and prep["a1_contract_id"]==rc["a1_contract_id"]==A1
            and rc["source_run"]==prep["source_run"]==result["source_run"]==RUN.name
            and rc["preparation"]==mark["preparation"]==read(out/"run.json")["preparation"]==digest(HERE/"preparation.json")
            and rc["checkpoint"]==digest(out/"tarama.json") and mark["trace_sha256"]==digest(out/"izler.jsonl.gz")
            and mark["control_sha256"]==digest(out/"girdiler.json"), "Koşu kimliği")
    for group in ("sources","package"):
        for key,h in prep[group].items():
            f = (ROOT/key).resolve()
            require(f.is_relative_to(ROOT) and digest(f)==h,key)
    expected = {'yeni_oneriler.tsv', 'result.json', 'izler.jsonl.gz', 'uyusmazlik_8.tsv', 'girdiler.json', 'ana_disi_140.tsv', 'koruma_9.tsv', 'kontroller.json', 'erteleme_126.tsv', 'SONUC.md', 'ana_143.tsv', 'ucuncu_16726.tsv'}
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
    previous_inputs=read(RUN/"girdiler.json")
    inv=goal["expected"]
    require(inputs["source_run"]==RUN.name and inputs["traced"]==inv["traced"]==totals["traced"]
            and inputs["excluded"]==inv["excluded"] and inputs["order"]==previous_inputs["order"]
            and inputs["sentences"]==previous_inputs["sentences"] and inputs["tokens"]==previous_inputs["tokens"]
            and not result["labels_changed"] and not result["model_scored"] and not ctrl["applied"],"Kaynak izleri")
    prev={r["address"]:r for r in table(RUN/"kisiler.tsv") if r["source"]}
    with gzip.open(out/"izler.jsonl.gz","rb") as fp:
        traces={r["address"]:r for r in map(json.loads,fp)}
    p2,p3="POSS_2_SING","POSS_3_SING"
    require(prev.keys()==traces.keys() and len(prev)==inv["traced"] and
            not prev.keys() & read(PREV/"hedefler.json")["samples"].keys(),"İz kapsamı")
    main={a for a,r in prev.items() if r["support"]=="eş çift" and r["reference"]==p2}
    third={a for a,r in prev.items() if r["support"]=="eş çift" and r["reference"]==p3}
    held={a for a in main if prev[a]["person"]==p2}
    risks={a for a in main if prev[a]["person"]==p3}
    deferred=main-held-risks
    outside={a for a,r in prev.items() if r["support"]!="eş çift" and r["person"]}
    matched={a for a,r in prev.items() if r["selector"]=="match"}
    paired=matched & (main|third)
    added=set()
    clashes=set()
    for a,r in prev.items():
        e=traces[a]
        before=r["person"]
        require(not {"selector","reference","gold","group","choice","support","label_history","context"} & e.keys()
                and e["previous"]==before and e["raw"]==r["raw"] and e["signal"] in ("",p2)
                and e["person"]==(before or e["signal"]) and e["gap"] in range(-1,5)
                and e["loose"]==(p2 if e["gap"]>0 else ""),a+" iz")
        if e["signal"]:
            require(1<=e["gap"]<=4 and e["head"] in ("fiilimsi","ad")
                    and e["reason"] in ("mastar ve fiilimsi","niteleyici ve ad","niteleyici ve fiilimsi"),a)
            if not before:
                added.add(a)
            elif before==p3:
                clashes.add(a)
        require(e["conflict"]==(a in clashes) and e["source"]==
                ("P514" if before else "uzak bağ" if a in added else "çekimser"),a+" birleştirme")
        if a in matched:
            require(r["gold"]==r["choice"] and bool(r["choice"]),a+" eski seçim")
    require(len(main)==143 and len(third)==16726 and len(outside)==140 and len(held)==9 and
            len(deferred)==126 and len(risks)==8 and len(matched)==1805 and len(paired)==1627 and
            len(outside & matched)==9 and len([a for a in third if prev[a]["person"]==p3])==1775,"P514 grupları")
    byfile={}
    for file,addresses in (("ana_143",main),("uyusmazlik_8",risks),("erteleme_126",deferred),
                           ("koruma_9",held),("ucuncu_16726",third),("ana_disi_140",outside),("yeni_oneriler",added)):
        items=read_tsv(file+".tsv")
        byfile[file]={r["address"]:r for r in items}
        require(len(items)==len(addresses) and byfile[file].keys()==addresses,file)
        for a,r in byfile[file].items():
            x,y=prev[a],traces[a]
            require(all(x[k]==r[k] for k in ("address","raw","reference","support","gold","choice",
                     "pairs","selector","context","drop","document","case","scope","old_reason","old_proof"))
                    and r["gap"]==("" if y["gap"]<0 else str(y["gap"]))
                    and all(str(y[k])==r[k] for k in ("person","signal","source","previous","conflict",
                        "predicate","head","local","reason","owner"))
                    and r["loose"]==(x["person"] or y["loose"]) and r["retained_choice"]==x["choice"],a+" tablo")
    for f in ("uyusmazlik_8","erteleme_126","koruma_9"):
        require(all(r==byfile["ana_143"][a] for a,r in byfile[f].items()),f)
    for r in table(PREV/"ikinci_tekil_143.tsv"):
        row=byfile["ana_143"][r["adres"]]
        require((r["özgün"],r["kayıtlı"],r["etiket_geçmişi"],r["sol_çözüm"],r["P513"])==
                tuple(row[k] for k in ("original_label","stored_label","label_history","left_source","previous")),
                r["adres"]+" geçmiş")
    new_other=added-main-third
    for name,addresses in (("protected",held),("risks",risks),("new",added),("new_outside",new_other),
                           ("conflicts",clashes),("new_on_matched",added & matched),("outside_protected",outside & matched)):
        require(set(ctrl[name])==addresses and len(ctrl[name])==len(addresses),name)
    expected_counts=dict(traced=len(prev),main=len(main),risks=len(risks),deferred=len(deferred),protected=len(held),
                         kept=sum(traces[a]["person"]==p2 for a in held),comparison=len(third),outside=len(outside),
                         outside_protected=len(outside & matched),original_matches=len(matched),paired_matches=len(paired),
                         recovered=len(deferred & added),reverse=len(third & added),new_outside=len(new_other),
                         new=len(added),new_on_matched=len(added & matched),conflicts=len(clashes),changed_choices=0)
    require(totals==expected_counts and totals["kept"]==9,"Sonuç sayaçları")
    for name,addresses in (("second",main),("third",third),("deferred",deferred),("paired_matches",paired),
                           ("clean_second",{a for a in main if not prev[a]["drop"]}),
                           ("clean_third",{a for a in third if not prev[a]["drop"]})):
        g=result["groups"][name]
        require(g["n"]==len(addresses) and g["new"]==len(added & addresses) and
                g["conflicts"]==len(clashes & addresses) and
                g["raw_signals"]==sum(bool(traces[a]["signal"]) for a in addresses),name)
        for field,col in (("previous","previous"),("loose","loose"),("combined","person")):
            choices={a:prev[a]["person"] or traces[a][col] for a in addresses}
            c=Counter(choices.values())
            good=sum(v==prev[a]["reference"] for a,v in choices.items())
            require(g[field]==dict(second=c[p2],third=c[p3],deferred=c[""],agreement=good,
                                    mismatch=len(addresses)-c[""]-good),(name,field))
    for name,file,col in (("risk","uyusmazlik_8","diagnosis"),("deferred","erteleme_126","diagnosis"),
                          ("deferred_head","erteleme_126","head"),("deferred_right","erteleme_126","predicate")):
        require(result["diagnostics"][name]==Counter(r[col] or "belirsiz" for r in byfile[file].values()),name)
    require(result["diagnostics"]["outside"]==Counter(prev[a]["support"] for a in new_other),"Dış kayıtlar")
    print("P515 · Kayıtlar doğrulandı",flush=True)


if __name__=="__main__":
    out=(HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    audit(out)
