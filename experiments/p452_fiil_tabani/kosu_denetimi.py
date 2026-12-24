"""Yalnız tamamlanmış P452 kayıtlarını karşılaştırır. Deneyi tekrarlamaz."""
import csv
import json
if __package__:
    from .hazirla import HERE, ROOT, PREV, RUN, PIN, A1, digest, lines, read, require
else:
    from hazirla import HERE, ROOT, PREV, RUN, PIN, A1, digest, lines, read, require


def audit(out):
    rc=read(out/"receipt.json")
    prep=read(HERE/"preparation.json")
    require(rc["phase"]==prep["phase"]=="P452" and rc["preparation"]==digest(HERE/"preparation.json")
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
            and totals==rc["split_counts"] and len(rows)==10 and not result["applied"],"Sayaçlar")
    inputs=read(HERE/"girdiler.json")
    goal=read(HERE/"hedefler.json")
    refs=goal["items"]
    traces=list(lines(out/"izler.jsonl"))
    by_pos={t["position"]:t for t in traces}
    controls=read(out/"kontroller.json")
    usage=read(out/"karsilastirma.json")
    require(controls==result["controls"] and controls["checks"]==result["checks"] and
            usage["groups"]==result["scores"] and not usage["applied"] and
            len(by_pos)==len(traces)==totals["traces"]==controls["preserved"]==53 and
            by_pos.keys()==inputs.keys() and controls["outside"]==totals["outside"]==43 and
            {p for p,t in by_pos.items() if t["active"]}==set(refs)==set(usage["source_profiles"])
            and {r["position"] for r in rows}==set(refs) and totals["positions"]==10,"İz kapsamı")
    require(controls["commands"]=={p:by_pos[p] for p in goal["controls"]} and totals["commands"]==2
            and all(not by_pos[p]["active"] for p in goal["controls"]),"Emirler")
    with (out/"inceleme.tsv").open(encoding="utf-8-sig",newline="") as stream:
        table=list(csv.reader(stream,delimiter="\t"))
    require(len(table)==11 and [v[0] for v in table[1:]]==[r["position"] for r in rows]
            and all(len(v)==16 for v in table),"TSV")
    for pos,t in by_pos.items():
        u=inputs[pos]
        require(not t["applied"] and t["role"]==u["role"] and t["kept"]==u["kept"] and
                t["raw"]==u["raw"] and (t["active"] or not any(t["branches"].values())),pos)
    def norm(s):
        return s.translate(str.maketrans("Iİ","ıi")).lower()
    forbidden={norm(q["raw"]) for q in refs.values()}
    for r in rows:
        pos=r["position"]
        u=inputs[pos]
        q=refs[pos]
        t=by_pos[pos]
        comparison=usage["source_profiles"][pos]
        require(not r["applied"] and all(r[k]==t[k] for k in
                ("role","raw","blind","shared","branches","paired","other","parts")) and
                r["usage"]==comparison["decision"] and r["group"]==q["group"] and
                r["source_present"]==(q["source"] in u["keys"])== (not q["gap"])
                and r["preferred_kept"]==(q["preferred"] in t["kept"]) and
                (q["alternate"] is None or r["alternate_kept"]),pos)
        require({p["key"] for p in r["parts"]}==set(q["paths"]) and
                all("".join(p["pieces"])==q["raw"] for p in r["parts"]),pos)
        split={"K19.2":[],"K19.3":[]}
        rest=[]
        for key in q["paths"]:
            root,kind,events,end=json.loads(key)
            if kind=="NOUN" and [e[0] for e in events]==["MAKE","VN_MA"]:
                split["K19.2"].append(key)
            elif kind=="VERB" and [e[0] for e in events]==["VN_MA"]:
                split["K19.3"].append(key)
            else:
                rest.append(key)
        require(split==r["branches"] and rest==r["other"] and
                r["paired"]==all(split.values()),pos)
        for mode in ("blind","usage"):
            d=r[mode]
            if d["branch"]:
                require(r["paired"] and d["key"] in split[d["branch"]] and
                        d["key"] in t["kept"] and min(d["counts"][d["branch"]].values())>=2,pos)
            else:
                require(d["key"] is None,pos)
        witnesses={}
        for raw,v in t["evidence"].items():
            require(norm(raw) not in forbidden and bool(v["records"]),pos)
            for w in v["records"]:
                require(w["document"]!=u["doc"] and w["signature"]!=t["signature"] and
                        w["address"] not in refs and w["address"] not in witnesses,pos)
                witnesses[w["address"]]=(raw,v["matches"])
        for vote in comparison["votes"]:
            raw,choices=witnesses[vote["address"]]
            require(vote["raw"]==raw and choices[vote["key"]]["side"]==vote["side"],pos)
    require(totals["paired"]==sum(r["paired"] for r in rows) and
            totals["missing"]==sum(not r["source_present"] for r in rows)==1 and
            totals["candidate_tendency"]==sum(bool(r["blind"]["branch"]) for r in rows) and
            totals["label_tendency"]==sum(bool(r["usage"]["branch"]) for r in rows) and
            totals["branches"]=={b:sum(bool(r["branches"][b]) for r in rows) for b in split},"Özet")
    for group,methods in result["scores"].items():
        for m,stats in methods.items():
            values=[r["scores"][m] for r in rows if r["group"]==group]
            require(stats=={key:values.count(key) for key in set(values)},m)
    print("P452 makbuzu, 53 iz, 10 konum ve iki emir kontrolü doğrulandı.")


if __name__=="__main__":
    out=(HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    audit(out)
