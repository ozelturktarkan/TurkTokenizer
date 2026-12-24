"""Tamamlanan P488 kayıtlarını kuralları tekrar çalıştırmadan doğrula."""
from pathlib import Path
import csv
import json
from collections import Counter
import sys
if not __package__:
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.p488_ken_aktarim.hazirla import (
    BANK, A1, HERE, ROOT, RUN, PHYSICAL, SPLIT, digest, read, require, lines,
)


def audit(out):
    prep = read(HERE/"preparation.json")
    rc, mark = read(out/"receipt.json"), read(out/"tarama.json")
    result = read(out/"result.json")
    goal = read(HERE/"hedefler.json")
    ctrl, cmp = read(out/"kontroller.json"), read(out/"karsilastirma.json")
    totals = result["totals"]
    require(rc["phase"]==prep["phase"]==result["phase"]=="P488" and rc["split"]==prep["split"]==SPLIT
            and prep["a1_contract_id"]==rc["a1_contract_id"]==A1
            and rc["source_run"]==prep["source_run"]==result["source_run"]==RUN.name
            and rc["preparation"]==mark["preparation"]==read(out/"run.json")["preparation"]==digest(HERE/"preparation.json")
            and rc["checkpoint"]==digest(out/"tarama.json") and mark["trace_sha256"]==digest(out/"izler.jsonl")
            and mark["control_sha256"]==digest(out/"birimler.jsonl"), "Koşu kimliği")
    for group in ("sources","package"):
        for key,h in prep[group].items():
            f = (ROOT/key).resolve()
            require(f.is_relative_to(ROOT) and digest(f)==h,key)
    expected = {"izler.jsonl","birimler.jsonl","inceleme.tsv","kontroller.tsv","coklu.tsv","yan_etkiler.tsv","rakipler.tsv","ana.tsv","taniklar.tsv","gerekceler.tsv","gosterimler.tsv","ertelenenler.tsv","degisim.tsv","adresler.tsv","diger_farklar.tsv","kaynak_kontrol.tsv",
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
        require(v["raw"]==u["raw"]==prior[key]["raw"] and not v["applied"] and set(v["modes"])==set(modes),key)
        base,safe,final=(v["modes"][m] for m in modes)
        require(base==before[key]["modes"]["both"] and before[key]["raw"]==u["raw"],key)
        require(safe==final or (safe==base and not base["paths"]),key)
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
        require(r["previous"]==r["test"]["base"],key)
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
    moves=cmp["changes"]
    t=totals["transitions"]
    deferred=[r for r in main if r["previous"]["state"]=="ertele"]
    kept=[r for r in main if r["previous"]["paths"]]
    require(len(deferred)==3 and len(kept)==195 and t["preserved"]==sum(
            r["previous"]["paths"]==r["test"]["both"]["paths"] for r in kept),"Önceki kararlar")
    check_counts(deferred,t["deferred"])
    check_counts(kept,t["protected"])
    require(t["single"]==sum(len(r["test"]["both"]["paths"])==1 for r in deferred)
            and t["multiple"]==sum(len(r["test"]["both"]["paths"])>1 for r in deferred),"Tek ve çoklu öneri")
    changed={k for k,v in bank.items() if set(v["modes"]["both"]["paths"])!=set(v["modes"]["base"]["paths"])}
    require(len(moves)==len(changed)==t["changed"] and {(m["package"],m["position"]) for m in moves}==changed,
            "Değişim kapsamı")
    panel={(r["package"],r["position"]):r["cohort"] for r in rows}
    held=set(map(tuple,goal["controls"]))
    for m in moves:
        k=m["package"],m["position"]
        a,b,c=(bank[k]["modes"][v] for v in modes)
        require(m["previous"]==a["paths"] and m["current"]==c["paths"] and m["reason"]==c["reason"]
                and m["raw"]==bank[k]["raw"] and m["cohort"]==panel.get(k,"ek") and m["control"]==(k in held)
                and m["step"]==("sağ öbek" if a!=b else "alıntı")
                and m["change"]==("eklendi" if not a["paths"] else "çekildi" if not c["paths"] else "değişti"),k)
    old={k for k,v in before.items() if k not in targets and v["modes"]["both"]["paths"]}
    new={(v["package"],v["position"]) for v in extra}
    require(len(old)==42 and (t["added"],t["removed"],t["retained"])==
            (len(new-old),len(old-new),len(new&old)),"Yan öneri farkları")
    reasons=cmp["reasons"]
    stable={k for k,v in bank.items() if v["modes"]["base"]["paths"]==v["modes"]["both"]["paths"]
            and v["modes"]["base"]["reason"]!=v["modes"]["both"]["reason"]}
    require(len(stable)==totals["reasons"]==len(reasons) and {(z["package"],z["position"]) for z in reasons}==stable,
            "Gerekçe kapsamı")
    for z in reasons:
        key=z["package"],z["position"]
        v=bank[key]
        require(z["previous"]==v["modes"]["base"]["reason"] and z["current"]==v["modes"]["both"]["reason"]
                and z["proposed"]==bool(v["modes"]["both"]["paths"]) and z["raw"]==v["raw"]
                and z["cohort"]==panel.get(key,"ek"),key)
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
    pool={r["code"]:r["units"] for r in lines(BANK[477]/"birimler.jsonl")}
    questions={(r["package"],r["position"]):r for r in rows}
    witnesses=cmp["witnesses"]
    index={(r["package"],r["position"]):r for r in witnesses}
    require(len(index)==len(witnesses) and set(index)=={k for k,r in bank.items() if r["proof"]},"Kanıt sayımı")
    for k,v in bank.items():
        base,local,final=(v["modes"][m] for m in modes)
        proof=v["proof"]
        if not proof:
            require(base==local==final,k)
            continue
        here=proof["scope"]=="aynı"
        require(here or proof["scope"]=="sonraki",k)
        pos=k[1].rsplit("/",1)[0]
        if here:
            require(proof["index"]>int(k[1].rsplit("/",1)[1]),k)
            head=data[k[0],proof["head"]]
        else:
            document,number=pos.rsplit(".",1)
            pos=document+"."+str(int(number)+1)
            head=pool[pos][proof["index"]]
        require(head["address"]==proof["head"]==pos+"/"+str(proof["index"]) and head["raw"]==proof["head_raw"]
                and head["complete"] and head["word"] and head["group"] is not None
                and proof["head_keys"] and set(proof["head_keys"])<=set(head["keys"])
                and proof["paths"] and set(proof["paths"])<=set(data[k]["keys"]),k)
        suggested=dict(kind="geniş zaman + ken",paths=proof["paths"],reason=proof["reason"])
        require(final==(base if base["paths"] else suggested) and local==(final if here else base),k)
        z=index[k]
        q=questions.get(k)
        expected=q["expected_head"] if q and q["branch"]=="K12.1" else None
        require(z==dict(package=k[0],position=k[1],raw=v["raw"],cohort=panel.get(k,"ek"),
                    old=bool(base["paths"]),expected=expected,agreement=(expected==proof["head"] if expected else None),
                    conflict=bool(base["paths"] and set(base["paths"]).isdisjoint(proof["paths"])),**proof),k)
    new_main=[z for z in witnesses if z["cohort"]=="ana" and not z["old"]]
    require(totals["evidence"]==dict(total=len(index),novel=len(new_main),
        head_match=sum(r["agreement"] is True for r in new_main),local=sum(z["scope"]=="aynı" for z in new_main),
        conflict=sum(z["conflict"] for z in witnesses)),"Tanık sayımı")
    for f,n in (("ertelenenler.tsv",3),("taniklar.tsv",len(witnesses)),("gerekceler.tsv",len(reasons)),("gosterimler.tsv",198),("degisim.tsv",len(moves)),("ana.tsv",198),("adresler.tsv",177),("diger_farklar.tsv",20),("kaynak_kontrol.tsv",122),
                ("rakipler.tsv",7),("inceleme.tsv",389),("kontroller.tsv",351),("acik.tsv",6),("coklu.tsv",6),
                ("yan_etkiler.tsv",len(extra))):
        with (out/f).open(encoding="utf-8-sig",newline="") as file:
            tab = list(csv.reader(file,delimiter="\t"))
        require(len(tab)==n+1 and all(len(row)==len(tab[0]) for row in tab),f)
    print("P488 makbuzu, 198 ana soru, 351 tek yol ve 389 soru doğrulandı.")


if __name__=="__main__":
    out = (HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    audit(out)
