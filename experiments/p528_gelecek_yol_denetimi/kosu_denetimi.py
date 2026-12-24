"""Tamamlanan P528 kayıtlarını kuralları tekrar çalıştırmadan doğrula."""
from pathlib import Path
import csv
import gzip
import json
from collections import Counter
import sys
if not __package__:
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.p528_gelecek_yol_denetimi.hazirla import (
    A1, HERE, ROOT, RUN, index, SPLIT, digest, read, require,
)


from experiments.p528_gelecek_yol_denetimi.olcum import SCOPES, TABLES, FIELDS, FOUR, load_groups
from experiments.p511_bulunma_iyelik.olcum import cell


def audit(out):
    receipt=out/"receipt.json"
    prep = read(HERE/"preparation.json")
    rc, mark = read(receipt), read(out/"tarama.json")
    result = read(out/"result.json")
    goal = read(HERE/"hedefler.json")
    ctrl = read(out/"kontroller.json")
    totals = result["totals"]
    require(rc["phase"]==prep["phase"]==result["phase"]=="P528" and rc["split"]==prep["split"]==SPLIT
            and prep["a1_contract_id"]==rc["a1_contract_id"]==A1
            and rc["source_run"]==prep["source_run"]==result["source_run"]==RUN.name
            and rc["preparation"]==mark["preparation"]==read(out/"run.json")["preparation"]==digest(HERE/"preparation.json")
            and rc["checkpoint"]==digest(out/"tarama.json") and mark["trace_sha256"]==digest(out/"izler.jsonl.gz")
            and mark["control_sha256"]==digest(out/"girdiler.json"), "Koşu kimliği")
    for group in ("sources","package"):
        for key,h in prep[group].items():
            f = (ROOT/key).resolve()
            require(f.is_relative_to(ROOT) and digest(f)==h,key)
    expected = {"izler.jsonl.gz", "girdiler.json", "kosullar.tsv", "dallar.tsv", "ana_11613.tsv", "odak_38.tsv", "cogul_bas_14.tsv", "koruma_6661.tsv", "etkin_117.tsv", "kaynak_inceleme_14.tsv", "sabit_433.tsv", "kok_eksigi_2.tsv", "kaynak_9.tsv", "etiket_8.tsv", "risk_17.tsv", "celiski_100.tsv", "degisimler.tsv", "kayiplar.tsv", "gerekceler.tsv", "rakipler.tsv", "kontroller.json", "result.json", "SONUC.md"}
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
    require(inputs["phase"]=="P528" and inputs["source_run"]==RUN.name and inputs["baseline_differences"]==0
            and not inputs["applied"] and not result["model_scored"] and not result["labels_changed"]
            and ctrl["baseline_equal"] and ctrl["controls_equal"] and not ctrl["applied"]
            and not ctrl["labels_changed"] and result["protection"]==ctrl["protection"],"Temel koşul")
    require(all(totals[k]==v for k,v in goal["expected"].items()),"Beklenen sayılar")
    modes=goal["modes"]
    for name,key in [("kosullar.tsv","groups"),("dallar.tsv","branches")]:
        require(read_tsv(name)==[{k:cell(v) for k,v in row.items()} for row in result[key]],name)
    groups={(z["scope"],z["mode"]):z for z in result["groups"]+result["branches"]}
    require(modes==["ek27","dar28","ek28"] and
            set(groups)=={(s,k) for s in (*SCOPES,*FOUR) for k in modes},"Koşullar")
    old,subsets,check,risk,lost=load_groups()
    main=index(read_tsv("ana_11613.tsv"))
    clash=index(read_tsv("celiski_100.tsv"))
    changed={a for a,r in main.items() if r["ek28"]!=r["ek27"]}
    losses=changed&subsets["koruma"]
    require(old.keys()==main.keys() and check.keys()==clash.keys() and len(changed)==totals["changes"]
            and len(losses)==totals["losses"],"Adresler")
    tables={name:subsets[group] for name,group in TABLES.items()}
    tables.update(degisimler=changed,kayiplar=losses)
    for name,addresses in tables.items():
        require(index(read_tsv(name+".tsv"))=={a:main[a] for a in addresses},name)
    require(read_tsv("gerekceler.tsv")==[{k:cell(v) for k,v in r.items()} for r in result["reasons"]],
            "Gerekçe tablosu")
    require(read_tsv("rakipler.tsv")==[{k:cell(v) for k,v in r.items()} for r in result["coverage"]]
            and {r["chosen_family"] for r in result["coverage"]}=={"çekimli","adlaşmış","farklı kök"},
            "Rakip özeti")
    for line in result["coverage"]:
        group=line["chosen_family"]
        items=[main[a] for a in subsets[group]]
        require(len(items)==line["n"] and all(r["chosen_family"]==group for r in items)
                and all(line[k]==sum(int(r[k]) for r in items) for k in ("in_candidates","in_rivals","permitted"))
                and all(line[k]==groups[group,k]["fixed"] for k in modes[1:]),group)
    require({a for a,r in main.items() if r["plural_control"]=="1"}==subsets["çoğul"],"Çoğul izleri")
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
                require(all(r[name]==value for name,value in base.items()) and a not in seen,a+" P527")
                seen.add(a)
                active=base["dar26"]!=base["ek27"]
                counts["prior_examined"]+=int("rule26" in r)
                counts["baseline_active"]+=int("rule25" in r)
                counts["future"]+=int("rule27" in r)
                require(active==("rule28" in r)==(a in subsets["etkin"]) and
                        (a in main)==bool(r["branch"]) and (a in clash)==(r["ek27"]==["!"]),a+" alan")
                if a in clash:
                    require(all(json.loads(clash[a][k])==r[k]==["!"] for k in modes),a+" çelişki")
                if not active:
                    require(all(r[k]==r["ek27"] for k in modes),a+" sabit")
                else:
                    counts["examined"]+=1
                    rule=r["rule28"]
                    opts=rule["options"]
                    pools=r["rivals27"]
                    pool=set(r["dar26"]).union(*pools.values())
                    b=main[a]
                    require(set(pools)=={"finite","nominal","other"} and set(opts)<=pool<=set(r["candidates"])
                            and json.loads(b["rivals27"])==pools,a+" rakip havuzu")
                    families={"finite":"çekimli","nominal":"adlaşmış","other":"farklı kök"}
                    require([families[k] for k,v in pools.items() if r["ek27"][0] in v]==[rule["family"]]
                            and rule["family"]==b["chosen_family"],a+" önceki seçim")
                    gold=b["gold"]
                    require(int(b["in_candidates"])==int(gold in r["candidates"]) and
                            int(b["in_rivals"])==int(gold in pool) and
                            int(b["permitted"])==int(gold in pool and (not r["allowed"] or gold in r["allowed"])),
                            a+" kaynak erişimi")
                    permitted=len(opts)==1 and (not r["allowed"] or opts[0] in r["allowed"])
                    require(rule["level"] in (0,1,2) and (rule["level"] or not opts) and
                            rule["selected"]==(r["ek28"]!=r["ek27"]) and
                            rule["blocked"]==bool(rule["level"] and not rule["selected"]) and
                            r["ek28"]==(opts if permitted else r["ek27"]) and
                            r["dar28"]==(r["ek28"] if rule["level"]==2 else r["ek27"]) and
                            all(len(r[k])==1 and r[k][0] in pool for k in modes),
                            a+" özgün aday")
                    require(json.loads(b["question_person"])==r["facts28"]["question_person"]
                            and b["agreement"]==r["facts28"]["agreement"] and b["reason"]==rule["reason"]
                            and b["level"]==str(rule["level"]),a+" kişi ve karar")
                if a not in main:
                    continue
                b=main[a]
                require(b["branch"]==r["branch"] and b["raw"]==cell(r["raw"]) and
                        b["examined"]==str(int(active)) and b["selector"]==old[a]["selector"] and
                        b["gold"]==old[a]["gold"] and json.loads(b["rule28"])==r.get("rule28",{}) and
                        json.loads(b["facts28"])==r.get("facts28",{}) and
                        json.loads(b["dar26"])==r["dar26"] and json.loads(b["dar27"])==r["dar27"]
                        and b["context"]==old[a]["context"] and
                        bool(b["review_topic"])==(a in subsets["kaynak izleme"]),a+" alanlar")
                prev=old[a]["ek27_state"]
                for k in modes:
                    paths=r[k]
                    status=prev if not active else ("doğru" if paths==[b["gold"]] else "yanlış")
                    require(json.loads(b[k])==paths and b[k+"_state"]==status,a+" "+k)
    require(main.keys()<=seen and clash.keys()<=seen and
            all(counts[f]==inputs[f]==totals[f] for f in ("sentences","eligible","records","future","examined","baseline_active","prior_examined")),
            "İz bütünlüğü")
    for k in modes:
        c=groups["ana",k]
        for f in FIELDS:
            require(groups["tümü",k][f]==c[f]+groups["diğer",k][f] and
                    c[f]==sum(groups[code,k][f] for code in FOUR) and
                    c[f]==sum(groups[group,k][f] for group in ("odak","koruma","diğer ana"))
                    and groups["odak",k][f]==sum(groups[group,k][f] for group in ("çekimli","adlaşmış","farklı kök"))
                    and groups["odak",k][f]==groups["kayıp",k][f]+groups["farklı yanlış",k][f]
                    and groups["etkin",k][f]==groups["odak",k][f]+groups["etkin koruma",k][f]
                    and groups["koruma",k][f]==groups["sabit koruma",k][f]+groups["etkin koruma",k][f]
                    and groups["çoğul",k][f]==groups["çoğul koruma",k][f]+groups["eski kayıp",k][f],
                    k+" "+f)
        require(groups["diğer",k]["changed"]==groups["sabit koruma",k]["changed"]==groups["diğer ana",k]["changed"]==0
                and c["fixed"]==sum(main[a][k+"_state"]=="doğru" for a in subsets["odak"])
                and c["lost"]==sum(main[a][k+"_state"]!="doğru" for a in subsets["koruma"])
                and c["retained"]+c["lost"]==6661 and c["single_hit"]==c["retained"]+c["fixed"]
                and c["changed"]==sum(r[k]!=r["ek27"] for r in main.values()),k+" değişimler")
        require(c["deferred"]==c["lost_to_silent"]==0 and c["single"]==groups["ana","ek27"]["single"],
                k+" kapsam")
        require(c["fixed"]==groups["odak",k]["fixed"]
                and groups["çoğul",k]["changed"]==groups["sabit hedef",k]["changed"]==0
                and groups["koruma",k]["lost"]==groups["etkin koruma",k]["lost"]
                and groups["eksik",k]["gap"]==2 and groups["eksik",k]["changed"]==c["unscored_change"]
                and c["changed"]==groups["etkin",k]["changed"],k+" odak ve koruma")
        for code in FOUR:
            for field in ("changed","fixed","lost","wrong_again","deferred","unscored_change"):
                require(groups[code,k][field]==sum(r[field] for r in result["reasons"]
                        if r["branch"]==code and r["mode"]==k),k+" "+code+" gerekçeler")
        resolved={a for a in risk|lost if main[a][k+"_state"]=="doğru"}
        p=result["protection"][k]
        require(p["risk_fixed"]==len(risk&resolved) and p["multi_recovered"]==len(lost&resolved)
                and p["union_fixed"]==len(resolved),k+" risk")
    print("P528 · Kayıtlar doğrulandı",flush=True)
