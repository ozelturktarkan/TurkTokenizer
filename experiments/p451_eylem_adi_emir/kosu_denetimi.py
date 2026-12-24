"""Yalnız tamamlanmış P451 kayıtlarını karşılaştırır. Deneyi tekrarlamaz."""
import csv
import json
if __package__:
    from .hazirla import HERE, ROOT, PREV, RUN, PIN, A1, digest, lines, read, require
else:
    from hazirla import HERE, ROOT, PREV, RUN, PIN, A1, digest, lines, read, require


def audit(out):
    rc=read(out/"receipt.json")
    prep=read(HERE/"preparation.json")
    require(rc["phase"]==prep["phase"]=="P451" and rc["preparation"]==digest(HERE/"preparation.json")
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
            and totals==rc["split_counts"] and len(rows)==33 and not result["applied"],"Sayaçlar")
    goal=read(HERE/"hedefler.json")
    inputs=read(HERE/"girdiler.json")
    comp=read(out/"karsilastirma.json")
    ctl=read(out/"kontroller.json")
    require(not comp["applied"] and comp["rows"]==rows and comp["extras"]==result["extras"]
            and not ctl["include_in_main"] and not ctl["applied"] and ctl["controls"]==result["controls"]
            and ctl["overlap"]==result["overlap"],"Sonuç eşliği")
    modes=("ending","local","parallel","joint")
    roles=("K08.1","K08.2","K08.3","K08.4")
    with (out/"inceleme.tsv").open(encoding="utf-8-sig",newline="") as stream:
        tab=list(csv.reader(stream,delimiter="\t"))
    require(len(tab)==133 and all(len(r)==21 for r in tab),"33 × 4")
    index={(r[0],r[3]):r for r in tab[1:]}
    records=list(lines(out/"izler.jsonl"))
    xs={x["code"]:x for x in records}
    require(len(index)==132 and len(records)==len(xs)==len(inputs)==59 and set(xs)==set(inputs)
            and {r["code"] for r in rows}==set(goal["items"]) and len(ctl["controls"])==16
            and {r["code"] for r in ctl["controls"]}==set(goal["controls"]),"Kayıtlar")
    units={}
    traces={}
    for c,x in xs.items():
        text=inputs[c]["text"]
        seq=x["units"]
        units[c]={v["start"]:v for v in seq}
        require(len(seq)==len(units[c]) and all(text[v["start"]:v["end"]]==v["raw"] for v in seq),c)
        for t in x["traces"]:
            i=t["index"]
            u=seq[i]
            require((c,t["start"]) not in traces and t["start"]==u["start"] and u["complete"]
                    and u["kind"]=="WORD" and set(t["modes"])==set(modes),c)
            traces[c,t["start"]]=t
            for m,v in t["modes"].items():
                role=v["role"]
                require(not v["applied"] and role in (*roles,"object","defer") and
                        v["branches"]==([role] if role in roles else []) and
                        v["kept"]==(v["compatible"] if role in roles else u["keys"]) and
                        set(v["supported"])<=set(v["kept"])<=set(u["keys"]),c)
                if role=="defer":
                    require(not v["supported"] and not v["compatible"],c)
                else:
                    require(len(v["links"])==1 and v["links"][0]["role"]==role and v["supported"],c)
                for key in v["supported"]:
                    tags=[z for z,_ in json.loads(key)[2]]
                    if role=="K08.3":
                        require(tags[-3:-1]==["POLARITY_NEG","TAM_IMP"] and
                                tags[-1] in ("AGR_2_SING","AGR_2_PLUR"),c)
                    elif role=="K08.4":
                        require(any(tags[k:k+2]==["POLARITY_NEG","VN_MA"] for k in range(len(tags)-1))
                                and tags[-1]=="POSS_3_SING",c)
                    else:
                        require(tags[-1]=="VN_MA" and "POLARITY_NEG" not in tags,c)
                for link in v["links"]:
                    for label in ("anchor","evidence","parallel"):
                        if label not in link:
                            continue
                        w=link[label]
                        d=w["code"]
                        h=xs[d]["units"][w["index"]]
                        require(inputs[c]["doc"]==inputs[d]["doc"] and h["start"]==w["start"] and
                                h["raw"]==w["raw"] and h["complete"] and w["keys"]
                                and set(w["keys"])<=set(h["keys"]),c)
                    a=link["anchor"]
                    delta=inputs[a["code"]]["order"]-inputs[c]["order"]
                    if link["reason"]=="paralel":
                        require(m in ("parallel","joint") and delta==1 and link["shared"],c)
                    elif link["reason"]=="açıklama":
                        require(m=="joint" and delta<0 and link["shared"] and "parallel" in link,c)
                    else:
                        require(a["code"]==c and a["index"]==i+int(link["role"]!="K08.3"),c)

    def hit(got,want):
        return bool(got and all(got[k]==want[k] for k in ("code","raw","start")))
    for row in rows:
        c=row["code"]
        q=goal["items"][c]
        t=traces.get((c,q["start"]))
        u=units[c].get(q["start"])
        pool=u["keys"] if u and u["complete"] and u["raw"]==q["raw"] else []
        require(not row["applied"] and row["question"]==q and row["available"]==bool(t) and
                row["original_available"]==(q["original"] in pool) and
                row["preferred_available"]==(q["preferred"] in pool),c)
        for m in modes:
            b=row["modes"][m]
            line=index[c,m]
            require(line[1]==q["position"] and line[5]==b["role"] and line[14]==str(b["joint"])
                    and line[-1]==inputs[c]["text"],c)
            if t:
                dec=t["modes"][m]
                require(all(b[k]==dec[k] for k in ("role","branches","supported","kept")),c)
                link=dec["links"][0] if len(dec["links"])==1 else {}
            else:
                require(b["role"]=="absent" and not b["joint"] and b["kept"]==pool,c)
                link={}
            addr=hit(link.get("anchor"),q["anchor"])
            ok=bool(addr and q["anchor"]["key"] in link["anchor"]["keys"])
            other=q["negation"] or q["genitive"]
            more=None if not other else bool(hit(link.get("evidence"),other) and other["key"] in link["evidence"]["keys"])
            full=bool(q["role"]==b["role"] and ok and more is not False and q["preferred"] in b["supported"])
            require(b["address"]==addr and b["head_key"]==ok and b["extra"]==more and b["joint"]==full and
                    b["branch_joint"]==(full and q["role"] in roles) and
                    b["source_kept"]==(q["original"] in b["kept"]) and
                    b["preferred_kept"]==(q["preferred"] in b["kept"]) and
                    b["alternate_kept"]==(None if not q["alternate"] else q["alternate"] in b["kept"]),c)
    for r in ctl["controls"]:
        c=r["code"]
        q=goal["controls"][c]
        require(r["question"]==q,c)
        t=traces.get((c,q["start"]))
        u=units[c].get(q["start"])
        pool=u["keys"] if u and u["raw"]==q["raw"] and u["complete"] else []
        for m in modes:
            got=t["modes"][m]["role"] if t else "outside"
            ready=bool(t) if q["role"]!="outside" else any(
                any(e[0]=="TAM_IMP" for e in json.loads(k)[2]) and
                not any(e[0]=="POLARITY_NEG" for e in json.loads(k)[2]) for k in pool)
            require(r["modes"][m]["role"]==got and r["modes"][m]["match"]==(ready and q["role"]==got),c)
    old=next(x["units"] for x in lines(RUN/"izler.jsonl") if x["code"]=="M10")
    current=xs[ctl["overlap"]["code"]]["units"]
    fields=("raw","start","end","kind","group","index","complete","keys")
    require(ctl["overlap"]["units_same"]==(len(old)==len(current) and all(
            all(u[k]==v[k] for k in fields) for u,v in zip(old,current))),"P450 M10")
    batches={"all":rows,"branches":[r for r in rows if r["question"]["role"] in roles]}
    for label in (*roles,"object","ad","emir","olumsuz_ad"):
        batches[label]=[r for r in rows if label in (r["question"]["role"],r["question"]["group"])]
    require([len(x) for x in batches.values()]==[33,32,2,3,26,1,1,6,26,1],"Dağılım")
    for m in modes:
        require(totals["design"][m]["matched"]==sum(r["modes"][m]["match"] for r in ctl["controls"]),m)
        for label,batch in batches.items():
            g=totals["groups"][label][m]
            require(g["n"]==len(batch) and g["failed"]==[r["code"] for r in batch if not r["modes"][m]["joint"]],label)
            for k in ("role_match","address","head_key","joint","branch_joint","wrong","preferred_kept","source_kept","unique"):
                require(g[k]==sum(r["modes"][m][k] for r in batch),k)
    print("P451 makbuzu, 33 konum, 132 karşılaştırma ve 16 ayrı tasarım doğrulandı.")


if __name__=="__main__":
    out=(HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    audit(out)
