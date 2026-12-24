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
    require(rc["phase"]==prep["phase"]=="P443" and rc["preparation"]==digest(HERE/"preparation.json")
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
            and totals==rc["split_counts"] and totals["all"]==len(rows)==17,"Sayaçlar")
    cards=read(HERE/"beklentiler.json")["items"]
    comparison=read(out/"karsilastirma.json")
    require(rows==comparison["rows"] and not comparison["applied"]
            and {r["id"] for r in rows}==set(cards),"Karşılaştırma")
    modes=("direct","plain","emphasis","full")
    with (out/"inceleme.tsv").open("r",encoding="utf-8-sig",newline="") as f:
        table=list(csv.reader(f,delimiter="\t"))
    require(len(table)==69 and all(len(a)==14 for a in table),"17 × 4")
    index={(a[0],a[3]):a for a in table[1:]}
    for r,inp,x in zip(rows,read(HERE/"girdiler.json"),lines(out/"izler.jsonl"),strict=True):
        code=r["id"]
        spec=cards[code]
        tr=x["trace"]
        require(x["id"]==inp["id"]==code and x["words"]==r["words"]==inp["words"]
                and spec==r["spec"] and not r["applied"] and not tr["applied"],code)
        keys=[set(u["keys"]) for u in x["units"]]
        if inp["saved"] is not None:
            require([u["keys"] for u in x["units"]]==inp["saved"],code)
        require(r["ready"]==(tr["status"]=="observed"),code)
        if r["ready"]:
            require(x["aligned"] and all(keys) and all(u["complete"] for u in x["units"]),code)
        previous=set()
        for m in modes:
            triples=tr["modes"][m]
            pairs=set(map(tuple,triples))
            require(previous<=pairs and len(pairs)==len(triples),"Kapsam zinciri")
            previous=pairs
            for j,l,h in triples:
                require(0<j<len(keys) and l in keys[0] and h in keys[j] and
                        json.loads(l)[1]=="PRON" and
                        tr["owners"][l] in [a for a,_ in json.loads(h)[2]],"Anahtar izi")
            positions=sorted({j for j,l,h in triples})
            s=r["modes"][m]
            target=spec["target"]
            require(positions==s["positions"] and len(triples)==s["pairs"] and
                    (target in positions)==s["target_found"] and
                    (positions==[target])==s["only_target"] and
                    (not s["target_path"] or s["target_found"] and r["available"]),code)
            if spec["target_source"] is not None:
                require(s["target_source_kept"]==([target,*spec["target_source"]] in triples),code)
            risk=spec["group"] in ("natural","risk")
            require(s["held_rivals"]==(2 if risk and len(positions)==1 else 0)
                    and s["held_rivals"]+s["active_rivals"]==(2 if risk else 0),code)
            cells=index[code,m]
            require(int(cells[7])==len(triples) and int(cells[8])==int(s["target_path"])
                    and int(cells[11])==s["active_rivals"] and cells[12]==s["state"],code)
    for m in modes:
        for g,n in dict(natural=3,risk=3,control=5,adjacent=1,gap=5).items():
            data=[r for r in rows if r["spec"]["group"]==g]
            group=totals["modes"][m][g]
            require(group["n"]==len(data)==n,g)
            for name,field in (("found","target_found"),("only","only_target"),("paths","target_path"),
                               ("source","target_source_kept"),("active","active_rivals"),("held","held_rivals"),
                               ("same","exact_prior"),("no_match","no_match")):
                require(group[name]==sum(r["modes"][m][field] or 0 for r in data),(g,name))
    print("P443 makbuzu, 17 örnek, dört koşul ve 68 tablo satırı doğrulandı.")


if __name__=="__main__":
    out=(HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    audit(out)
