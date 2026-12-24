"""Mevcut çıktıları denetle. Baş aramasını ve aday motorunu çalıştırmaz."""
import csv
import json
if __package__:
    from .hazirla import HERE,ROOT,PREV,RUN,PIN,A1,digest,lines,read,require
else:
    from hazirla import HERE,ROOT,PREV,RUN,PIN,A1,digest,lines,read,require


def audit(out):
    rc=read(out/"receipt.json")
    prep=read(HERE/"preparation.json")
    require(rc["phase"]==prep["phase"]=="P444" and rc["preparation"]==digest(HERE/"preparation.json")
            and rc["source_run"]==prep["source_run"]==RUN.name and rc["a1_contract_id"]==A1
            and digest(PREV/"kosu_inceleme_makbuzu.json")==PIN and rc["agent_draft"] and
            not any(rc[k] for k in ("training_applied","calibration_applied","production_changed",
                                    "sealed_test_used","applied")),"Makbuz")
    require(set(rc["outputs"])=={"izler.jsonl","inceleme.tsv","karsilastirma.json","result.json","SONUC.md"},
            "Çıktılar")
    for folder,items in ((ROOT,prep["sources"]),(ROOT,prep["package"]),(out,rc["outputs"])):
        for name,h in items.items():
            require(digest(folder/name)==h,name)
    result=read(out/"result.json")
    totals=result["totals"]
    rows=result["rows"]
    require(len(set(result["checks"]))==rc["checks"]==len(result["checks"]) and rc["checks"]>0
            and totals==rc["split_counts"] and totals["all"]==len(rows)==26 and totals["questions"]==33,"Sayaçlar")
    notes=read(HERE/"beklentiler.json")["items"]
    comp=read(out/"karsilastirma.json")
    require(comp["rows"]==rows and not comp["applied"] and {v["id"] for v in rows}==set(notes),"Satırlar")
    modes=("person","owner","scope","joint","context")
    with (out/"inceleme.tsv").open(encoding="utf-8-sig",newline="") as f:
        table=list(csv.reader(f,delimiter="\t"))
    require(len(table)==166 and all(len(v)==17 for v in table),"33 × 5")
    cells={(v[0],int(v[3]),v[5]):v for v in table[1:]}
    require(len(cells)==165,"Yinelenen soru")
    for r,inp,x in zip(rows,read(HERE/"girdiler.json"),lines(out/"izler.jsonl"),strict=True):
        code=r["id"]
        tr=x["trace"]
        require(code==inp["id"]==x["id"] and r["words"]==inp["words"]==x["words"] and
                not tr["applied"] and not r["applied"],code)
        units=x["units"]
        if inp["saved"] is not None:
            require(inp["saved"]==units,"Önceki adaylar")
        if tr["ready"]:
            require(x["aligned"] and all(u["complete"] and u["keys"] for u in units),"Adaylar")
        by={k:set(map(tuple,v)) for k,v in tr["modes"].items()}
        require(by["person"]>=by["scope"] and by["person"]>=by["owner"] and
                by["joint"]==by["scope"] & by["owner"] and by["context"]<=by["joint"],"Küme ilişkisi")
        require(by["person"]=={tuple(a["pair"]) for a in tr["evidence"]},code)
        for i,j,l,h in by["person"]:
            require(0<=i<j<len(units) and l in units[i]["keys"] and h in units[j]["keys"]
                    and json.loads(l)[2][-1][0]=="CASE_GEN" and
                    any(k.startswith("POSS_") for k,v in json.loads(h)[2]),"Yol üyeliği")
        for q,ref in zip(r["results"],notes[code]["questions"],strict=True):
            i,j=ref["owner"],ref["head"]
            require(q["query"]==ref and q["ready"]==tr["ready"],code)
            for m in modes:
                s=q["modes"][m]
                t=cells[code,i,m]
                require(all(tuple(p) in by[m] and p[0]==i for p in s["pairs"])
                        and s["heads"]==sorted({p[1] for p in s["pairs"]})
                        and s["extra"]==[v for v in s["heads"] if v!=j]
                        and int(t[8])==len(s["pairs"]) and int(t[9])==len(s["paths"])
                        and int(t[10])==len(s["extra"]),code)
                if "prior" in ref and m=="scope":
                    require(sorted(p[1:] for p in s["pairs"])==sorted(ref["prior"]),code)
        require([a["pair"][1:] for a in r["rivals"]]==notes[code]["open_pairs"],code)
        for a in r["rivals"]:
            require(a["active"]==[m for m in modes if tuple(a["pair"]) in by[m]],code)
        if code=="D6":
            for m in modes:
                a,b=[q["modes"][m]["paths"] for q in r["results"]]
                count=sum(p[3]==q[2] for p in a for q in b)
                require(r["chains"][m]==dict(consistent=count,mixed=len(a)*len(b)-count),m)
    questions=[q for r in rows for q in r["results"]]
    require(len(questions)==33 and sum(len(r["rivals"]) for r in rows)==8,"Soru ve rakip toplamı")
    for m in modes:
        z=totals["modes"][m]
        active=[q for q in questions if q["ready"]]
        require(z["ready"]==len(active) and z["target"]==sum(q["modes"][m]["hit"] for q in active)
                and z["exclusive"]==sum(bool(q["modes"][m]["paths"]) and q["modes"][m]["single"] for q in active)
                and z["extra"]==sum(bool(q["modes"][m]["extra"]) for q in active)
                and z["rivals"]==sum(m in a["active"] for r in rows for a in r["rivals"]),m)
    print("P444 makbuzu, 26 metin, 33 soru, 165 satır ve sekiz eski çift doğrulandı.")


if __name__=="__main__":
    out=(HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    audit(out)
