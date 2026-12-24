"""Tamamlanan P519 kayıtlarını kuralları tekrar çalıştırmadan doğrula."""
from pathlib import Path
import csv
import gzip
import json
from collections import Counter
import sys
if not __package__:
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.p519_obek_yuklem_bagi.hazirla import (
    A1, HERE, ROOT, RUN, PREV, BASE, table, SPLIT, digest, read, require,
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
    require(rc["phase"]==prep["phase"]==result["phase"]=="P519" and rc["split"]==prep["split"]==SPLIT
            and prep["a1_contract_id"]==rc["a1_contract_id"]==A1
            and rc["source_run"]==prep["source_run"]==result["source_run"]==RUN.name
            and rc["preparation"]==mark["preparation"]==read(out/"run.json")["preparation"]==digest(HERE/"preparation.json")
            and rc["checkpoint"]==digest(out/"tarama.json") and mark["trace_sha256"]==digest(out/"izler.jsonl.gz")
            and mark["control_sha256"]==digest(out/"girdiler.json"), "Koşu kimliği")
    for group in ("sources","package"):
        for key,h in prep[group].items():
            f = (ROOT/key).resolve()
            require(f.is_relative_to(ROOT) and digest(f)==h,key)
    expected = {'result.json', 'odak_13.tsv', 'girdiler.json', 'degisimler.tsv', 'uyum_112.tsv', 'koruma_1834.tsv', 'izler.jsonl.gz', 'zarf_41.tsv', 'kontroller.json', 'kalan_2173.tsv', 'SONUC.md', 'ana_2339.tsv'}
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
    require(inputs["source_run"]==RUN.name and not result["model_scored"] and not result["labels_changed"]
            and not ctrl["applied"] and not ctrl["labels_changed"] and
            all(inputs[k]==before[k] for k in ("order","sentences","tokens","traced","excluded","main")),
            "İz kapsamı")
    def traces(folder):
        with gzip.open(folder/"izler.jsonl.gz","rb") as fp:
            rows=list(map(json.loads,fp))
        require(len(rows)==19252,"İz sayısı")
        return {r["address"]:r for r in rows}
    old,now=traces(RUN),traces(out)
    src={r["address"]:r for r in table(BASE/"kisiler.tsv") if r["source"]}
    prev={r["address"]:r for r in table(RUN/"ana_2339.tsv")}
    ban=read(BASE.parents[1]/"hedefler.json")["samples"]
    require(len(src)==19252 and src.keys()==now.keys()==old.keys() and not src.keys()&ban.keys(),"Adres")
    main=set(prev)
    paired={a for a,b in src.items() if b["support"]=="eş çift"}
    matched={a for a,b in src.items() if b["selector"]=="match"}
    protected={a for a in paired if old[a]["previous"]==src[a]["reference"]}
    wins=protected&main
    old_adv={a for a in main if old[a]["local"]}
    adverbs={a for a in old_adv if old[a]["adv"]==src[a]["gold"]}
    exception=old_adv-adverbs
    conflicts={a for a in main if prev[a]["group"]=="çelişki" and a not in old_adv}
    focus=conflicts|exception
    remainder=main-focus-wins-adverbs
    clean={a for a in main if not src[a]["drop"]}
    require(main=={a for a,r in now.items() if r["panel"]} and
            focus=={r["adres"] for r in table(PREV/"acik_13.tsv")} and
            adverbs==set(read(PREV/"kosu_incelemesi.json")["local_agreements"]) and
            protected=={r["address"] for r in table(RUN/"koruma_1834.tsv")} and
            all(not old[a]["previous"] for a in remainder),"Bölümler")
    require([len(xs) for xs in (main,clean,focus,conflicts,exception,adverbs,wins,remainder,protected,
            matched,main&matched,paired)]==[2339,2216,13,12,1,41,112,2173,1834,1805,257,16869],"Paydalar")
    changes=set()
    for a,r in now.items():
        p=old[a]["previous"]
        require(not {"reference","selector","gold","choice","kind","group","drop","support","owner_key"}&r.keys()
                and r["raw"]==old[a]["raw"]==src[a]["raw"] and p==r["previous"],a+" girdi")
        if a in matched:
            require(src[a]["choice"]==src[a]["gold"] and src[a]["gold"],a+" önceki anahtar")
        if a not in main:
            require(r["person"]==p and "joint" not in r,a+" dış karar")
            continue
        adv=old[a]["adv"]
        pairs=json.loads(src[a]["pairs"])
        direct=[]
        for _,k in pairs:
            root,start,events,end=json.loads(k)
            if start=="NOUN" and len(events)==2:
                direct.append(k)
        require(r["adv"]==adv and r["direct"]==sorted(direct) and
                r["local"]==(adv if old[a]["local"] else "") and r["edge"] in ("",adv) and
                r["joint"] in {"",adv,*direct} and r["cases"]==old[a]["cases"]
                and r["genitive"]==old[a]["genitive"] and r["rivals"]==old[a]["rivals"],a+" aday")
        require(bool(r["offset"])==bool(r["predicate_keys"])==bool(r["verb"]) and
                0<=r["offset"]<=24 and all(0<x[0]<=24 for x in r["skipped"]),a+" yüklem konumu")
        if r["link"]:
            require(r["offset"] and r["boundary"] and r["head"]!="açık",a+" bağ")
        if r["joint"]!=r["local"]:
            changes.add(a)
        if r["joint"]==adv:
            require(r["person"]=="" and (r["local"] or
                    (not r["guarded"] and r["edge"]==adv and r["link"])),a+" zarf")
        elif r["joint"]:
            require(not p and not r["guarded"] and r["subject"] and r["nominal"] and
                    r["cases"]==["CASE_EQU"] and len(direct)==len(pairs)==1 and
                    r["head"]=="çekim" and r["offset"]==1 and r["agreed"] and
                    all(json.loads(k)[2][-1][0]=="AGR_3_SING" for k in r["predicate_keys"]) and
                    r["person"]=="POSS_3_SING",a+" tam ad")
        else:
            require(r["person"]==p and (not r["local"] or (r["nominal"] and not p)),a+" erteleme")
    lost={a for a in protected if now[a]["person"]!=old[a]["previous"]}
    wrong={a for a in main if now[a]["joint"] and now[a]["joint"]!=src[a]["gold"]}
    adv_lost=adverbs&changes
    require(lost<=wins and not lost&adverbs,"Kayıplar")
    for k,ids in (("focus",focus),("adverbs",adverbs),("wins",wins),("protected",protected),("lost",lost),
                  ("changes",changes),("wrong",wrong),("adverb_losses",adv_lost)):
        require(len(ctrl[k])==len(ids) and set(ctrl[k])==ids,k)
    merged={}
    for f,ids in (("ana_2339",main),("odak_13",focus),("zarf_41",adverbs),("uyum_112",wins),
                  ("kalan_2173",remainder),("degisimler",changes),("koruma_1834",protected)):
        rows=read_tsv(f+".tsv")
        require(len(rows)==len(ids) and {r["address"] for r in rows}==ids,f+" adresler")
        for r in rows:
            a=r["address"]
            t=now[a]
            require(all(r[k]==src[a][k] for k in ("raw","reference","selector","document","drop","gold","choice","context"))
                    and r["retained_choice"]==r["choice"] and r["previous"]==t["previous"]
                    and r["person"]==t["person"] and r["joint"]==t.get("joint",""),a+" tablo")
            if f=="koruma_1834":
                require(r["panel"]==cell(t["panel"]) and (a not in main or r["effect"]==merged[a]["effect"]),a+" koruma")
                continue
            label=("çelişki" if a in conflicts else "eşitlik" if a in exception else "zarf" if a in adverbs
                   else "kişi" if a in wins else "kalan")
            require((a not in merged or r==merged[a]) and r["group"]==label and r["kind"]==prev[a]["kind"]
                    and r["old_verb"]==prev[a]["verb"] and r["old_offset"]==prev[a]["offset"] and
                    all(json.loads(r[k])==t[k] for k in ("cases","genitive","direct","rivals","predicate_keys","skipped"))
                    and all(r[k]==cell(t[k]) for k in ("local","edge","adv","reason","boundary","link","head","verb",
                      "offset","subject","agreed","nominal","lead","commas","stop","closed","inner","names","quantity",
                      "object_hint","dative","embedded","guarded","pronoun","event")),a+" kanıt tablosu")
            merged[a]=r
    seconds={a for a in main if src[a]["reference"]=="POSS_2_SING"}
    def metrics(xs,field):
        proposed={a for a in xs if now[a][field]}
        same={a for a in proposed if now[a][field]==src[a]["gold"]}
        bad=proposed-same
        return dict(n=len(xs),proposed=len(proposed),right=len(same),wrong=len(bad),silent=len(xs-proposed),
            fixed=len(same&conflicts),nominal_right=sum(now[a][field]!=now[a]["adv"] for a in same),
            exception_exact=len(same&exception),exception_held=len((xs&exception)-proposed),
            adverbs_kept=len(same&adverbs),adverbs_lost=len((xs&adverbs)-same),
            wins_kept=len((xs&wins)-proposed),wins_lost=len(proposed&wins),
            new_right=len(same&remainder),new_wrong=len(bad&remainder),
            prior_risk=len(bad&matched),second_risk=len(bad&seconds))
    for name,xs in (("main",main),("clean",clean),("focus",focus),("adverbs",adverbs),("wins",wins),
                    ("remainder",remainder)):
        require(result["groups"][name]=={m:metrics(xs,m) for m in ("local","edge","joint")},name)
    require(result["reasons"]==Counter(now[a]["reason"] for a in main) and
            result["heads"]==Counter(now[a]["head"] for a in main),"Gerekçeler")
    expected_counts=dict(goal["expected"])
    new={a for a in remainder if now[a]["joint"]}
    expected_counts.update(fixed=len(conflicts&changes),exception_exact=sum(
        now[a]["joint"]==src[a]["gold"] for a in exception),exception_held=sum(not now[a]["joint"] for a in exception),
        protected_kept=len(protected-lost),protected_lost=len(lost),adverbs_kept=len(adverbs-adv_lost),
        changes=len(changes),new_right=len(new-wrong),new_wrong=len(new&wrong),
        match_risk=len(wrong&matched),changed_choices=0)
    require(totals==expected_counts,"Özet")
    print("P519 · Kayıtlar doğrulandı",flush=True)
