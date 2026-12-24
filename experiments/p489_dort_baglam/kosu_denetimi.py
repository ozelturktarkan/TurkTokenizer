"""Tamamlanan P489 kayıtlarını kuralları tekrar çalıştırmadan doğrula."""
from pathlib import Path
import csv
import json
from collections import Counter
import sys
if not __package__:
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.p489_dort_baglam.hazirla import (
    BANK, A1, HERE, ROOT, RUN, PHYSICAL, SPLIT, digest, read, require, lines,
)


def audit(out):
    prep = read(HERE/"preparation.json")
    rc, mark = read(out/"receipt.json"), read(out/"tarama.json")
    result = read(out/"result.json")
    goal = read(HERE/"hedefler.json")
    ctrl, cmp = read(out/"kontroller.json"), read(out/"karsilastirma.json")
    totals = result["totals"]
    require(rc["phase"]==prep["phase"]==result["phase"]=="P489" and rc["split"]==prep["split"]==SPLIT
            and prep["a1_contract_id"]==rc["a1_contract_id"]==A1
            and rc["source_run"]==prep["source_run"]==result["source_run"]==RUN.name
            and rc["preparation"]==mark["preparation"]==read(out/"run.json")["preparation"]==digest(HERE/"preparation.json")
            and rc["checkpoint"]==digest(out/"tarama.json") and mark["trace_sha256"]==digest(out/"izler.jsonl")
            and mark["control_sha256"]==digest(out/"birimler.jsonl"), "Koşu kimliği")
    for group in ("sources","package"):
        for key,h in prep[group].items():
            f = (ROOT/key).resolve()
            require(f.is_relative_to(ROOT) and digest(f)==h,key)
    expected = {"izler.jsonl","birimler.jsonl","inceleme.tsv","diger_farklar.tsv","ana.tsv","adresler.tsv","kaynak_kontrol.tsv","kontroller.tsv","coklu.tsv","acik.tsv","yan_etkiler.tsv","rakipler.tsv","yeni_oneriler.tsv","ek_kanit.tsv","karsilastirma.json","kontroller.json","result.json","SONUC.md"}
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
    prior={(v["package"],v["position"]):v for v in lines(PHYSICAL/"izler.jsonl")}
    before={(r["package"],r["position"]):r for r in lines(RUN/"izler.jsonl")}
    traces=list(lines(out/"izler.jsonl"))
    bank={(v["package"],v["position"]):v for v in traces}
    require(len(traces)==len(bank)==totals["traces"]==6834 and bank.keys()==before.keys()==prior.keys()==data.keys()
            and len({k for n,k in data})==totals["units"]==5913 and len(ctrl["excluded"])==55
            and not set(ctrl["excluded"])&{k for n,k in bank},"Kapsam")
    modes=("base","safe","both")
    labels=("P484","kaynak","ikisi","başka","ertele")
    for key,v in bank.items():
        u=data[key]
        require(v["raw"]==u["raw"]==prior[key]["raw"]==before[key]["raw"] and not v["applied"]
                and set(v["probes"])=={"local","history"} and 0<=v["available"]<=4,key)
        base=before[key]["modes"]["both"]
        local,ext=v["probes"]["local"],v["probes"]["history"]
        require(v["available"] or local==ext,key)
        v["modes"]=dict(base=base,safe=base if base["paths"] else local,both=base if base["paths"] else ext)
        for z in (base,local,ext):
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
        require(r["previous"]==r["test"]["base"],key)
        for m in (*modes,"local","history"):
            a=bank[key]["modes" if m in modes else "probes"][m]
            paths=set(a["paths"])
            previous=bool(paths&set(q["baseline"]["paths"]))
            source=q["source"] in paths
            state={(False,False):"başka",(True,False):"P484",(False,True):"kaynak",(True,True):"ikisi"}[previous,source]
            require(r["test" if m in modes else "probe"][m]==dict(a,state=state if paths else "ertele",
                    preferred=bool(paths&set(q["preferred"]))),key)
    def check_counts(rs,group):
        for m in modes:
            c=Counter(r["test"][m]["state"] for r in rs)
            require(group[m]=={v:c[v] for v in labels},"Aşama sayımı")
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
    selected=[r for r in rows if r["cohort"]=="diğer fark"]
    combined=main+selected
    t=totals["scores"]
    require(len(selected)==20 and len(combined)==218 and len(distinct(combined))==t["addresses"]
            and all(not q["previous"]["paths"] for q in selected)
            and t["preserved"]==sum(r["test"]["both"]==r["previous"] for r in main)==198,"Karşılaştırma")
    check_counts(combined,t["combined"])
    check_counts(distinct(combined),t["combined_addresses"])
    for g,bs in goal["panels"].items():
        check_counts([q for q in selected if q["branch"] in bs],t["groups"][g])
    require(t["single"]==sum(len(r["test"]["both"]["paths"])==1 for r in selected)
            and t["multi"]==sum(len(r["test"]["both"]["paths"])>1 for r in selected)
            and t["raw_opposition"]==[r["position"] for r in rows if r["cohort"]=="kaynakla uyum"
                and r["probe"]["history"]["state"] in ("P484","başka")],"Öneri sayımı")
    panel={(r["package"],r["position"]):r["cohort"] for r in rows}
    held=set(map(tuple,goal["controls"]))
    active=set(map(tuple,goal["active"]))
    proofs=[]
    additions=[]
    for k,v in bank.items():
        old=v["modes"]["base"]["paths"]
        a,b=v["probes"]["local"],v["probes"]["history"]
        meta=dict(package=k[0],position=k[1],raw=v["raw"],cohort=panel.get(k,"ek"),control=k in held,active=k in active)
        if a["paths"] or b["paths"]:
            proofs.append(dict(meta,available=v["available"],previous=old,local=a["paths"],history=b["paths"],
                        changed=a["paths"]!=b["paths"],kind=b["kind"],reason=b["reason"],
                        conflict=bool(old and b["paths"] and set(old).isdisjoint(b["paths"]))))
        if not old and b["paths"]:
            additions.append(dict(meta,**b))
    require(proofs==cmp["probes"] and additions==cmp["changes"] and t["instances"]==len(proofs)
            and t["added"]==len(additions) and t["history"]==sum(r["changed"] for r in proofs)
            and t["conflicts"]==sum(r["conflict"] for r in proofs),"Yeni kanıtlar")
    previous={k for k,v in before.items() if k not in targets and v["modes"]["both"]["paths"]}
    current={(r["package"],r["position"])for r in extra}
    require(len(previous)==42 and t["extra_retained"]==len(current&previous) and
            t["extra_added"]==len(current-previous) and all(
            r["paths"]==bank[r["package"],r["position"]]["modes"]["both"]["paths"] for r in extra),"Ek öneriler")
    def kind(keys):
        if len(keys)<2:
            return "tek" if keys else "erteleme"
        if len(keys)==2:
            a,b=map(json.loads,keys)
            if a[2] and b[2]:
                last={a[2][-1][0],b[2][-1][0]}
                a[2][-1][0]=b[2][-1][0]=""
                if last=={"CONV_KEN","COP_WHILE"} and a==b:
                    return "yalnız son etiket"
        return "diğer çoklu"
    profiles=cmp["profiles"]
    require(len(profiles)==len(main),"Gösterimler")
    for z,r in zip(profiles,main):
        require(z==dict(package=r["package"],position=r["position"],raw=r["raw"],family=r["difference"],
            previous=kind(r["previous"]["paths"]),current=kind(r["test"]["both"]["paths"]),
            keys=r["test"]["both"]["paths"]),r["position"])
    counts=Counter(z["current"] for z in profiles)
    require(totals["forms"]=={n:counts[n] for n in ("tek","yalnız son etiket","diğer çoklu","erteleme")}
            and totals["terminal_addresses"]==len({z["position"] for z in profiles if z["current"]=="yalnız son etiket"}),
            "Son etiket sayımı")
    for f,n in (("ek_kanit.tsv",len(proofs)),("yeni_oneriler.tsv",len(additions)),("ana.tsv",198),
                ("adresler.tsv",t["addresses"]),("diger_farklar.tsv",20),("kaynak_kontrol.tsv",122),
                ("rakipler.tsv",7),("inceleme.tsv",389),("kontroller.tsv",351),("acik.tsv",6),("coklu.tsv",6),
                ("yan_etkiler.tsv",len(extra))):
        with (out/f).open(encoding="utf-8-sig",newline="") as file:
            tab = list(csv.reader(file,delimiter="\t"))
        require(len(tab)==n+1 and all(len(row)==len(tab[0]) for row in tab),f)
    print("P489 makbuzu, 20 fark, 198 koruma ve 389 soru doğrulandı.")


if __name__=="__main__":
    out = (HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    audit(out)
