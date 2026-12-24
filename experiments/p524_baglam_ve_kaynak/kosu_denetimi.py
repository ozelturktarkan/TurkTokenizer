"""Tamamlanan P524 kayıtlarını kuralları tekrar çalıştırmadan doğrula."""
from pathlib import Path
import csv
import gzip
import json
from collections import Counter
import sys
if not __package__:
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.p524_baglam_ve_kaynak.hazirla import (
    A1, HERE, ROOT, RUN, PREV, BASE, cohorts, table, SPLIT, digest, read, require,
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
    require(rc["phase"]==prep["phase"]==result["phase"]=="P524" and rc["split"]==prep["split"]==SPLIT
            and prep["a1_contract_id"]==rc["a1_contract_id"]==A1
            and rc["source_run"]==prep["source_run"]==result["source_run"]==RUN.name
            and rc["preparation"]==mark["preparation"]==read(out/"run.json")["preparation"]==digest(HERE/"preparation.json")
            and rc["checkpoint"]==digest(out/"tarama.json") and mark["trace_sha256"]==digest(out/"izler.jsonl.gz")
            and mark["control_sha256"]==digest(out/"girdiler.json"), "Koşu kimliği")
    for group in ("sources","package"):
        for key,h in prep[group].items():
            f = (ROOT/key).resolve()
            require(f.is_relative_to(ROOT) and digest(f)==h,key)
    expected = {"izler.jsonl.gz", "girdiler.json", "kosullar.tsv", "dallar.tsv", "odak_14.tsv", "acik_7.tsv", "tarihi_7.tsv", "koruma_1022.tsv", "eski_991.tsv", "aday_etiket_8.tsv", "kaynak_incelemesi_26.tsv", "risk_17.tsv", "celiski_100.tsv", "degisimler.tsv", "kontroller.json", "result.json", "SONUC.md"}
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
    require(inputs["phase"]=="P524" and inputs["source_run"]==RUN.name and inputs["baseline_differences"]==0
            and not inputs["applied"] and not result["model_scored"] and not result["labels_changed"]
            and ctrl["baseline_equal"] and ctrl["controls_equal"] and not ctrl["applied"]
            and not ctrl["labels_changed"] and result["protection"]==ctrl["protection"],"Temel koşul")
    require(all(totals[k]==v for k,v in goal["expected"].items()),"Beklenen sayılar")
    modes=goal["modes"]
    for name,key in [("kosullar.tsv","groups"),("dallar.tsv","branches")]:
        require(read_tsv(name)==[{k:cell(v) for k,v in row.items()} for row in result[key]],name)
    groups={(z["scope"],z["mode"]):z for z in result["groups"]+result["branches"]}
    require(len(groups)==66 and modes==["kanit","ek","ortak"],"Koşul sayısı")
    def index(name):
        rows=read_tsv(name)
        require(len(rows)==len({r["address"] for r in rows}),name)
        return {r["address"]:r for r in rows}
    focus=index("odak_14.tsv")
    protect=index("koruma_1022.tsv")
    risks=index("risk_17.tsv")
    clash=index("celiski_100.tsv")
    changes=index("degisimler.tsv")
    main=focus|protect
    old,cards,open7,dates,keep=cohorts()
    require(len(main)==1036 and focus.keys()==cards.keys() and protect.keys()==keep and
            main.keys()==old.keys() and not main.keys()&clash.keys() and
            clash.keys()=={r["address"] for r in table(RUN/"celiski_100.tsv")},"Adresler")
    prior={r["address"]:r for r in table(RUN/"risk_17.tsv")}
    risk0={a for a,r in prior.items() if int(r["risk"])}
    lost0={a for a,r in prior.items() if int(r["lost_multi"])}
    watch={r["address"] for r in table(RUN/"kaynak_incelemesi.tsv")}
    label={a for a,r in cards.items() if r["aday_anahtarı"]!=old[a]["gold"]}
    initial={a for a,r in old.items() if r["cohort"]=="koruma"}
    sets={"değişen":main.keys(),"odak":focus.keys(),"koruma":keep,"tarihi":dates,"açık":open7,
          "sıfat":dates&label,"iyelik":dates-label,"inceleme":label,"uyumlu kaynak":cards.keys()-label,
          "eski koruma":initial,"ilk kayıp":initial&open7,
          "eski kayıp":{a for a,r in old.items() if int(r["former"])},
          "hassas":{a for a,r in old.items() if int(r["sensitive"])},
          "yapı kazanımı":{a for a,r in old.items() if int(r["gained"])}}
    for b in goal["branches"]:
        code=b["branch"]
        sets[code]={a for a,r in old.items() if r["branch"]==code}
    for name,keys in (("acik_7",open7),("tarihi_7",dates),("eski_991",initial),("aday_etiket_8",label),
                      ("kaynak_incelemesi_26",watch),("risk_17",risk0|lost0)):
        require(index(name+".tsv")=={a:main[a] for a in keys},name)
    require(changes=={a:r for a,r in main.items() if r["ortak"]!=r["kanit"]} and
            len(changes)==totals["changes"],"Değişimler")
    for a,line in main.items():
        b=old[a]
        require(all(line[f]==b[f] for f in ("raw","branch","previous","former","sensitive","gained",
                "gold","selector","E","dar","yapi","kanit","ek","kanit_state","ek_state","context",
                "risk","lost_multi")) and line["old_cohort"]==b["cohort"] and
                line["cohort"]==("koruma" if a in keep else ("tarihi" if a in dates else "açık")) and
                int(line["disputed"])==int(a in label) and
                line["draft"]==cards.get(a,{}).get("aday_anahtarı","") and
                line["note"]==cards.get(a,{}).get("gerekçe",""),a+" P523 alanları")
    count=records=0
    seen,clashes=set(),set()
    with gzip.open(out/"izler.jsonl.gz","rb") as fp,gzip.open(RUN/"izler.jsonl.gz","rb") as old:
        for n,(batch,previous) in enumerate(zip(map(json.loads,fp),map(json.loads,old),strict=True),1):
            sid=batch["sid"]
            require(sid==previous["sid"] and batch["used"]==previous["used"],sid)
            count+=len(batch["used"])
            for row,b in zip(batch["records"],previous["records"],strict=True):
                records+=1
                a=f"{sid}/{row['i']}"
                require(all(row[f]==v for f,v in b.items()),a+" P523")
                if row["dar"]==["!"]:
                    require(a in clash and all(row[k]==json.loads(clash[a][k])==["!"] for k in modes),a+" çelişki")
                    clashes.add(a)
                if row["dar"]==row["E"]:
                    require(row["yapi"]==row["kanit"]==row["ek"]==row["ortak"] and a not in main,a+" sabit")
                    continue
                require(a in main and a not in seen,a+" değişiklik")
                seen.add(a)
                line=main[a]
                require(cell(row["raw"])==line["raw"] and row["branch"]==line["branch"] and
                        (line["risk"]=="1")== (a in risk0) and (line["lost_multi"]=="1")== (a in lost0),a+" anahtar")
                for k in modes:
                    keys=row[k]
                    require(json.loads(line[k])==keys and set(keys)<=set(row["candidates"]) and len(keys)==1 and keys!=["!"] and
                            (not row["allowed"] or keys[0] in row["allowed"]) and
                            line[k+"_state"]==("doğru" if keys[0]==line["gold"] else "yanlış"),a+" karar")
                    draft=line["draft"]
                    compare=""
                    if draft:
                        require(draft in row["candidates"] and line["gold"] in row["candidates"],a+" aday")
                        pair=(keys[0]==line["gold"],keys[0]==draft)
                        compare={(True,True):"ikisi",(False,True):"yalnız taslak",
                                 (True,False):"yalnız kaynak",(False,False):"diğer"}[pair]
                    require(line[k+"_review"]==compare,a+" taslak ayrımı")
                rec=row["rule"]
                require(row["cues"]==json.loads(line["cues"]) and rec==json.loads(line["rule"]) and
                        rec["selected"]==(row["kanit"]!=row["ortak"]) and
                        (not rec["selected"] or rec["options"]==row["ortak"]) and
                        (row["yapi"]==row["dar"] or row["ortak"]==row["kanit"]),a+" dayanak")
    require(n==totals["sentences"] and count==totals["eligible"] and records==totals["records"] and
            seen==main.keys() and clashes==clash.keys(),"Kapanış")
    for k in modes:
        require(Counter(r[k+"_review"] for r in focus.values())==Counter(result["review"][k]),"Taslak sayıları")
        for scope,addresses in sets.items():
            g=groups[scope,k]
            hit={a for a in addresses if main[a][k+"_state"]=="doğru"}
            base={a for a in addresses if main[a]["kanit_state"]=="doğru"}
            changed={a for a in addresses if main[a][k]!=main[a]["kanit"]}
            require(len(addresses)==g["n"]==g["single"] and len(hit)==g["single_hit"] and
                    len(addresses-hit)==g["wrong_single"] and len(hit-base)==g["fixed"] and
                    len(hit&base)==g["retained"] and len(base-hit)==g["lost"] and len(changed)==g["changed"]
                    and len(changed-hit-base)==g["wrong_again"],scope+" "+k)
        require(groups["değişen",k]["single_hit"]==groups["odak",k]["single_hit"]+
                groups["koruma",k]["single_hit"] and groups["odak",k]["single_hit"]==
                groups["açık",k]["single_hit"]+groups["tarihi",k]["single_hit"],k+" gruplar")
        p=result["protection"][k]
        resolved={a for a,r in risks.items() if r[k+"_state"]=="doğru"}
        require(p["risk_fixed"]==len(risk0&resolved) and p["multi_recovered"]==len(lost0&resolved)
                and p["union_fixed"]==len(resolved),k+" risk")
        for field in ("n","single_hit","wrong_single","single","multi","silent","conflict","changed","harmed","corrected"):
            require(groups["tümü",k][field]==groups["ana",k][field]+groups["diğer",k][field] and
                    groups["ana",k][field]==groups["değişen",k][field]+groups["sabit",k][field],k+" "+field)
        require(groups["diğer",k]["changed"]==groups["sabit",k]["changed"]==0,k+" dış fark")
    print("P524 · Kayıtlar doğrulandı",flush=True)
