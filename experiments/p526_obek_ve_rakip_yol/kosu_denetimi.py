"""Tamamlanan P526 kayıtlarını kuralları tekrar çalıştırmadan doğrula."""
from pathlib import Path
import csv
import gzip
import json
from collections import Counter
import sys
if not __package__:
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.p526_obek_ve_rakip_yol.hazirla import (
    A1, HERE, ROOT, RUN, index, SPLIT, digest, read, require,
)


from experiments.p526_obek_ve_rakip_yol.olcum import SCOPES, TABLES, FIELDS, FOUR, load_groups
from experiments.p511_bulunma_iyelik.olcum import cell


def audit(out):
    receipt=out/"receipt.json"
    prep = read(HERE/"preparation.json")
    rc, mark = read(receipt), read(out/"tarama.json")
    result = read(out/"result.json")
    goal = read(HERE/"hedefler.json")
    ctrl = read(out/"kontroller.json")
    totals = result["totals"]
    require(rc["phase"]==prep["phase"]==result["phase"]=="P526" and rc["split"]==prep["split"]==SPLIT
            and prep["a1_contract_id"]==rc["a1_contract_id"]==A1
            and rc["source_run"]==prep["source_run"]==result["source_run"]==RUN.name
            and rc["preparation"]==mark["preparation"]==read(out/"run.json")["preparation"]==digest(HERE/"preparation.json")
            and rc["checkpoint"]==digest(out/"tarama.json") and mark["trace_sha256"]==digest(out/"izler.jsonl.gz")
            and mark["control_sha256"]==digest(out/"girdiler.json"), "Koşu kimliği")
    for group in ("sources","package"):
        for key,h in prep[group].items():
            f = (ROOT/key).resolve()
            require(f.is_relative_to(ROOT) and digest(f)==h,key)
    expected = {"izler.jsonl.gz", "girdiler.json", "kosullar.tsv", "dallar.tsv", "ana_11613.tsv", "odak_56.tsv", "aday_eksigi_5.tsv", "koruma_6586.tsv", "etkin_644.tsv", "etiket_8.tsv", "kaynak_9.tsv", "risk_17.tsv", "celiski_100.tsv", "degisimler.tsv", "kayiplar.tsv", "gerekceler.tsv", "kontroller.json", "result.json", "SONUC.md"}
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
    require(inputs["phase"]=="P526" and inputs["source_run"]==RUN.name and inputs["baseline_differences"]==0
            and not inputs["applied"] and not result["model_scored"] and not result["labels_changed"]
            and ctrl["baseline_equal"] and ctrl["controls_equal"] and not ctrl["applied"]
            and not ctrl["labels_changed"] and result["protection"]==ctrl["protection"],"Temel koşul")
    require(all(totals[k]==v for k,v in goal["expected"].items()),"Beklenen sayılar")
    modes=goal["modes"]
    for name,key in [("kosullar.tsv","groups"),("dallar.tsv","branches")]:
        require(read_tsv(name)==[{k:cell(v) for k,v in row.items()} for row in result[key]],name)
    groups={(z["scope"],z["mode"]):z for z in result["groups"]+result["branches"]}
    require(modes==["ek25","dar26","ek26"] and
            set(groups)=={(s,k) for s in (*SCOPES,*FOUR) for k in modes},"Koşullar")
    old,subsets,check,risk,lost=load_groups()
    main=index(read_tsv("ana_11613.tsv"))
    clash=index(read_tsv("celiski_100.tsv"))
    changed={a for a,r in main.items() if r["ek26"]!=r["ek25"]}
    losses=changed&subsets["koruma"]
    require(old.keys()==main.keys() and check.keys()==clash.keys() and len(changed)==totals["changes"]
            and len(losses)==totals["losses"],"Adresler")
    tables={name:subsets[group] for name,group in TABLES.items()}
    tables.update(degisimler=changed,kayiplar=losses)
    for name,addresses in tables.items():
        require(index(read_tsv(name+".tsv"))=={a:main[a] for a in addresses},name)
    require(read_tsv("gerekceler.tsv")==[{k:cell(v) for k,v in r.items()} for r in result["reasons"]],
            "Gerekçe tablosu")
    seen=set()
    counts=Counter()
    with gzip.open(RUN/"izler.jsonl.gz","rt",encoding="utf8") as src, gzip.open(
            out/"izler.jsonl.gz","rt",encoding="utf8") as fp:
        for a0,a1 in zip(map(json.loads,src),map(json.loads,fp),strict=True):
            sid=a0["sid"]
            require(a1["sid"]==sid and a0["used"]==a1["used"],sid)
            counts.update(sentences=1,eligible=len(a1["used"]),records=len(a1["records"]))
            for base,r in zip(a0["records"],a1["records"],strict=True):
                a=f"{sid}/{r['i']}"
                require(all(r[name]==value for name,value in base.items()) and a not in seen,a+" P525")
                seen.add(a)
                active=r["ortak"]!=r["ek25"]
                counts["baseline_active"]+=int("rule25" in r)
                require(active==("rule26" in r) and (a in main)==bool(r["branch"]) and
                        (a in clash)==(r["ek25"]==["!"]),a+" alan")
                if a in clash:
                    require(all(json.loads(clash[a][k])==r[k]==["!"] for k in modes),a+" çelişki")
                if not active:
                    require(all(r[k]==r["ek25"] for k in modes),a+" sabit")
                else:
                    counts["examined"]+=1
                    rule=r["rule26"]
                    opts=rule["options"]
                    permitted=len(opts)==1 and (not r["allowed"] or opts[0] in r["allowed"])
                    require(rule["level"] in (0,1,2) and set(opts)<=set(r["candidates"]) and
                            rule["selected"]==(r["ek26"]!=r["ek25"]) and
                            r["ek26"]==(opts if permitted else r["ek25"]) and
                            r["dar26"]==(r["ek26"] if rule["level"]==2 else r["ek25"]) and
                            all(len(r[k])==1 and r[k][0] in r["candidates"] for k in ("ek26","dar26")),
                            a+" özgün aday")
                if a not in main:
                    continue
                b=main[a]
                require(b["branch"]==r["branch"] and b["raw"]==cell(r["raw"]) and
                        b["examined"]==str(int(active)) and b["selector"]==old[a]["selector"] and
                        b["gold"]==old[a]["gold"] and json.loads(b["rule26"])==r.get("rule26",{}) and
                        json.loads(b["facts26"])==r.get("facts26",{}),a+" alanlar")
                prev=old[a]["ek25_state"]
                for k in modes:
                    paths=r[k]
                    status=prev
                    if active:
                        if not paths:
                            status="sessiz"
                        elif prev!="ölçülemedi":
                            status="doğru" if paths==[b["gold"]] else "yanlış"
                    require(json.loads(b[k])==paths and b[k+"_state"]==status,a+" "+k)
    require(main.keys()<=seen and clash.keys()<=seen and
            all(counts[f]==inputs[f]==totals[f] for f in ("sentences","eligible","records","examined","baseline_active")),
            "İz bütünlüğü")
    for k in modes:
        c=groups["ana",k]
        for f in FIELDS:
            require(groups["tümü",k][f]==c[f]+groups["diğer",k][f] and
                    c[f]==sum(groups[code,k][f] for code in FOUR) and
                    c[f]==sum(groups[group,k][f] for group in ("odak","koruma","eksik","inceleme","diğer ana","değişmeyen")),
                    k+" "+f)
        require(groups["diğer",k]["changed"]==groups["sabit koruma",k]["changed"]==groups["inceleme",k]["changed"]==groups["değişmeyen",k]["changed"]==0 and
                c["fixed"]==sum(main[a][k+"_state"]=="doğru" for a in subsets["odak"]) and
                c["lost"]==sum(main[a][k+"_state"]!="doğru" for a in subsets["koruma"]) and
                c["retained"]+c["lost"]==6586 and c["single_hit"]==c["retained"]+c["fixed"]
                and c["changed"]==sum(r[k]!=r["ek25"] for r in main.values()),k+" değişimler")
        require(c["deferred"]==c["lost_to_silent"]==0 and c["single"]==groups["ana","ek25"]["single"],
                    k+" kapsam")
        require(groups["odak",k]["fixed"]==groups["kayıp",k]["fixed"]+groups["farklı yanlış",k]["fixed"]
                and groups["koruma",k]["lost"]==groups["etkin koruma",k]["lost"]
                and groups["eksik",k]["gap"]==5 and groups["eksik",k]["changed"]==c["unscored_change"]
                and c["changed"]==groups["etkin",k]["changed"],k+" odak ve koruma")
        for code in FOUR:
            for field in ("changed","fixed","lost","wrong_again","deferred","unscored_change"):
                require(groups[code,k][field]==sum(r[field] for r in result["reasons"]
                        if r["branch"]==code and r["mode"]==k),k+" "+code+" gerekçeler")
        resolved={a for a in risk|lost if main[a][k+"_state"]=="doğru"}
        p=result["protection"][k]
        require(p["risk_fixed"]==len(risk&resolved) and p["multi_recovered"]==len(lost&resolved)
                and p["union_fixed"]==len(resolved),k+" risk")
    print("P526 · Kayıtlar doğrulandı",flush=True)
