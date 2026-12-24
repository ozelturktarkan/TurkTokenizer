"""Tamamlanan P493 kayıtlarını kuralları tekrar çalıştırmadan doğrula."""
from pathlib import Path
import csv
import json
from collections import Counter
import sys
if not __package__:
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.p493_ortak_karar.hazirla import (
    A1, HERE, ROOT, RUN, SPLIT, PANEL, digest, read, require, lines,
)


def audit(out):
    prep = read(HERE/"preparation.json")
    rc, mark = read(out/"receipt.json"), read(out/"tarama.json")
    result = read(out/"result.json")
    goal = read(HERE/"hedefler.json")
    ctrl, cmp = read(out/"kontroller.json"), read(out/"karsilastirma.json")
    totals = result["totals"]
    require(rc["phase"]==prep["phase"]==result["phase"]=="P493" and rc["split"]==prep["split"]==SPLIT
            and prep["a1_contract_id"]==rc["a1_contract_id"]==A1
            and rc["source_run"]==prep["source_run"]==result["source_run"]==RUN.name
            and rc["preparation"]==mark["preparation"]==read(out/"run.json")["preparation"]==digest(HERE/"preparation.json")
            and rc["checkpoint"]==digest(out/"tarama.json") and mark["trace_sha256"]==digest(out/"izler.jsonl")
            and mark["control_sha256"]==digest(out/"birimler.jsonl"), "Koşu kimliği")
    for group in ("sources","package"):
        for key,h in prep[group].items():
            f = (ROOT/key).resolve()
            require(f.is_relative_to(ROOT) and digest(f)==h,key)
    expected = {"izler.jsonl","birimler.jsonl","inceleme.tsv","degisimler.tsv","kaynak_kontrol.tsv","yan_etkiler.tsv","varlik.tsv","eski_cekim.tsv","cakismalar.tsv","coklu.tsv","acik.tsv","rakipler.tsv","ciftler.tsv","karsilastirma.json","kontroller.json","result.json","SONUC.md"}
    require(set(rc["outputs"])==expected and all(digest(out/k)==v for k,v in rc["outputs"].items()),"Çıktılar")
    require(not any(z[f] for z in (prep,rc,result) for f in ("applied","production_changed","sealed_test_used",
            "training_applied","calibration_applied")) and not result["independent_evaluation"],"Kapsam")
    require(mark["checks"]==ctrl["checks"]==result["checks"] and
            len(set(mark["checks"]))==len(mark["checks"])==prep["inventory"]["checks"]==rc["checks"]
            and totals==rc["split_counts"]==cmp["totals"] and cmp==result["comparison"],"Sayaçlar")
    prior=read(RUN/"result.json")
    prev=prior["comparison"]
    def key(v):
        return v["package"],v["position"]
    def indexed(rows,fn=key):
        items=list(rows)
        by={fn(v):v for v in items}
        require(len(by)==len(items),"Yinelenen kayıt")
        return by
    def delta(a,b):
        if not a:
            return "yeni" if b else "boş"
        return "kayıp" if not b else "aynı" if set(a)==set(b) else "farklı"
    def verify_counts(summary,items):
        c=Counter(v["delta"] for v in items)
        require(summary==dict(n=len(items),kept=c["aynı"],empty=c["boş"],lost=c["kayıp"],
                              different=c["farklı"],added=c["yeni"]),"Değişim özeti")
    sources=list(lines(PANEL/"birimler.jsonl"))
    docs=list(lines(out/"birimler.jsonl"))
    traces=indexed(lines(out/"izler.jsonl"))
    old=indexed(prior["rows"])
    base=indexed(prev["extra"])
    current=indexed(result["rows"])
    refs=indexed(prev["targets"],lambda v:v["position"])
    var=indexed(cmp["targets"],lambda v:v["position"])
    inputs=indexed(lines(RUN/"birimler.jsonl"),lambda v:v["position"])
    require(len(docs)==503 and len(sources)==450 and len(traces)==totals["traces"]==6887 and
            len(old)==len(current)==389 and old.keys()==current.keys() and len(base)==66
            and len(refs)==60 and refs.keys()==var.keys()==inputs.keys(),"Kapsam")
    require(not cmp["applied"] and not ctrl["applied"] and len(ctrl["excluded"])==55
            and all(ctrl[f]==goal[f] for f in ("active","controls","excluded")),"Kontroller")
    units={}
    for j,doc in enumerate(docs):
        seq=doc["units"]
        n=doc["package"]
        if j<450:
            origin=sources[j]
            require(n==origin["package"] and doc["only"] is None
                    and doc["positions"]==[u["address"] for u in origin["units"]]
                    and seq==[{f:u[f] for f in ("raw","group","word","complete","keys")}
                              for u in origin["units"]],"Paket bağlamı")
        else:
            require(n=="ek" and doc["only"] is not None and
                    doc["positions"]==[doc["code"]+"/"+str(i) for i in range(len(seq))],"Ek bağlam")
        for i,u in enumerate(seq):
            if (doc["only"] is not None and doc["only"]!=i) or (n==466 and not u["word"]):
                continue
            pos=doc["positions"][i]
            if pos in inputs:
                require(seq==inputs[pos]["units"] and i==inputs[pos]["index"],pos)
            require((n,pos) not in units,pos)
            units[n,pos]=u
    require(traces.keys()==units.keys() and len({pos for n,pos in traces})==totals["units"]==5966
            and not set(ctrl["excluded"]) & {pos for n,pos in traces}
            and sum(n=="ek" for n,pos in traces)==53,"Konum adresleri")
    changes=indexed(cmp["changes"])
    conflicts=indexed(cmp["conflicts"])
    extras=indexed(cmp["extra"])
    observed=set()
    for k,v in traces.items():
        pos=k[1]
        u=units[k]
        p=v["probe"]
        decision=p["decision"]
        b=decision["paths"]
        pool=set(u["keys"]) if u["complete"] and u["word"] and u["group"] is not None else set()
        require(v["raw"]==u["raw"] and not v["applied"] and bool(b)==(decision["kind"]!="ertele")
                and len(set(b))==len(b) and decision["reason"],k)
        for z in [decision,p["general"],*p["signals"].values(),*p.get("initial",{}).values()]:
            require(set(z["paths"])<=pool,k)
        require((pos in refs)==(p["route"]=="var"),k)
        if k in old:
            o,r=old[k],current[k]
            a=o["test"]["both"]["paths"]
            t=r["test"]["both"]
            require(all(r[f]==value for f,value in o.items() if f not in {"previous","test"})
                    and r["previous"]==o["test"]["both"] and r["delta"]==delta(a,b)
                    and all(t[f]==value for f,value in decision.items()),k)
            hit=bool(set(b)&set(o["full"]["paths"]))
            source=o["source"] in b
            state="ertele" if not b else "ikisi" if hit and source else "P484" if hit else "kaynak" if source else "başka"
            require(t["state"]==state and t["preferred"]==bool(set(b)&set(o["preferred"])),k)
        elif k[0]=="ek":
            a=refs[pos]["final"]["paths"]
        else:
            a=base.get(k,{}).get("paths",[])
        if pos in refs:
            observed.add(pos)
            r=var[pos]
            require(a==refs[pos]["final"]["paths"] and r["previous"]==refs[pos]["final"]
                    and r["delta"]==delta(a,b) and r["probe"]==p and r["final"]==decision and
                    all(r[f]==refs[pos][f] for f in ("origin","raw","words","past")),pos)
            if b:
                require(any(set(z["paths"])==set(b) for z in p["signals"].values()),pos)
        else:
            require(decision==(p["signals"]["zincir"] if p["signals"]["zincir"]["paths"] else p["general"]),k)
        require((k in changes)==(set(a)!=set(b)) and (k in extras)==(k not in old and k[0]!="ek" and bool(a or b))
                and (k in conflicts)==(p["rule"] in {"çelişki","yönelme"} or "farklı genel öneri" in p["flags"]),k)
        for collection in (changes,conflicts,extras):
            if k in collection:
                z=collection[k]
                require(z["previous"]==a and z["current"]==b and z["delta"]==delta(a,b),k)
    require(observed==set(var) and all(set(c)<=traces.keys() for c in (changes,conflicts,extras)) and
            len(changes)==totals["changes"] and len(conflicts)==totals["conflicts"],"Tüm farklar")
    qs=list(current.values())
    focus=[r for r in qs if r["cohort"] in ("ana","diğer fark")]
    source=[r for r in qs if r["cohort"]=="kaynakla uyum"]
    former=[r for r in var.values() if r["origin"]=="ek" and r["past"]]
    require(len(focus)==218 and len(source)==122 and len(former)==13
            and len({r["position"] for r in focus})==totals["focus_addresses"]==197
            and len({r["position"] for r in qs})==totals["addresses"]==365,"Paneller")
    for name,items in (("questions",qs),("focus",focus),("controls",source),("former",former),
                       ("var",var.values()),("outside",extras.values())):
        verify_counts(totals[name],items)
    require(totals["readings"]==Counter(r["final"]["kind"] for r in var.values())
            and totals["former_readings"]==Counter(r["final"]["kind"] for r in former)
            and totals["multiple"]==sum(len(v["final"]["paths"])>1 for v in var.values())
            and totals["forms"]==Counter(r["shape"] for r in focus)
            and totals["states"]==Counter(r["test"]["both"]["state"] for r in focus)
            and totals["source_opposed"]==sum(r["test"]["both"]["state"] in ("başka","P484") for r in source),
            "Dağılım")
    require(ctrl["rows"]==result["controls"]==[r for r in qs if r["group"]=="korunan"]
            and len(ctrl["rows"])==351 and ctrl["unresolved"]==[r for r in qs if r["status"]!="uyum"]
            and len(ctrl["unresolved"])==6 and len(cmp["paired"])==24 and len(cmp["rivals"])==7,"Korunanlar")
    for pair in cmp["paired"]:
        paths=[frozenset(r["test"]["both"]["paths"]) for r in qs if r["position"]==pair["position"]]
        require(len(paths)==2 and pair["now"]==(paths[0]==paths[1]),"Çift")
    for f,n in (("inceleme.tsv",389),("kaynak_kontrol.tsv",122),("yan_etkiler.tsv",len(extras)),
                ("varlik.tsv",60),("eski_cekim.tsv",13),("degisimler.tsv",len(changes)),("cakismalar.tsv",len(conflicts)),
                ("coklu.tsv",sum(len(r["test"]["both"]["paths"])>1 for r in focus)),
                ("acik.tsv",6),("rakipler.tsv",7),("ciftler.tsv",24)):
        with (out/f).open(encoding="utf-8-sig",newline="") as file:
            tab = list(csv.reader(file,delimiter="\t"))
        require(len(tab)==n+1 and all(len(row)==len(tab[0]) for row in tab),f)
    print("P493 makbuzu, 6.887 iz, 389 soru ve 60 varlık adresi doğrulandı.")


if __name__=="__main__":
    out = (HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    audit(out)
