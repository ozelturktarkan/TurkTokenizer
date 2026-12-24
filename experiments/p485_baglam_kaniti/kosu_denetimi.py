"""Tamamlanan P485 kayıtlarını kuralları tekrar çalıştırmadan doğrula."""
from pathlib import Path
import csv
from collections import Counter
import sys
if not __package__:
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.p485_baglam_kaniti.hazirla import (
    BANK, A1, HERE, ROOT, RUN, SPLIT, digest, read, require, lines,
)


def audit(out):
    prep = read(HERE/"preparation.json")
    rc, mark = read(out/"receipt.json"), read(out/"tarama.json")
    result = read(out/"result.json")
    goal = read(HERE/"hedefler.json")
    ctrl, cmp = read(out/"kontroller.json"), read(out/"karsilastirma.json")
    totals = result["totals"]
    require(rc["phase"]==prep["phase"]==result["phase"]=="P485" and rc["split"]==prep["split"]==SPLIT
            and prep["a1_contract_id"]==rc["a1_contract_id"]==A1
            and rc["source_run"]==prep["source_run"]==result["source_run"]==RUN.name
            and rc["preparation"]==mark["preparation"]==read(out/"run.json")["preparation"]==digest(HERE/"preparation.json")
            and rc["checkpoint"]==digest(out/"tarama.json") and mark["trace_sha256"]==digest(out/"izler.jsonl")
            and mark["control_sha256"]==digest(out/"birimler.jsonl"), "Koşu kimliği")
    for group in ("sources","package"):
        for key,h in prep[group].items():
            f = (ROOT/key).resolve()
            require(f.is_relative_to(ROOT) and digest(f)==h,key)
    expected = {"izler.jsonl","birimler.jsonl","inceleme.tsv","kontroller.tsv","coklu.tsv","yan_etkiler.tsv","rakipler.tsv","ana.tsv","adresler.tsv","diger_farklar.tsv","kaynak_kontrol.tsv",
                "acik.tsv","result.json","kontroller.json","karsilastirma.json","SONUC.md"}
    require(set(rc["outputs"])==expected and all(digest(out/k)==v for k,v in rc["outputs"].items()),"Çıktılar")
    require(not any(z[f] for z in (prep,rc,result) for f in ("applied","production_changed","sealed_test_used",
            "training_applied","calibration_applied")) and not result["independent_evaluation"],"Kapsam")
    require(mark["checks"]==ctrl["checks"]==result["checks"] and
            len(set(mark["checks"]))==len(mark["checks"])==prep["inventory"]["checks"]==rc["checks"]
            and totals==rc["split_counts"]==cmp["totals"] and cmp==result["comparison"],"Sayaçlar")
    docs=list(lines(out/"birimler.jsonl"))
    require(docs==[dict(package=n,units=r["units"]) for n in range(466,475)
                   for r in lines(BANK[n]/"birimler.jsonl")],"Ham birimler")
    data={(z["package"],w["address"]):w for z in docs for w in z["units"] if z["package"]!=466 or w["word"]}
    prior={(v["package"],v["position"]):v for v in lines(RUN/"izler.jsonl")}
    traces=list(lines(out/"izler.jsonl"))
    bank={(v["package"],v["position"]):v for v in traces}
    require(len(traces)==len(bank)==totals["traces"]==6834 and bank.keys()==prior.keys()==data.keys()
            and len({k for n,k in data})==totals["units"]==5913 and len(ctrl["excluded"])==55
            and not set(ctrl["excluded"])&{k for n,k in bank},"Kapsam")
    modes=("left","right","both")
    labels=("P484","kaynak","ikisi","başka","ertele")
    for key,v in bank.items():
        u=data[key]
        require(v["raw"]==u["raw"]==prior[key]["raw"] and not v["applied"] and set(v["modes"])==set(modes),key)
        for z in v["modes"].values():
            require(set(z["paths"])<=set(u["keys"]) and bool(z["paths"])==(z["kind"]!="ertele")
                    and z["reason"] and (not z["paths"] or u["complete"] and u["word"] and u["group"] is not None),key)
    rows=result["rows"]
    require(len(rows)==len(goal["questions"])==totals["questions"]==389,"Sorular")
    grouped={}
    for q,r in zip(goal["questions"],rows):
        key=q["package"],q["position"]
        grouped.setdefault(key[1],[]).append(r)
        require(all(r[f]==x for f,x in q.items()) and r["full"]==r["old"]==q["baseline"]
                and r["full"]["paths"]==prior[key]["full"] and r["raw"]==bank[key]["raw"],key)
        for m in modes:
            a=bank[key]["modes"][m]
            paths=set(a["paths"])
            previous=bool(paths&set(q["baseline"]["paths"]))
            source=q["source"] in paths
            state={(False,False):"başka",(True,False):"P484",(False,True):"kaynak",(True,True):"ikisi"}[previous,source]
            require(r["test"][m]==dict(a,state=state if paths else "ertele",
                    preferred=bool(paths&set(q["preferred"]))),key)
    def check_counts(rs,group):
        for m in modes:
            c=Counter(r["test"][m]["state"] for r in rs)
            require(group[m]=={v:c[v] for v in labels},"Yön sayımı")
    def distinct(rs):
        seen={}
        for r in rs:
            seen.setdefault(r["position"],r)
        return list(seen.values())
    main=[q for q in rows if q["cohort"]=="ana"]
    controls=[q for q in rows if q["group"]=="korunan"]
    require(len(main)==totals["focus"]==198 and len(distinct(main))==totals["focus_addresses"]==177
            and len(controls)==351 and result["controls"]==ctrl["rows"]==controls
            and totals["baseline"]=={f:sum(q["full"][f] for q in rows) for f in ("one","multi","preferred","source")}
            ==dict(one=351,multi=6,preferred=348,source=122),"P484 tabanı")
    require(ctrl["unresolved"]==[r for r in rows if r["status"]!="uyum"] and
            len(ctrl["unresolved"])==totals["unresolved"]==6 and
            all(ctrl[f]==goal[f] for f in ("active","controls","excluded")),"Kontroller")
    require(Counter(q["cohort"] for q in rows)=={"ana":198,"diğer fark":20,"kaynakla uyum":122,"kaynak sınırı":17,"ayrı":32},
            "Ölçüm grupları")
    for name,group in totals["cohorts"].items():
        check_counts([q for q in rows if q["cohort"]==name],group)
    check_counts(distinct(main),totals["address_counts"])
    for family in goal["focus_groups"]:
        group=totals["families"][family]
        sample=[q for q in main if q["difference"]==family]
        require(len(sample)==group["questions"] and len(distinct(sample))==group["addresses"],family)
        check_counts(sample,group["scores"])
    require(totals["control_opposition"]==[q["position"] for q in rows if q["cohort"]=="kaynakla uyum"
            and q["test"]["both"]["state"] in ("P484","başka")],"Kaynak karşıtlığı")
    pairs=cmp["paired"]
    require(len(grouped)==totals["addresses"]==365 and len(pairs)==totals["paired"]==24
            and {p["position"] for p in pairs}=={k for k,qs in grouped.items() if len(qs)==2}
            and totals["divergent"]==sum(not p["same"] for p in pairs)
            and totals["probe_divergent"]==sum(not p["same_probe"] for p in pairs),"Çift görevler")
    conflicts=set()
    for p in pairs:
        x,y=grouped[p["position"]]
        require(p["same"]==(set(x["full"]["paths"])==set(y["full"]["paths"])) and
                p["same_probe"]==all(x["test"][m]["paths"]==y["test"][m]["paths"] for m in modes),p["position"])
        if x["cohort"]=="ana" and (x["source"]!=y["source"] or
                any(x["test"][m]["state"]!=y["test"][m]["state"] for m in modes)):
            conflicts.add(p["position"])
    require(set(totals["address_conflicts"])==conflicts,"Çift sayım")
    targets={(r["package"],r["position"]) for r in rows}
    extra=cmp["extra"]
    require(len(extra)==totals["extra"] and {(z["package"],z["position"]) for z in extra}==
            {k for k,v in bank.items() if k not in targets and v["modes"]["both"]["paths"]},"Ek işaretler")
    require(len(cmp["rivals"])==totals["rivals"]==7 and all(
            z[f]==prior[z["package"],z["position"]][f] for z in cmp["rivals"] for f in ("proposal","hint")),"Öneriler")
    for f,n in (("ana.tsv",198),("adresler.tsv",177),("diger_farklar.tsv",20),("kaynak_kontrol.tsv",122),
                ("rakipler.tsv",7),("inceleme.tsv",389),("kontroller.tsv",351),("acik.tsv",6),("coklu.tsv",6),
                ("yan_etkiler.tsv",len(extra))):
        with (out/f).open(encoding="utf-8-sig",newline="") as file:
            tab = list(csv.reader(file,delimiter="\t"))
        require(len(tab)==n+1 and all(len(row)==len(tab[0]) for row in tab),f)
    print("P485 makbuzu, 198 ana soru, 351 tek yol ve 389 soru doğrulandı.")


if __name__=="__main__":
    out = (HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    audit(out)
