"""Yalnız tamamlanmış P450 kayıtlarını karşılaştırır. Deneyi tekrarlamaz."""
import csv
import json
if __package__:
    from .hazirla import HERE, ROOT, PREV, RUN, PIN, A1, digest, lines, read, require
else:
    from hazirla import HERE, ROOT, PREV, RUN, PIN, A1, digest, lines, read, require


def audit(out):
    rc=read(out/"receipt.json")
    prep=read(HERE/"preparation.json")
    require(rc["phase"]==prep["phase"]=="P450" and rc["preparation"]==digest(HERE/"preparation.json")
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
            and totals==rc["split_counts"] and len(rows)==24 and not result["applied"],"Sayaçlar")
    goal=read(HERE/"hedefler.json")
    inputs=read(HERE/"girdiler.json")
    comp=read(out/"karsilastirma.json")
    ctl=read(out/"kontroller.json")
    require(comp["rows"]==rows and not comp["applied"] and comp["extra"]==result["extra"] and
            ctl["design"]==result["design"] and not ctl["applied"] and not ctl["include_design_in_main"]
            and ctl["overlap"]==result["overlap"],"Karşılaştırmalar")
    modes=("near","finite","clause","joint")
    with (out/"inceleme.tsv").open(encoding="utf-8-sig",newline="") as f:
        tab=list(csv.reader(f,delimiter="\t"))
    require(len(tab)==97 and all(len(r)==20 for r in tab),"24 × 4")
    index={(r[0],r[4]):r for r in tab[1:]}
    records=list(lines(out/"izler.jsonl"))
    require(len(index)==96 and len(records)==len(inputs)==38 and {x["code"] for x in records}==set(inputs)
            and {r["code"] for r in rows}==set(goal["items"]) and len(ctl["design"])==14
            and {r["code"] for r in ctl["design"]}==set(goal["controls"]),"Metinler")
    units={}
    traces={}
    for x in records:
        c=x["code"]
        seq=x["units"]
        units[c]={v["start"]:v for v in seq}
        require(len(units[c])==len(seq) and all(inputs[c][u["start"]:u["end"]]==u["raw"] for u in seq),c)
        for t in x["traces"]:
            k=t["index"]
            u=seq[k]
            require((c,t["start"]) not in traces and t["start"]==u["start"] and set(t["modes"])==set(modes),c)
            traces[c,t["start"]]=t
            for m,b in t["modes"].items():
                w=b["witness"]
                require(not b["applied"] and b["branches"]==(["K13.6"] if w else []) and
                        b["kept"]==(b["compatible"] or u["keys"]),c)
                if not w:
                    require(not b["compatible"],c)
                    continue
                h=seq[w["index"]]
                require(k<w["index"] and t["valid"] and u["complete"] and h["complete"] and
                        u["group"]==h["group"] and h["start"]==w["start"] and h["raw"]==w["raw"] and
                        w["keys"] and set(w["keys"])<=set(h["keys"]) and
                        (t["stop"] is None or w["index"]<t["stop"]),c)
                for j in range(k+1,w["index"]+1):
                    require(seq[j]["group"]==u["group"] and seq[j]["raw"] not in (".","!","?",":",";","…")
                            and not inputs[c][seq[j-1]["end"]:seq[j]["start"]].strip(" \t"),c)
                keys=[z for z in u["keys"] if json.loads(z)[2][-1:]==[["CONV_MAKSIZIN","ADV"]]]
                require(keys and keys==b["compatible"],c)
    for row in rows:
        c=row["code"]
        q=goal["items"][c]
        t=traces.get((c,q["start"]))
        unit=units[c].get(q["start"])
        pool=unit["keys"] if unit and unit["complete"] and unit["raw"]==q["raw"] else []
        require(row["question"]==q and not row["applied"] and
                row["archive_same"]==(pool==q["archived_keys"]) and
                row["original_present"]==(q["original"] in pool) and
                row["technical_present"]==(q["preserving"] in pool),c)
        for m in modes:
            b=row["modes"][m]
            w=b["witness"]
            line=index[c,m]
            require(line[2]==q["position"] and line[7]==(w["raw"] if w else "") and line[11]==str(b["joint"])
                    and line[-1]==inputs[c],c)
            if t:
                require(all(b[k]==t["modes"][m][k] for k in ("witness","kept","compatible")),c)
            else:
                require(not w and not b["link"],c)
            match=bool(w and w["start"]==q["head_start"] and w["raw"]==q["head"])
            support=bool(match and q["head_key"] in w["keys"])
            require(b["address"]==match and b["head_supported"]==support and b["link"]==bool(w)
                    and b["joint"]==(support and q["preserving"] in b["compatible"]) and
                    b["lost"]==[v for v in q["converbs"] if v in pool and v not in b["kept"]] and
                    b["preferred"]==(None if q["voice_gap"] else q["preferred"] in b["compatible"]),c)
    for row in ctl["design"]:
        c=row["code"]
        q=goal["controls"][c]
        require(row["question"]==q,c)
        trace=traces.get((c,q["start"]))
        for m in modes:
            b=row["modes"][m]
            w=trace["modes"][m]["witness"] if trace else None
            if q["other_suffix"]:
                ok=not any(code==c for code,_ in traces)
            elif q["head"] is None:
                ok=bool(trace and trace["valid"] and not w)
            else:
                ok=bool(w and (w["raw"],w["start"])==(q["head"],q["head_start"]))
            require(b["witness"]==w and b["match"]==(row["available"] and ok),c)
    shared=next(r for r in rows if r["question"]["shared"])
    require(ctl["overlap"]["code"]==shared["code"] and ctl["overlap"]["prior"]==goal["shared_witness"],"S15")
    groups={"all":rows,"inner0":[r for r in rows if not r["question"]["inner"]],
            "inner1":[r for r in rows if r["question"]["inner"]],
            "finite":[r for r in rows if r["question"]["finite"]],
            "nonfinite":[r for r in rows if not r["question"]["finite"]],
            "other_texts":[r for r in rows if not r["question"]["shared"]]}
    require([len(v) for v in groups.values()]==[24,22,2,16,8,23],"Gruplar")
    for m in modes:
        require(totals["controls"][m]["matched"]==sum(v["modes"][m]["match"] for v in ctl["design"]),m)
        for label,batch in groups.items():
            counts=totals["groups"][label][m]
            require(counts["n"]==len(batch) and counts["failed"]==
                    [r["code"] for r in batch if not r["modes"][m]["joint"]],label)
            for field in ("link","address","head_supported","joint","wrong","technical","all_converbs",
                          "preferred","unique_preferred","unique"):
                require(counts[field]==sum(r["modes"][m][field] is True for r in batch),field)
    print("P450 makbuzu, 24 konum, 96 karşılaştırma ve 14 ayrı tasarım doğrulandı.")


if __name__=="__main__":
    out=(HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    audit(out)
