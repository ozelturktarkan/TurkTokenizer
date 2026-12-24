"""Yalnız tamamlanmış P446 kayıtlarını karşılaştırır. Deneyi tekrarlamaz."""
import csv
import json
if __package__:
    from .hazirla import HERE, ROOT, PREV, RUN, PIN, A1, digest, lines, read, require
else:
    from hazirla import HERE, ROOT, PREV, RUN, PIN, A1, digest, lines, read, require


def audit(out):
    rc=read(out/"receipt.json")
    prep=read(HERE/"preparation.json")
    require(rc["phase"]==prep["phase"]=="P446" and rc["preparation"]==digest(HERE/"preparation.json")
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
            and totals==rc["split_counts"] and totals["all"]==len(rows)==36,"Sayaçlar")
    notes=read(HERE/"beklentiler.json")["items"]
    data=read(HERE/"girdiler.json")
    comp=read(out/"karsilastirma.json")
    require(all(result[k]==comp[k] for k in ("rows","replay","extras")) and not comp["applied"]
            and {r["id"] for r in rows}==set(notes) and len(result["replay"])==4,"Kapsam")
    modes=("noun","action","joint","context")
    with (out/"inceleme.tsv").open(encoding="utf-8-sig",newline="") as f:
        tab=list(csv.reader(f,delimiter="\t"))
    require(len(tab)==145 and all(len(v)==18 for v in tab),"36 × 4")
    index={(r[0],r[7]):r for r in tab[1:]}
    require(len(index)==144,"Tekil tablo")
    records=list(lines(out/"izler.jsonl"))
    require(len(records)==33 and {r["sid"] for r in records}==set(data["previous"]),"Ana cümleler")
    traces={}
    for x in records:
        sid=x["sid"]
        inputs=data["sentences"][sid]
        require([p["sid"] for p in x["previous"]]==data["previous"][sid],sid)
        for i,(a,b) in enumerate(zip(inputs,x["units"],strict=True)):
            require(a["raw"]==b["raw"] and a["state"]==b["state"] and b["address"]==f"{sid}/{i}"
                    and len(set(b["keys"]))==len(b["keys"])==(a["count"] or 0),sid)
        for t in x["traces"]:
            i=t["index"]
            a=x["units"][i]
            require(a["address"] not in traces and set(t["modes"])==set(modes),sid)
            traces[a["address"]]=t
            for m,s in t["modes"].items():
                require(not s["applied"] and set(s["compatible"])<=set(s["kept"])<=set(a["keys"])
                        and set(s["branches"])<={"K15.2","K15.3"},sid)
                if s["linked"] is None:
                    require(not s["compatible"] and set(s["kept"])==set(a["keys"]),sid)
                    continue
                p,j=s["linked"].split("/")
                require(s["head"]==s["linked"] and s["compatible"] and s["linked"]!=a["address"]
                        and (p==sid or m=="context" and p in data["previous"][sid] and
                             s["reason"]=="prior_series" and t["modes"]["joint"]["linked"] is None)
                        and data["sentences"][p][int(j)]["count"],sid)
                for k in s["compatible"]:
                    _,_,events,end=json.loads(k)
                    tags={v[0] for v in events}
                    if s["kind"]=="action":
                        require(s["branches"]==["K15.2"] and end=="ADV" and "DERIV_MANNER_CA" in tags,sid)
                    else:
                        require(s["branches"]==["K15.3"] and end=="ADJ" and
                                bool(tags & {"DERIV_SIMILAR_CA","CONV_CASINA"}),sid)
    for r in rows:
        code=r["id"]
        q=notes[code]
        t=traces.get(q["position"])
        require(q==r["question"] and r["detected"]==bool(t) and not r["applied"],code)
        for m in modes:
            s=r["modes"][m]
            v=index[code,m]
            require(v[1]==q["position"] and v[9]==(s["linked"] or "") and int(v[15])==len(s["kept"])
                    and s["retained"]==(q["expected"] in s["kept"])
                    and s["source_kept"]==(q["source"] in s["kept"]),code)
            if t:
                require(all(s[k]==t["modes"][m][k] for k in ("linked","branches","compatible","kept")),code)
            wanted={"local":"action","previous":"action","noun":"noun"}.get(q["task"])
            require(s["correct"]==bool(wanted and s["kind"]==wanted and s["linked"]==q["anchor"]
                                       and q["expected"] in s["compatible"]),code)
    for group,n in {**prep["inventory"]["tasks"],"all":36}.items():
        sample=[r for r in rows if group=="all" or r["question"]["task"]==group]
        for m in modes:
            s=totals["modes"][m] if group=="all" else totals["groups"][group][m]
            batch=[r["modes"][m] for r in sample]
            require(s["n"]==len(sample)==n and s["correct"]==sum(v["correct"] for v in batch)
                    and s["retained"]==sum(v["retained"] for v in batch)
                    and s["source_kept"]==sum(v["source_kept"] for v in batch)
                    and s["positive"]==s["correct"]+s["wrong"]+s["no_link"],group)
    ctl=read(out/"kontroller.json")
    old=read(RUN/"kontroller.json")
    expected={(v["code"],tuple(v["pair"])) for v in old["rows"]}
    found={(v["code"],tuple(v["pair"])) for v in ctl["rows"]}
    require(expected==found and len(ctl["rows"])==len(found)==6 and not ctl["include_in_main"]
            and ctl["source_run"]==RUN.name and not ctl["applied"] and
            totals["controls"]==dict(n=6,kept=sum(r["kept"] for r in ctl["rows"])),"Ayrı kontroller")
    print("P446 makbuzu, 36 konum, 144 satır ve altı ayrı çift doğrulandı.")


if __name__=="__main__":
    out=(HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    audit(out)
