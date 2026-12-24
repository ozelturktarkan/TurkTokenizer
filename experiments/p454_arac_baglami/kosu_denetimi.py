"""Yalnız tamamlanmış P454 kayıtlarını karşılaştırır. Deneyi tekrarlamaz."""
import csv
import json
if __package__:
    from .hazirla import HERE, ROOT, PREV, RUN, PIN, A1, digest, lines, read, require
else:
    from hazirla import HERE, ROOT, PREV, RUN, PIN, A1, digest, lines, read, require


def audit(out):
    rc=read(out/"receipt.json")
    prep=read(HERE/"preparation.json")
    require(rc["phase"]==prep["phase"]=="P454" and rc["preparation"]==digest(HERE/"preparation.json")
            and rc["source_run"]==prep["source_run"]==RUN.name and rc["a1_contract_id"]==A1
            and digest(PREV/"kosu_inceleme_makbuzu.json")==PIN and rc["agent_draft"] and
            not any(rc[k] for k in ("training_applied","calibration_applied","production_changed",
                                    "sealed_test_used","applied")),"Makbuz")
    require(set(rc["outputs"])=={"izler.jsonl","inceleme.tsv","karsilastirma.json","kontroller.json","result.json","SONUC.md"},
            "Çıktı kümesi")
    for folder,items in ((ROOT,prep["sources"]),(ROOT,prep["package"]),(out,rc["outputs"])):
        for name,h in items.items():
            require(digest(folder/name)==h,name)
    result=read(out/"result.json")
    totals=result["totals"]
    rows=result["rows"]
    require(len(set(result["checks"]))==rc["checks"]==len(result["checks"]) and rc["checks"]>0
            and totals==rc["split_counts"] and len(rows)==37 and not result["applied"],"Sayaçlar")
    from collections import Counter
    data=read(HERE/"girdiler.json")
    goal=read(HERE/"hedefler.json")
    notes=read(out/"karsilastirma.json")
    controls=read(out/"kontroller.json")
    require(controls==result["controls"] and notes==result["comparison"] and
            controls["checks"]==result["checks"] and not controls["included_in_main"]
            and not any(result[k] for k in ("independent_evaluation","production_changed",
                "training_applied","calibration_applied","sealed_test_used")),"Gruplar")
    stages=("p453","sinir","eylem","virgul","tekrar","basvuru")
    records=list(lines(RUN/"izler.jsonl"))
    prior={v["position"]:v for rec in records for v in rec["traces"]}
    units={u["address"]:u for rec in records for u in rec["units"]}
    values=list(lines(out/"izler.jsonl"))
    tr={t["position"]:t for t in values}
    require(len(tr)==len(values)==totals["traces"]==1220 and tr.keys()==prior.keys(),"P453 izleri")
    for pos,t in tr.items():
        before=prior[pos]
        sid=pos.split("/")[0]
        require(not t["applied"] and t["kept"]==before["kept"]==units[pos]["keys"] and
                t["previous"]==before["span"] and t["modes"]["p453"]==before["modes"]["baglam"]
                and set(stages)==t["modes"].keys(),pos)
        if t["span"]!=before["span"]:
            require("sinir" in t["proof"] and t["span"][0] in before["starts"]
                    and t["span"][1]==before["span"][1],pos)
        for mode,keys in t["modes"].items():
            require(keys in (before["modes"]["baglam"],before["modes"]["ad"]) and set(keys)<=set(t["kept"]),pos)
        for kind,e in t["proof"].items():
            if "address" in e:
                require(e["address"].split("/")[0]==sid and e["key"] in units[e["address"]]["keys"],pos)
            witnesses=e.get("witnesses",[])
            sentences=set()
            for k in witnesses:
                line=data[k.split("/")[0]].translate(str.maketrans("Iİ","ıi")).lower()
                require(prior[k]["modes"]["baglam"] and line not in sentences and
                        line!=data[sid].translate(str.maketrans("Iİ","ıi")).lower(),pos)
                sentences.add(line)
            require(len(sentences)>={"sinir":2,"tekrar":2,"virgul":1,"basvuru":2}.get(kind,0),pos)
    main=goal["items"]
    side=goal["controls"]
    require(len(main)==totals["main"]==37 and main.keys()=={r["position"] for r in rows}
            and len(side)==len(controls["rows"])==totals["controls"]==49 and main.keys().isdisjoint(side)
            and side.keys()=={r["position"] for r in controls["rows"]}
            and controls["counts"]==Counter(q["status"] for q in side.values())=={"empty":47,"root_gap":2},
            "37 + 49")
    for r in controls["rows"]:
        pos=r["position"]
        t=tr[pos]
        require(r["unchanged"]==(t["span"]==prior[pos]["span"] and
                all(v==prior[pos]["modes"]["baglam"] for v in t["modes"].values()))
                and not r["source_present"] and side[pos]["source"] not in t["kept"],pos)
    require(totals["stable_controls"]==sum(r["unchanged"] for r in controls["rows"]) and
            controls["extra"].keys()==goal["extra"].keys() and len(controls["extra"])==2,"Kontrol izleri")
    for pos,r in controls["extra"].items():
        require(r["source_retained"]==(goal["extra"][pos]["source"] in tr[pos]["kept"]) and
                r["unchanged"]==(tr[pos]["span"]==prior[pos]["span"] and all(v==prior[pos]["modes"]["baglam"]
                                  for v in tr[pos]["modes"].values())),pos)
    single={}
    for r in rows:
        pos=r["position"]
        q=main[pos]
        t=tr[pos]
        single.setdefault((q["signature"],q["start"]),r)
        require(q["source"] in t["kept"] and r["source_kept"] and not r["applied"]
                and r["proof"]==t["proof"] and r["proposed"]==data[q["sid"]][slice(*t["span"])],pos)
        for mode in stages:
            keys=t["modes"][mode]
            span=t["previous"] if mode=="p453" else t["span"]
            hit=q["source"] in keys
            verdict="ertele" if not keys else "yol_farki" if not hit else "uyum" if q["span"]==span else "sinir_farki"
            require(r["scores"][mode]==dict(n=len(keys),source=hit,verdict=verdict,
                                             unique=verdict=="uyum" and len(keys)==1),pos)
    require(len(single)==totals["main_unique"]==36 and totals["stages"]==notes["modes"]
            and totals["primary"]=="tekrar","Özet")
    for batch,section in ((rows,"modes"),(list(single.values()),"deduplicated")):
        for mode in stages:
            d=notes[section][mode]
            vals=[r["scores"][mode] for r in batch]
            require(len(vals)==d["total"] and Counter(v["verdict"] for v in vals)==d["verdicts"]
                    and d["unique"]==sum(v["unique"] for v in vals) and d["source"]==sum(v["source"] for v in vals)
                    and d["multiple"]==sum(v["n"]>1 and v["verdict"]=="uyum" for v in vals),mode)
    def hits(m,one=False):
        return {r["position"] for r in rows if r["scores"][m]["verdict"]=="uyum"
                and (not one or r["scores"][m]["unique"])}
    baseline=goal["baseline"]
    success=hits("tekrar")
    require(hits("p453")==set(baseline["keep_matches"]) and hits("p453",True)==set(baseline["keep_unique"])
            and totals["preserved"]==len(hits("p453")&success)
            and totals["single_kept"]==len(hits("p453",True)&hits("tekrar",True))
            and totals["recovered"]==len(set(baseline["deferred"])&success)
            and totals["fixed"]==len(set(baseline["boundary"])&success)
            and set(notes["reference_only"])==hits("basvuru")-success,"Karşılaştırma")
    for a,b in zip(stages,stages[1:]):
        require(notes["changes"][b]==dict(gained=sorted(hits(b)-hits(a)),lost=sorted(hits(a)-hits(b)),
                                           lost_unique=sorted(hits(a,True)-hits(b,True))),b)
    with (out/"inceleme.tsv").open(encoding="utf-8-sig",newline="") as stream:
        table=list(csv.reader(stream,delimiter="\t"))
    require(len(table)==87 and all(len(r)==15 for r in table) and
            [r[1] for r in table[1:]]==[r["position"] for r in rows+controls["rows"]]
            and all(not any(r[6:12]) for r in table[38:]),"TSV")
    print("P454 makbuzu, 37 ana konum, 49 kontrol ve iki ek kayıt doğrulandı.")


if __name__=="__main__":
    out=(HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    audit(out)
