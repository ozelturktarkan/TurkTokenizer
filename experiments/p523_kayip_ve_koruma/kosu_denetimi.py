"""Tamamlanan P523 kayıtlarını kuralları tekrar çalıştırmadan doğrula."""
from pathlib import Path
import csv
import gzip
import json
from collections import Counter
import sys
if not __package__:
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.p523_kayip_ve_koruma.hazirla import (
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
    require(rc["phase"]==prep["phase"]==result["phase"]=="P523" and rc["split"]==prep["split"]==SPLIT
            and prep["a1_contract_id"]==rc["a1_contract_id"]==A1
            and rc["source_run"]==prep["source_run"]==result["source_run"]==RUN.name
            and rc["preparation"]==mark["preparation"]==read(out/"run.json")["preparation"]==digest(HERE/"preparation.json")
            and rc["checkpoint"]==digest(out/"tarama.json") and mark["trace_sha256"]==digest(out/"izler.jsonl.gz")
            and mark["control_sha256"]==digest(out/"girdiler.json"), "Koşu kimliği")
    for group in ("sources","package"):
        for key,h in prep[group].items():
            f = (ROOT/key).resolve()
            require(f.is_relative_to(ROOT) and digest(f)==h,key)
    expected = {"izler.jsonl.gz", "girdiler.json", "kosullar.tsv", "dallar.tsv", "odak_45.tsv", "koruma_991.tsv", "kayip_22.tsv", "hassas_63.tsv", "kazanim_44.tsv", "risk_17.tsv", "celiski_100.tsv", "degisimler.tsv", "kaynak_incelemesi.tsv", "kontroller.json", "result.json", "SONUC.md"}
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
    require(inputs["phase"]=="P523" and inputs["source_run"]==RUN.name and inputs["baseline_differences"]==0
            and not inputs["applied"] and not result["model_scored"] and not result["labels_changed"]
            and ctrl["baseline_equal"] and ctrl["controls_equal"] and not ctrl["applied"]
            and not ctrl["labels_changed"] and result["protection"]==ctrl["protection"],"Temel koşul")
    require(all(totals[k]==v for k,v in goal["expected"].items()),"Beklenen sayılar")
    modes=goal["modes"]
    for name,key in [("kosullar.tsv","groups"),("dallar.tsv","branches")]:
        require(read_tsv(name)==[{k:cell(v) for k,v in row.items()} for row in result[key]],name)
    groups={(z["scope"],z["mode"]):z for z in result["groups"]+result["branches"]}
    require(len(groups)==51 and modes==["yapi","kanit","ek"],"Koşul sayısı")
    def index(name):
        rows=read_tsv(name)
        require(len(rows)==len({r["address"] for r in rows}),name)
        return {r["address"]:r for r in rows}
    focus=index("odak_45.tsv")
    protect=index("koruma_991.tsv")
    review=index("kaynak_incelemesi.tsv")
    risks=index("risk_17.tsv")
    clash=index("celiski_100.tsv")
    changes=index("degisimler.tsv")
    main=focus|protect
    require(len(main)==1036 and len(focus)==45 and len(protect)==991 and len(review)==totals["source_review"]
            and len(changes)==totals["changes"] and len(clash)==100 and len(risks)==17,"Listeler")
    bad,good,former,sensitive,gained=cohorts()
    require(focus.keys()==bad.keys() and protect.keys()==good.keys() and
            clash.keys()=={x["address"] for x in table(RUN/"celiski_100.tsv")} and
            not clash.keys()&main.keys(),"P522 grupları")
    prior=read(PREV/"kosu_incelemesi.json")
    tracked=table(RUN/"risk_17.tsv")
    risk0={r["address"] for r in tracked if int(r["risk"])}
    lost0={r["address"] for r in tracked if int(r["lost_multi"])}
    require(risks.keys()==risk0|lost0 and risks=={a:main[a] for a in risk0|lost0} and
            changes=={a:r for a,r in main.items() if any(r[k]!=r["yapi"] for k in modes)} and
            set(prior["source_review_examples"])==review.keys()<=main.keys(),"İzleme grupları")
    for name,keys in (("kayip_22",former),("hassas_63",sensitive),("kazanim_44",gained)):
        require(index(name+".tsv")=={a:main[a] for a in keys},name)
    for a,b in (bad|good).items():
        line=main[a]
        require(all(line[k]==b[k] for k in ("raw","branch","gold","E","dar","yapi","yapi_state",
                "previous","selector","context")) and (a in former)==bool(int(line["former"])) and
                (a in sensitive)==bool(int(line["sensitive"])) and (a in gained)==bool(int(line["gained"])),a)
        if a in gained:
            require(line["yapi"]==line["kanit"]==line["ek"],a+" yapı kazanımı")
    for a,r in review.items():
        require(all(r[f]==v for f,v in main[a].items()),a+" kaynak incelemesi")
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
                require(all(row[f]==v for f,v in b.items()),a+" P522")
                if row["dar"]==["!"]:
                    require(a in clash and all(row[k]==json.loads(clash[a][k])==["!"] for k in modes),a+" çelişki")
                    clashes.add(a)
                if row["dar"]==row["E"]:
                    require(row["yapi"]==row["kanit"]==row["ek"] and a not in main,a+" sabit")
                    continue
                require(a in main and a not in seen,a+" değişiklik")
                seen.add(a)
                line=main[a]
                require(cell(row["raw"])==line["raw"] and row["branch"]==line["branch"] and
                        (line["risk"]=="1")== (a in risk0) and (line["lost_multi"]=="1")== (a in lost0),a+" anahtar")
                for k in modes:
                    keys=row[k]
                    require(json.loads(line[k])==keys and len(keys)==1 and keys!=["!"] and
                            (not row["allowed"] or keys[0] in row["allowed"]) and
                            line[k+"_state"]==("doğru" if keys[0]==line["gold"] else "yanlış"),a+" karar")
                for k,field,base in (("kanit","proof","yapi"),("ek","extension","kanit")):
                    record=row[field]
                    require(record==json.loads(line[field]) and (row[k]!=row[base])==record["selected"] and
                            (not record["selected"] or record["options"]==row[k]),a+" dayanak")
                require(row["features"]==json.loads(line["features"]) and (row["kanit"]==row["yapi"] or row["kanit"]==row["ek"]),a+" öncelik")
    require(n==totals["sentences"] and count==totals["eligible"] and records==totals["records"] and
            seen==main.keys() and clashes==clash.keys(),"Kapanış")
    for k in modes:
        for scope,subset in [("değişen",main),("odak",focus),("koruma",protect),
              ("eski doğru",{a:focus[a] for a in former}),("hassas",{a:protect[a] for a in sensitive}),
              ("çoklu",{a:r for a,r in focus.items() if r["previous"]=="çoklu"}),
              ("eski yanlış",{a:r for a,r in focus.items() if r["previous"]=="yanlış"}),
              ("yapı kazanımı",{a:protect[a] for a in gained}),
              ("ilk koruma",{a:r for a,r in protect.items() if a not in gained})]+[
              (b["branch"],{a:r for a,r in main.items() if r["branch"]==b["branch"]}) for b in goal["branches"]]:
            g=groups[scope,k]
            right={a for a,r in subset.items() if r[k+"_state"]=="doğru"}
            require(len(subset)==g["n"]==g["single"] and len(right)==g["single_hit"] and
                    len(subset)-len(right)==g["wrong_single"] and len(right & focus.keys())==g["fixed"] and
                    len(right & protect.keys())==g["retained"] and len((subset.keys()&protect.keys())-right)==g["lost"]
                    and sum(r[k]!=r["yapi"] for r in subset.values())==g["changed"] and
                    sum(r[k]!=r["yapi"] and a not in right and a in focus for a,r in subset.items())==g["wrong_again"],scope+" "+k)
        p=result["protection"][k]
        require(groups["değişen",k]["single_hit"]==991+groups["odak",k]["fixed"]-groups["koruma",k]["lost"] and
                groups["eski doğru",k]["fixed"]==sum(main[a][k]==main[a]["E"] for a in former)
                and groups["yapı kazanımı",k]["retained"]==44,k+" eski doğrular")
        resolved={a for a,r in risks.items() if r[k+"_state"]=="doğru"}
        require(p["risk_fixed"]==len(risk0&resolved) and p["multi_recovered"]==len(lost0&resolved)
                and p["union_fixed"]==len(resolved),k+" risk")
        for field in ("n","single_hit","wrong_single","single","multi","silent","conflict","changed","harmed","corrected"):
            require(groups["tümü",k][field]==groups["ana",k][field]+groups["diğer",k][field] and
                    groups["ana",k][field]==groups["değişen",k][field]+groups["sabit",k][field],k+" "+field)
        require(groups["diğer",k]["changed"]==groups["sabit",k]["changed"]==0,k+" dış fark")
    print("P523 · Kayıtlar doğrulandı",flush=True)
