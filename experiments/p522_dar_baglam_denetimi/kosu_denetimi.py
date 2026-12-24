"""Tamamlanan P522 kayıtlarını kuralları tekrar çalıştırmadan doğrula."""
from pathlib import Path
import csv
import gzip
import json
from collections import Counter
import sys
if not __package__:
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.p522_dar_baglam_denetimi.hazirla import (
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
    require(rc["phase"]==prep["phase"]==result["phase"]=="P522" and rc["split"]==prep["split"]==SPLIT
            and prep["a1_contract_id"]==rc["a1_contract_id"]==A1
            and rc["source_run"]==prep["source_run"]==result["source_run"]==RUN.name
            and rc["preparation"]==mark["preparation"]==read(out/"run.json")["preparation"]==digest(HERE/"preparation.json")
            and rc["checkpoint"]==digest(out/"tarama.json") and mark["trace_sha256"]==digest(out/"izler.jsonl.gz")
            and mark["control_sha256"]==digest(out/"girdiler.json"), "Koşu kimliği")
    for group in ("sources","package"):
        for key,h in prep[group].items():
            f = (ROOT/key).resolve()
            require(f.is_relative_to(ROOT) and digest(f)==h,key)
    expected = {'odak_89.tsv', 'dallar.tsv', 'result.json', 'kosullar.tsv', 'koruma_947.tsv', 'izler.jsonl.gz', 'kontroller.json', 'celiski_100.tsv', 'risk_17.tsv', 'degisimler.tsv', 'kaynak_incelemesi.tsv', 'girdiler.json', 'SONUC.md'}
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
    require(inputs["phase"]=="P522" and inputs["source_run"]==RUN.name and inputs["baseline_differences"]==0
            and not inputs["applied"] and not result["model_scored"] and not result["labels_changed"]
            and ctrl["baseline_equal"] and ctrl["controls_equal"] and not ctrl["applied"]
            and not ctrl["labels_changed"] and result["protection"]==ctrl["protection"],"Temel koşul")
    require(all(totals[k]==v for k,v in goal["expected"].items()),"Beklenen sayılar")
    modes=goal["modes"]
    for name,key in [("kosullar.tsv","groups"),("dallar.tsv","branches")]:
        require(read_tsv(name)==[{k:cell(v) for k,v in row.items()} for row in result[key]],name)
    groups={(z["scope"],z["mode"]):z for z in result["groups"]+result["branches"]}
    require(len(groups)==33 and modes==["dar","yapi","baglam"],"Koşul sayısı")
    def index(name):
        rows=read_tsv(name)
        require(len(rows)==len({r["address"] for r in rows}),name)
        return {r["address"]:r for r in rows}
    focus=index("odak_89.tsv")
    protect=index("koruma_947.tsv")
    review=index("kaynak_incelemesi.tsv")
    risks=index("risk_17.tsv")
    clash=index("celiski_100.tsv")
    changes=index("degisimler.tsv")
    main=focus|protect
    require(len(main)==1036 and len(focus)==89 and len(protect)==947 and len(review)==totals["source_review"]
            and len(changes)==totals["changes"] and len(clash)==100 and len(risks)==17,"Listeler")
    require(focus.keys()=={x["adres"] for x in table(PREV/"dar_uyusmazlik_89.tsv")} and
            protect.keys()=={x["adres"] for x in table(PREV/"dar_eslesme_947.tsv")} and
            clash.keys()=={x["address"] for x in table(RUN/"celiski_100.tsv")} and
            not clash.keys()&main.keys(),"P521 grupları")
    prior=read(PREV/"kosu_incelemesi.json")
    risk0=set(prior["narrow"]["new_risks"])
    lost0=set(prior["narrow"]["lost_multi"])
    require(risks.keys()==risk0|lost0 and risks=={a:focus[a] for a in risk0|lost0} and
            changes=={a:r for a,r in main.items() if any(r[k]!=r["dar"] for k in modes)} and
            set(prior["source_review_examples"])<=review.keys()<=main.keys(),"İzleme grupları")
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
                require(all(row[f]==b[f] for f in ("i","raw","branch","E","dar","allowed","panel","local")),a+" dar")
                if row["dar"]==["!"]:
                    require(a in clash and all(row[k]==json.loads(clash[a][k])==["!"] for k in modes),a+" çelişki")
                    clashes.add(a)
                if row["dar"]==row["E"]:
                    require(row["dar"]==row["yapi"]==row["baglam"] and a not in main,a+" sabit")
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
                for k,field,base in (("yapi","structure","dar"),("baglam","context_rule","yapi")):
                    record=row[field]
                    require(record==json.loads(line[field]) and (row[k]!=row[base])==record["selected"] and
                            (not record["selected"] or record["options"]==row[k]),a+" dayanak")
                require(row["yapi"]==row["dar"] or row["yapi"]==row["baglam"],a+" yapı önceliği")
    require(n==totals["sentences"] and count==totals["eligible"] and records==totals["records"] and
            seen==main.keys() and clashes==clash.keys(),"Kapanış")
    for k in modes:
        for scope,subset in [("değişen",main),("odak",focus),("koruma",protect)]+[
              (b["branch"],{a:r for a,r in main.items() if r["branch"]==b["branch"]}) for b in goal["branches"]]:
            g=groups[scope,k]
            right={a for a,r in subset.items() if r[k+"_state"]=="doğru"}
            require(len(subset)==g["n"]==g["single"] and len(right)==g["single_hit"] and
                    len(subset)-len(right)==g["wrong_single"] and len(right & focus.keys())==g["fixed"] and
                    len(right & protect.keys())==g["retained"] and len((subset.keys()&protect.keys())-right)==g["lost"]
                    and sum(r[k]!=r["dar"] for r in subset.values())==g["changed"],scope+" "+k)
        p=result["protection"][k]
        resolved={a for a,r in risks.items() if r[k+"_state"]=="doğru"}
        require(p["risk_fixed"]==len(risk0&resolved) and p["multi_recovered"]==len(lost0&resolved)
                and p["union_fixed"]==len(resolved),k+" risk")
        for field in ("n","single_hit","wrong_single","single","multi","silent","conflict","changed","harmed","corrected"):
            require(groups["tümü",k][field]==groups["ana",k][field]+groups["diğer",k][field] and
                    groups["ana",k][field]==groups["değişen",k][field]+groups["sabit",k][field],k+" "+field)
        require(groups["diğer",k]["changed"]==groups["sabit",k]["changed"]==0,k+" dış fark")
    print("P522 · Kayıtlar doğrulandı",flush=True)
