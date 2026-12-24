"""Yalnız tamamlanmış P448 kayıtlarını karşılaştırır. Deneyi tekrarlamaz."""
import csv
import json
if __package__:
    from .hazirla import HERE, ROOT, PREV, RUN, PIN, A1, digest, lines, read, require
else:
    from hazirla import HERE, ROOT, PREV, RUN, PIN, A1, digest, lines, read, require


def audit(out):
    rc=read(out/"receipt.json")
    prep=read(HERE/"preparation.json")
    require(rc["phase"]==prep["phase"]=="P448" and rc["preparation"]==digest(HERE/"preparation.json")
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
    notes=read(HERE/"beklentiler.json")["items"]
    inputs=read(HERE/"girdiler.json")
    neg=read(HERE/"ayri_kontrol.json")["items"]
    comp=read(out/"karsilastirma.json")
    require(comp["rows"]==rows and comp["extras"]==result["extras"] and not comp["applied"]
            and {r["id"] for r in rows}==set(notes),"Sonuç")
    modes=("common","pair","event","joint")
    with (out/"inceleme.tsv").open(encoding="utf-8-sig",newline="") as f:
        tab=list(csv.reader(f,delimiter="\t"))
    require(len(tab)==177 and all(len(r)==22 for r in tab),"44 × 4")
    index={(r[0],r[6]):r for r in tab[1:]}
    require(len(index)==176,"Tekil tablo")
    records=list(lines(out/"izler.jsonl"))
    require(len(records)==len(inputs)==50 and {x["code"] for x in records}==set(inputs)
            and set(notes).isdisjoint(neg),"Kayıtlar")
    traces={}
    units={}
    for x in records:
        code=x["code"]
        text=inputs[code]
        seq=x["units"]
        units[code]={u["start"]:u for u in seq}
        require(len(seq)==len(units[code]) and all(text[v["start"]:v["end"]]==v["raw"] for v in seq),code)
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
                if time and m in ("event","joint"):
                    require(t["cue"]["predicate"] is not None and t["cue"]["predicate"]>i+1,code)
    for v in rows:
        code=v["id"]
        q=notes[code]
        t=traces.get((code,q["start"],q["second"]))
        require(v["question"]==q and not v["applied"] and v["paths"]==(t["paths"] if t else []),code)
        for m in modes:
            b=v["modes"][m]
            row=index[code,m]
            require(row[1]==q["split"] and row[3]==q["position"] and row[7]==b["role"]
                    and int(row[10])==len(b["accepted"]) and row[-1]==inputs[code],code)
            if t:
                require(all(b[k]==t["modes"][m][k] for k in ("role","branches","accepted","kept")),code)
            else:
                require(not b["accepted"] and b["role"]=="defer",code)
            require(b["pair_match"]==([q["expected_left"],q["expected_right"]] in b["accepted"])
                    and b["wrong_time"]==(q["usage"]!="zaman" and bool(b["accepted"])),code)
    for split,n in (("TRAIN",40),("CALIB",4)):
        batch=[v for v in rows if v["question"]["split"]==split]
        for m in modes:
            stats=totals["groups"][split][m]
            scores=[v["modes"][m] for v in batch]
            require(stats["n"]==n==len(batch) and stats["matches"]==sum(b["pair_match"] for b in scores)
                    and stats["false_time"]==sum(b["wrong_time"] for b in scores)
                    and stats["unique"]==sum(b["unique"] for b in scores)
                    and stats["source_kept"]==[sum(b["source_kept"][i] is True for b in scores) for i in (0,1)]
                    and {k:g["n"] for k,g in stats["roles"].items() if g["n"]}==prep["inventory"]["groups"][split],split)
    ctl=read(out/"kontroller.json")
    require(not ctl["include_in_main"] and not ctl["applied"] and len(ctl["rows"])==6 and
            {r["code"] for r in ctl["rows"]}==set(neg),"Ayrı kontroller")
    for r in ctl["rows"]:
        c=r["code"]
        u=units[c].get(neg[c]["start"])
        require(r["position"]==neg[c]["position"] and r["available"]==bool(u and u["complete"] and
                any(json.loads(k)==["gelir","NOUN",[],"NOUN"] for k in u["keys"])),c)
    for m in modes:
        s=totals["controls"][m]
        require(s["kept"]==sum(r["modes"][m]["kept"] for r in ctl["rows"]) and
                s["linked"]==sum(r["modes"][m]["linked"] for r in ctl["rows"]),m)
    print("P448 makbuzu, 44 çift, 176 satır ve altı gelir kontrolü doğrulandı.")


if __name__=="__main__":
    out=(HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    audit(out)
