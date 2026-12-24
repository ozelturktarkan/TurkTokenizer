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
    require(rc["phase"]==prep["phase"]=="P445" and rc["preparation"]==digest(HERE/"preparation.json")
            and rc["source_run"]==prep["source_run"]==RUN.name and rc["a1_contract_id"]==A1
            and digest(PREV/"kosu_inceleme_makbuzu.json")==PIN and rc["agent_draft"] and
            not any(rc[k] for k in ("training_applied","calibration_applied","production_changed",
                                    "sealed_test_used","applied")),"Makbuz")
    require(set(rc["outputs"])=={"izler.jsonl","inceleme.tsv","karsilastirma.json","kontroller.json","result.json","SONUC.md"},
            "Çıktılar")
    for folder,items in ((ROOT,prep["sources"]),(ROOT,prep["package"]),(out,rc["outputs"])):
        for name,h in items.items():
            require(digest(folder/name)==h,name)
    result=read(out/"result.json")
    totals=result["totals"]
    rows=result["rows"]
    require(len(set(result["checks"]))==rc["checks"]==len(result["checks"]) and rc["checks"]>0
            and totals==rc["split_counts"] and totals["all"]==len(rows)==16,"Sayaçlar")
    notes=read(HERE/"beklentiler.json")["items"]
    comparison=read(out/"karsilastirma.json")
    require(rows==comparison["rows"] and not comparison["applied"] and {r["id"] for r in rows}==set(notes),
            "Kapsam")
    modes=("near","phrase","strict","joint")
    with (out/"inceleme.tsv").open(encoding="utf-8-sig",newline="") as f:
        tab=list(csv.reader(f,delimiter="\t"))
    require(len(tab)==65 and all(len(v)==18 for v in tab),"16 × 4")
    index={(r[0],r[7]):r for r in tab[1:]}
    require(len(index)==64,"Tekil kayıt")
    for inp,x,r in zip(read(HERE/"girdiler.json"),lines(out/"izler.jsonl"),rows,strict=True):
        code=r["id"]
        units=x["units"]
        q=notes[code]
        require(inp["id"]==x["id"]==code and q==r["question"] and r["words"]==[u["raw"] for u in units]
                and not r["applied"],code)
        for a,b in zip(inp["tokens"],units,strict=True):
            require(a["raw"]==b["raw"] and a["state"]==b["state"]
                    and len(b["keys"])==(a["count"] or 0),code)
        entries={v["index"]:v for v in x["traces"]}
        require(len(entries)==len(x["traces"]) and (q["pos"] in entries)==r["detected"],code)
        for i,v in entries.items():
            keys=set(units[i]["keys"])
            require(not v["applied"] and v["modes"]["strict"]["head"]==v["modes"]["joint"]["head"],code)
            for m,b in v["modes"].items():
                j=b["linked"]
                require(set(b["compatible"])<=set(b["kept"])<=keys and (j is None or
                        i<j<len(units) and units[j]["keys"] and j==b["head"]),code)
                for k in b["compatible"]:
                    _,_,events,end=json.loads(k)
                    tags={a for a,to in events}
                    require(end=="ADJ" and all(
                        ("PART_FUT" in tags if branch=="K16.2" else
                         branch=="K15.3" and bool(tags & {"CONV_CASINA","DERIV_SIMILAR_CA"}))
                        for branch in b["branches"]),"Dal ve tür")
        for m in modes:
            s=r["modes"][m]
            if r["detected"]:
                t=entries[q["pos"]]["modes"][m]
                require(all(s[k]==t[k] for k in ("linked","head","branches","compatible","kept")),code)
            ok=(q["head"] is not None and s["linked"]==q["head"] and q["expected"] in s["compatible"])
            require(ok==s["expected_link"] and s["lost"]==(r["available"] and q["expected"] not in s["kept"])
                    and int(index[code,m][11])==int(ok) and int(index[code,m][14])==len(s["kept"]),code)
    for group,n in (("train",10),("design",6)):
        batch=[r for r in rows if r["question"]["group"]==group]
        require(len(batch)==n,group)
        for m in modes:
            s=totals["groups"][group][m]
            data=[r["modes"][m] for r in batch]
            require(s["n"]==n and s["correct"]==sum(v["expected_link"] for v in data)
                    and s["lost"]==sum(v["lost"] for v in data)
                    and s["false_link"]==sum(r["question"]["head"] is None and r["modes"][m]["linked"] is not None
                                             for r in batch)
                    and s["source_kept"]==sum(v["source_kept"] is True for v in data)
                    and all(s["branches"][b]==sum(b in v["branches"] for v in data)
                            for b in ("K15.3","K16.2")),group)
    ctl=read(out/"kontroller.json")
    old=read(PREV/"kosu_incelemesi.json")
    expected={(v["code"],tuple(v["pair"])) for v in old["tracked"] if v["active"]}
    found={(v["code"],tuple(v["pair"])) for v in ctl["rows"]}
    require(expected==found and len(ctl["rows"])==len(found)==6 and not ctl["include_in_main"]
            and ctl["source_run"]==RUN.name and not ctl["applied"] and
            not {code for code,pair in found}&set(notes) and
            totals["controls"]==dict(n=6,kept=sum(r["kept"] for r in ctl["rows"])),"Ayrı kontroller")
    print("P445 makbuzu, 16 ana örnek, 64 satır ve altı ayrı çift doğrulandı.")


if __name__=="__main__":
    out=(HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    audit(out)
