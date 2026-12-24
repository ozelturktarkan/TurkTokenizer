"""Yalnız tamamlanmış P449 kayıtlarını karşılaştırır. Deneyi tekrarlamaz."""
import csv
import json
if __package__:
    from .hazirla import HERE, ROOT, PREV, RUN, PIN, A1, digest, lines, read, require
else:
    from hazirla import HERE, ROOT, PREV, RUN, PIN, A1, digest, lines, read, require


def audit(out):
    rc=read(out/"receipt.json")
    prep=read(HERE/"preparation.json")
    require(rc["phase"]==prep["phase"]=="P449" and rc["preparation"]==digest(HERE/"preparation.json")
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
            and totals==rc["split_counts"] and len(rows)==44 and not result["applied"],"Sayaçlar")
    notes=read(PREV/"beklentiler.json")["items"]
    inputs=read(HERE/"girdiler.json")
    bank=read(HERE/"havuz.json")
    neg=read(PREV/"ayri_kontrol.json")["items"]
    targets=read(HERE/"hedefler.json")
    prior={r["id"]:r for r in read(RUN/"result.json")["rows"]}
    comp=read(out/"karsilastirma.json")
    require(comp["rows"]==rows and not comp["applied"] and {r["id"] for r in rows}==set(notes),"Sonuç")
    modes=("base","local","list","joint")
    with (out/"inceleme.tsv").open(encoding="utf-8-sig",newline="") as f:
        tab=list(csv.reader(f,delimiter="\t"))
    require(len(tab)==177 and all(len(r)==21 for r in tab),"44 × 4")
    index={(r[0],r[6]):r for r in tab[1:]}
    require(len(index)==176,"Tekil tablo")
    records=list(lines(out/"izler.jsonl"))
    require(len(records)==len(inputs)==64 and {x["code"] for x in records}==set(inputs)
            and set(inputs)==set(notes)|set(neg)|set(targets["design"]),"Kayıtlar")
    old={v["code"]:v["units"] for v in lines(RUN/"izler.jsonl")}
    traces={}
    units={}
    for x in records:
        code=x["code"]
        text=inputs[code]
        seq=x["units"]
        units[code]={u["start"]:u for u in seq}
        require(len(seq)==len(units[code]) and all(text[v["start"]:v["end"]]==v["raw"] for v in seq),code)
        if code in old:
            require(seq==[dict(u,address=f"P449/{code}/{u['start']}") for u in old[code]],code)
        for u in seq:
            if u["origin"] is not None:
                require(bank[u["raw"]]=={k:u[k] for k in ("keys","complete","origin")},code)
        for t in x["traces"]:
            i=t["index"]
            l,r=seq[i:i+2]
            gap=text[l["end"]:r["start"]]
            ident=(code,l["start"],r["start"])
            require(ident not in traces and t["starts"]==list(ident[1:]) and not t["applied"]
                    and gap and all(ch in " \t" for ch in gap) and l["kind"]==r["kind"]=="WORD"
                    and l["group"]==r["group"] and r["index"]==l["index"]+1 and l["complete"] and r["complete"],code)
            traces[ident]=t
            require(t["paths"] and len(t["paths"])==len(set(map(tuple,t["paths"]))) and set(t["modes"])==set(modes),code)
            for left,right in t["paths"]:
                stem,root,chain,end=json.loads(left)
                require(left in l["keys"] and right in r["keys"] and root==end=="VERB"
                        and chain[-2:]==[["TAM_AOR","-"],["AGR_3_SING","-"]]
                        and all(tag!="POLARITY_NEG" for tag,_ in chain)
                        and json.loads(right)==[stem,root,chain[:-2]+[["POLARITY_NEG","-"]]+chain[-2:],end],code)
            for m,b in t["modes"].items():
                time=b["role"]=="zaman"
                require(not b["applied"] and b["branches"]==(["K11.1","K11.2"] if time else [])
                        and b["accepted"]==(t["paths"] if time else []),code)
                for j,u in enumerate((l,r)):
                    keys=sorted({p[j] for p in b["accepted"]}) if time else u["keys"]
                    require(b["kept"][j]==keys,code)
                w=b["witness"]
                require(bool(w)==time,code)
                if w:
                    u=seq[w["index"]]
                    require(w["index"]>i+1 and w["start"]==u["start"] and w["raw"]==u["raw"]
                            and w["keys"] and u["complete"] and set(w["keys"])<=set(u["keys"])
                            and u["group"]==r["group"],code)
                    for key in w["keys"]:
                        _,root,path,end=json.loads(key)
                        tags=[tag for tag,_ in path]
                        if w["kind"]=="bulunma":
                            require(m=="joint" and root in ("NOUN","PROPN") and end in ("NOUN","PROPN")
                                    and tags[-1]=="CASE_LOC" and t["locative"]==w["index"],code)
                        else:
                            require(end=="VERB" and any(v.startswith("TAM_") for v in tags)
                                    and any(v.startswith("AGR_") for v in tags),code)
                    if w["kind"]=="sıralama":
                        require(m in ("list","joint") and t["enumeration"]["head"]==w["index"]
                                and seq[t["stop"]]["raw"]==";" and len(t["enumeration"]["clauses"])>=2,code)
                    else:
                        require(t["stop"] is None or w["index"]<t["stop"],code)
                    if w["alternative"] is not None:
                        require(w["alternative"] in t["candidates"] and w["alternative"]<w["index"],code)
        if code in old:
            require(len(x["traces"])==int(code in notes),code)
    for v in rows:
        code=v["id"]
        q=notes[code]
        t=traces[code,q["start"],q["second"]]
        base=v["modes"]["base"]
        require(v["question"]==q and not v["applied"] and v["paths"]==t["paths"]
                and v["anchor"]==targets["anchors"].get(code) and
                all(base[k]==value for k,value in prior[code]["modes"]["joint"].items()),code)
        for m in modes:
            b=v["modes"][m]
            row=index[code,m]
            w=b["witness"]
            require(row[1]==q["split"] and row[3]==q["position"] and row[7]==b["role"]
                    and row[9]==(w["raw"] if w else "") and row[14]==str(b["pair_match"])
                    and row[-1]==inputs[code],code)
            require(all(b[k]==t["modes"][m][k] for k in ("role","branches","accepted","kept","witness")),code)
            require(b["pair_match"]==([q["expected_left"],q["expected_right"]] in b["accepted"])
                    and b["wrong_time"]==(q["usage"]!="zaman" and bool(b["accepted"]))
                    and b["preserved"]==all(base[k]==b[k] for k in ("role","branches","accepted","kept")),code)
            ref=targets["gold"].get(code,{}).get(str(w["start"])) if w else None
            proof=None
            if ref and ref["raw"]==w["raw"] and ref["gold_key"]:
                proof=dict(address=ref["address"],key=ref["gold_key"],match=ref["gold_key"] in w["keys"])
            require(b["source_predicate"]==proof,code)
            if v["anchor"]:
                ok=bool(w and b["pair_match"] and w["start"]==v["anchor"]["start"] and proof and proof["match"])
                require(ok==b["target_match"],code)
    ctl=read(out/"kontroller.json")
    require(not ctl["include_in_main"] and not ctl["applied"] and len(ctl["income"])==6
            and {v["code"] for v in ctl["income"]}==set(neg)
            and ctl["design"]==result["design"] and len(ctl["design"])==14
            and {v["code"] for v in ctl["design"]}==set(targets["design"]),"Ayrı kontroller")
    for row in ctl["income"]:
        c=row["code"]
        u=units[c][neg[c]["start"]]
        ok=u["complete"] and any(json.loads(k)==["gelir","NOUN",[],"NOUN"] for k in u["keys"])
        require(row["available"]==ok and all(b==dict(linked=False,kept=ok) for b in row["modes"].values()),c)
    for row in ctl["design"]:
        c=row["code"]
        q=targets["design"][c]
        ts=[v for (k,_,_),v in traces.items() if k==c]
        require(row["traces"]==len(ts) and row["question"]==q,c)
        for m in modes:
            d=ts[0]["modes"][m] if len(ts)==1 else None
            w=d["witness"] if d else None
            ok=bool(d and ((d["role"]=="defer" and q["start"] is None) or
                           (w and w["raw"]==q["target"] and w["start"]==q["start"])))
            require(row["modes"][m]==dict(witness=w,match=ok),c)
    for m in modes:
        for split,n in (("TRAIN",40),("CALIB",4)):
            batch=[v for v in rows if v["question"]["split"]==split]
            stats=totals["groups"][split][m]
            scores=[v["modes"][m] for v in batch]
            held=[v["id"] for v in batch if v["modes"]["base"]["pair_match"] and v["modes"][m]["preserved"]]
            require(stats["n"]==n==len(batch) and stats["matches"]==sum(b["pair_match"] for b in scores)
                    and stats["false_time"]==sum(b["wrong_time"] for b in scores)
                    and stats["unique"]==sum(b["unique"] for b in scores)
                    and stats["held"]==held and len(held)+len(stats["broken"])==stats["prior"]
                    and stats["source_kept"]==[sum(b["source_kept"][i] is True for b in scores) for i in (0,1)],split)
        check=totals["predicate"][m]
        require(check["target_matches"]==[v["id"] for v in rows if v["modes"][m]["target_match"]]
                and totals["controls"][m]["matched"]==sum(v["modes"][m]["match"] for v in ctl["design"])
                and totals["controls"][m]["kept"]==sum(v["modes"][m]["kept"] for v in ctl["income"]),"Ölçüm")
    print("P449 makbuzu, 176 karşılaştırma, altı gelir ve 14 tasarım doğrulandı.")


if __name__=="__main__":
    out=(HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    audit(out)
