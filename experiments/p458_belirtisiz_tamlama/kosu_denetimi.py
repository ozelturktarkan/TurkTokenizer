"""Kayıtlı P458 çıktılarını doğrular. Yeni tahmin ve eğitim yapmaz."""
import csv
if __package__:
    from .hazirla import HERE, ROOT, PREV, BASE, RUN, PIN, A1, digest, lines, read, require
else:
    from hazirla import HERE, ROOT, PREV, BASE, RUN, PIN, A1, digest, lines, read, require


def audit(out):
    rc = read(out/"receipt.json")
    prep = read(HERE/"preparation.json")
    require(rc["phase"]==prep["phase"]=="P458" and rc["preparation"]==digest(HERE/"preparation.json")
            and rc["source_run"]==prep["source_run"]==RUN.name and rc["a1_contract_id"]==prep["a1_contract_id"]==A1
            and digest(PREV/"kosu_inceleme_makbuzu.json")==PIN and rc["agent_draft"], "Makbuz")
    require(set(rc["outputs"])=={"izler.jsonl","inceleme.tsv","karsilastirma.json","kontroller.json","result.json","SONUC.md"},
            "Çıktı kümesi")
    for folder,items in ((ROOT,prep["sources"]),(ROOT,prep["package"]),(out,rc["outputs"])):
        for name,h in items.items():
            require((folder/name).resolve().is_relative_to(folder.resolve()) and digest(folder/name)==h, name)
    result = read(out/"result.json")
    stats = read(out/"karsilastirma.json")
    side = read(out/"kontroller.json")
    totals, rows = result["totals"], result["rows"]
    require(stats==result["comparison"] and side==result["controls"] and
            not side["prior_rerun"] and not side["applied"] and not stats["applied"] and
            rc["split_counts"]==totals and side["checks"]==result["checks"] and
            len(set(result["checks"]))==rc["checks"]==len(result["checks"])==46 and
            not result["independent_evaluation"] and result["phase"]=="P458","Özet")
    for obj in (rc,prep,result):
        require(not any(obj[k] for k in ("applied","training_applied","calibration_applied","production_changed","sealed_test_used")),
                "Deney sınırı")
    goal = read(HERE/"hedefler.json")
    units = {u["address"]:u for r in lines(BASE) for u in r["units"]}
    old = {t["position"]:t for t in lines(RUN/"izler.jsonl")}
    data = list(lines(out/"izler.jsonl"))
    traces = {t["position"]:t for t in data}
    require(len(data)==len(traces)==len(old)==totals["traces"]==1220 and old.keys()==traces.keys(),"Kapsam")
    modes=("bicim","sinir","ortak","tekrar")
    mask=set(goal["separate"])
    require(mask=={"2.1.379/5","2.1.5662/6"} and not mask.intersection(goal["items"]), "Kontrol ayrımı")
    texts=read(HERE/"girdiler.json")
    for k,t in traces.items():
        m=t["modes"]
        require(not t["applied"] and t["kept"]==old[k]["kept"]==units[k]["keys"]
                and t["raw"]==units[k]["raw"] and set(m)==set(modes)
                and set(m["ortak"])<=set(m["tekrar"])<=set(m["sinir"])<=set(m["bicim"])
                <=set(t["head"])<=set(t["kept"]),k)
        if t["left"]:
            l=t["left"]
            before=units[l["position"]]
            sid,slot=k.split("/")
            require(l["position"]==f"{sid}/{int(slot)-1}" and before["raw"]==l["raw"] and
                    before["group"]==units[k]["group"] and
                    all(set(l[f])<=set(before["keys"]) for f in ("noun","gen","adj","other")), k)
        if t["outer"]:
            h=t["outer"]
            require(h["position"].split("/")[0]==k.split("/")[0] and h["keys"] and
                    h["raw"]==units[h["position"]]["raw"] and set(h["keys"])<=set(units[h["position"]]["keys"]), k)
        require(bool(m["ortak"])==(t["branch"]=="K03.3"), k)
        if m["ortak"]:
            require(t["refs"] and t["left"]["noun"] and not any(t["left"][n]for n in ("gen","adj","other"))
                    and t["scope"] in ("yerel","ic_ve_dis","ki_oncesi"),k)
        for ref in t["refs"]:
            w=traces[ref["position"]]
            require(not {ref["position"],ref["left"]}.intersection(mask) and
                    (not w["outer"] or w["outer"]["position"] not in mask) and w["pair"]==t["pair"]
                    and w["left"]["position"]==ref["left"] and w["cases"]==[ref["case"]]
                    and texts[k.split("/")[0]]!=texts[ref["position"].split("/")[0]]
                    and ref["all_possessed"]==(set(w["head"])==set(w["kept"])), k)
    require(len(rows)==totals["targets"]==15 and len(side["separate"])==totals["separate"]==2 and
            [r["position"] for r in rows]==list(goal["items"]) and
            [r["position"] for r in side["separate"]]==list(goal["separate"]), "15 + 2")
    all_items={**goal["items"],**goal["separate"]}
    for r in rows+side["separate"]:
        k=r["position"]
        q,t=all_items[k],traces[k]
        l=t["left"] or {}
        left_ok=l.get("position")==q["left"] and q["left_source"] in l.get("noun",[])
        require(all(r[f]==z for f,z in q.items()) and not r["applied"] and r["source_kept"] and
                q["source"] in t["kept"] and q["left_source"] in units[q["left"]]["keys"]
                and r["left_noun"]==left_ok and r["predicted_scope"]==t["scope"] and
                r["actual_outer"]==t["outer"] and r["refs"]==t["refs"] and r["reason"]==t["reason"],k)
        if k in mask:
            h=t["outer"]
            require(r["outer_ok"]==bool(h and h["position"]==q["outer"] and q["outer_source"] in h["keys"]),k)
        for m in modes:
            v=r["scores"][m]
            paths=t["modes"][m]
            hit=q["source"] in paths
            require(v["n"]==len(paths) and v["head"]==hit and v["pair"]==(hit and left_ok)
                    and v["single"]==bool(hit and left_ok and len(paths)==len(l["noun"])==1)
                    and v["left_diff"]==(bool(paths) and not left_ok)
                    and v["head_diff"]==(bool(paths) and not hit),k)
    require(stats["stages"]==totals["stages"] and totals["source_kept"]==15 and
            totals["control_outer"]==sum(r["outer_ok"] for r in side["separate"]) and
            totals["control_scope"]==sum(r["scope"]==r["predicted_scope"] for r in side["separate"]),"Özet")
    for m,v in totals["stages"].items():
        group=[r["scores"][m] for r in rows]
        require(v["proposed"]==sum(bool(x["n"]) for x in group)==15-v["deferred"]
                and v["paths"]==sum(x["n"]for x in group)
                and all(v[f]==sum(x[f]for x in group)for f in ("pair","single","head","left_diff","head_diff")),m)
    frozen=read(RUN/"kontroller.json")
    require(side["previous"]==goal["previous"]==frozen["previous"] and side["retained"]==1220
            and set(side["remaining"])==set(frozen["separate"])-mask and len(side["remaining"])==51
            and side["left"]==frozen["left"] and set(side["numeric"])==set(goal["prior_multiple"]),"P457")
    for k,v in side["numeric"].items():
        require(v["physical"] and v["previous"]==old[k]["modes"]["ortak"] and
                all(set(v["supported"][m])==set(traces[k]["modes"][m])&set(v["previous"]) for m in modes), k)
    guard=goal["genitive_guard"]["position"]
    known=set(all_items)|set(side["remaining"])|{guard}
    require(side["genitive"]["proposal"]==bool(traces[guard]["modes"]["ortak"]) and
            stats["unscored"]=={k:t["modes"]["ortak"] for k,t in traces.items()
                              if k not in known and t["modes"]["ortak"]},"Ayrı öneriler")
    with (out/"inceleme.tsv").open(encoding="utf-8-sig",newline="") as f:
        table=list(csv.reader(f,delimiter="\t"))
    require(len(table)==18 and all(len(r)==len(table[0]) for r in table)
            and [r[0] for r in table[1:]]==list(all_items),"TSV")
    print("P458 makbuzu, 15 ana konum, iki ayrı kontrol ve 1.220 iz doğrulandı.")


if __name__=="__main__":
    out = (HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    audit(out)
