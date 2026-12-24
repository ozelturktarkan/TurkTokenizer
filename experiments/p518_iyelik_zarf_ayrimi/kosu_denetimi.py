"""Tamamlanan P518 kayıtlarını kuralları tekrar çalıştırmadan doğrula."""
from pathlib import Path
import csv
import gzip
import json
from collections import Counter
import sys
if not __package__:
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.p518_iyelik_zarf_ayrimi.hazirla import (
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
    require(rc["phase"]==prep["phase"]==result["phase"]=="P518" and rc["split"]==prep["split"]==SPLIT
            and prep["a1_contract_id"]==rc["a1_contract_id"]==A1
            and rc["source_run"]==prep["source_run"]==result["source_run"]==RUN.name
            and rc["preparation"]==mark["preparation"]==read(out/"run.json")["preparation"]==digest(HERE/"preparation.json")
            and rc["checkpoint"]==digest(out/"tarama.json") and mark["trace_sha256"]==digest(out/"izler.jsonl.gz")
            and mark["control_sha256"]==digest(out/"girdiler.json"), "Koşu kimliği")
    for group in ("sources","package"):
        for key,h in prep[group].items():
            f = (ROOT/key).resolve()
            require(f.is_relative_to(ROOT) and digest(f)==h,key)
    expected = {'ertelemeler_2205.tsv', 'bicimler_39.tsv', 'celiski_22.tsv', 'result.json', 'koruma_1834.tsv', 'izler.jsonl.gz', 'cift_okuma_204.tsv', 'girdiler.json', 'kontroller.json', 'SONUC.md', 'degisimler.tsv', 'ana_2339.tsv', 'uyum_112.tsv'}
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
            and not ctrl["applied"] and not ctrl["labels_changed"]
            and all(inputs[k]==before[k] for k in ("order","sentences","tokens","traced","excluded"))
            and all(inputs[k]==goal["expected"][k] for k in ("main","forms","writings","traced","excluded")),
            "İz kapsamı")
    def traces(folder):
        with gzip.open(folder/"izler.jsonl.gz","rb") as fp:
            rows=list(map(json.loads,fp))
        require(len(rows)==19252,"İz sayısı")
        return {r["address"]:r for r in rows}
    old,now=traces(RUN),traces(out)
    src={r["address"]:r for r in table(BASE/"kisiler.tsv") if r["source"]}
    prev={r["adres"]:r for r in table(PREV/"zarf_adayi_2339.tsv")}
    ban=read(BASE.parents[1]/"hedefler.json")["samples"]
    blocked={a.rsplit("/",1)[0] for a in ban}
    require(len(src)==19252 and src.keys()==now.keys()==old.keys() and not src.keys() & ban.keys(),"Adres")
    main=set(prev)
    require(len(main)==2339 and main=={a for a,r in now.items() if r["panel"]},"Ana adresler")
    paired={a for a,x in src.items() if x["support"]=="eş çift"}
    protected={a for a in paired if old[a]["person"]==src[a]["reference"]}
    wins=main&protected
    risks={a for a in main if prev[a]["durum"]=="zarfla çatışma"}
    pending={a for a in main if not old[a]["person"]}
    clean={a for a in main if not src[a]["drop"]}
    matched={a for a in src if src[a]["selector"]=="match"}
    require(main==wins|risks|pending and not risks&wins and
            [len(z) for z in (paired,protected,wins,risks,pending,clean,matched,main&matched,risks&matched)]==
            [16869,1834,112,22,2205,2216,1805,257,5],"Paydalar")
    nominal=main&paired
    adv={a for a in main if src[a]["gold"]==prev[a]["zarf_adayı"]}
    other=main-nominal-adv
    require(not nominal&adv and risks<=adv and [len(nominal),len(adv),len(other)]==[1853,449,37],"Üç kaynak yolu")
    changed=set()
    modes=("local","joint","wide")
    for a,r in now.items():
        p=old[a]["person"]
        require(not {"reference","selector","gold","choice","kind","group","drop","support","owner_key"} & r.keys()
                and r["raw"]==old[a]["raw"]==src[a]["raw"] and p==r["previous"],a+" girdi")
        if a in matched:
            require(src[a]["choice"]==src[a]["gold"] and src[a]["gold"],a+" önceki anahtar")
        if a not in main:
            require(r["person"]==p and "proposal" not in r,a+" dış karar")
            continue
        require(r["document"]==src[a]["document"] and r["adv"]==prev[a]["zarf_adayı"]
                and json.loads(r["adv"])[1:]==["ADV",[],"ADV"] and r["form"]==prev[a]["küçük_harf"]
                and r["left"]==old[a]["left"] and cell(r["left"])==prev[a]["sol_komşu"]
                and r["initial"]==(a.rsplit("/",1)[1]=="0")
                and r["usable"]==(a.rsplit("/",1)[0] not in blocked),a+" bağlam")
        docs={r["document"]}
        sigs={r["signature"]}
        for field,cue in (("opening","initial"),("detached","comma")):
            if not r[field]:
                continue
            x=now[r[field]]
            require(x["panel"] and x["usable"] and x["form"]==r["form"] and x[cue] and x["offset"]
                    and x["document"] not in docs and x["signature"] not in sigs,a+" belge ayrımı")
            docs.add(x["document"])
            sigs.add(x["signature"])
        require((not r["detached"] or r["opening"]) and all(type(r[k]) is bool for k in modes)
                and r["local"]<=r["joint"]<=r["wide"]
                and r["person"]==("" if r["joint"] else p)
                and r["proposal"]==(r["adv"] if r["joint"] else ""),a+" karar")
        if r["wide"]:
            require(p!="POSS_2_SING" and not r["pronoun"] and not r["rivals"] and len(r["cases"])==1
                    and r["content"] and (r["local"] or (r["opening"] and (r["offset"] or r["comma"]))),a+" kanıt")
        if r["joint"]:
            require(r["local"] or (r["detached"] and r["opening"]),a+" birleşik")
            changed.add(a)
    lost=changed&wins
    require({a for a in paired if now[a]["person"]==src[a]["reference"]}==protected-lost and
            {a for a in paired if now[a]["person"] and now[a]["person"]!=src[a]["reference"]}==
            {a for a in paired if old[a]["person"] and old[a]["person"]!=src[a]["reference"]},"Kişi kapsamı")
    for k,ids in (("risks",risks),("wins",wins),("protected",protected),("lost",lost),("changed",changed),
                  ("new_wrong",(changed&pending)-adv),("prior_at_risk",(changed&matched)-adv)):
        require(len(ctrl[k])==len(ids) and set(ctrl[k])==ids,k)
    forms={x["küçük_harf"] for x in prev.values()}
    byform={w:{a for a in main if prev[a]["küçük_harf"]==w} for w in forms}
    mixed=set().union(*(xs for xs in byform.values() if xs&nominal and xs&adv))
    require(len(mixed)==204 and len(forms)==39,"İki okuma")
    merged={}
    for f,ids in (("ana_2339",main),("celiski_22",risks),("uyum_112",wins),("koruma_1834",protected),
                  ("ertelemeler_2205",pending),("degisimler",changed),("cift_okuma_204",mixed)):
        rows=read_tsv(f+".tsv")
        require(len(rows)==len(ids) and {r["address"] for r in rows}==ids,f+" adresler")
        for r in rows:
            a=r["address"]
            t=now[a]
            require(all(r[k]==src[a][k] for k in ("raw","reference","selector","document","drop","gold","choice","context"))
                    and r["retained_choice"]==r["choice"] and r["previous"]==t["previous"]
                    and r["person"]==t["person"] and r["proposal"]==t.get("proposal",""),a+" tablo")
            if f=="koruma_1834":
                require(r["panel"]==cell(t["panel"]) and (a not in main or r["effect"]==merged[a]["effect"]),a+" koruma")
                continue
            require((a not in merged or r==merged[a]) and
                    r["group"]==("uyum" if a in wins else "çelişki" if a in risks else "erteleme") and
                    r["kind"]==("iyelik" if a in nominal else "zarf" if a in adv else "diğer ad") and
                    all(json.loads(r[k])==t[k] for k in ("cases","genitive","rivals","verb_keys")) and
                    all(r[k]==cell(t[k]) for k in (*modes,"adv","form","left","event","pronoun","comma","initial",
                        "content","verb","offset","reason","opening","detached")),a+" kanıt tablosu")
            merged[a]=r
    seconds={a for a in nominal if src[a]["reference"]=="POSS_2_SING"}
    def metrics(xs,field):
        proposed={a for a in xs if now[a][field]}
        return dict(n=len(xs),proposed=len(proposed),corrected=len(proposed&risks),
            unresolved=len((xs&risks)-proposed),lost=len(proposed&wins),kept=len((xs&wins)-proposed),
            new_right=len(proposed&pending&adv),new_wrong=len((proposed&pending)-adv),
            still_pending=len((xs&pending)-proposed),adverb_right=len(proposed&adv),adverb_wrong=len(proposed-adv),
            prior_at_risk=len((proposed&matched)-adv),risk_match_fixed=len(proposed&matched&risks),
            second_risk=len(proposed&seconds),other_noun_risk=len(proposed&other))
    for name,xs in (("main",main),("clean",clean),("mixed",mixed),("pending",pending),("risks",risks),("wins",wins)):
        require(result["groups"][name]=={f:metrics(xs,f) for f in modes},name)
    require(result["reasons"]==Counter(now[a]["reason"] for a in main),"Karar gerekçeleri")
    summary=[dict(form=w,noun=len(xs&nominal),adverb=len(xs&adv),other=len(xs&other),
                  **metrics(xs,"joint")) for w,xs in sorted(byform.items())]
    require(result["by_form"]==summary and read_tsv("bicimler_39.tsv")==
            [{k:cell(v) for k,v in row.items()} for row in summary],"Yazım grupları")
    expected_counts=dict(goal["expected"])
    expected_counts.update(corrected=len(changed&risks),lost=len(lost),kept=len(protected-lost),
        existing_mismatches=8,proposed=len(changed),right=len(changed&adv),wrong=len(changed-adv),
        new_wrong=len((changed&pending)-adv),match_risk=len((changed&matched)-adv),changed_choices=0)
    require(totals==expected_counts,"Özet")
    print("P518 · Kayıtlar doğrulandı",flush=True)
