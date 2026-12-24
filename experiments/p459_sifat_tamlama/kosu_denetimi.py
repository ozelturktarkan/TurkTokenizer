"""Kayıtlı P459 çıktılarını doğrular. Yeni tahmin ve eğitim yapmaz."""
import csv
import json
if __package__:
    from .hazirla import HERE, ROOT, PREV, BASE, RUN, PIN, A1, digest, lines, read, require
else:
    from hazirla import HERE, ROOT, PREV, BASE, RUN, PIN, A1, digest, lines, read, require


def audit(out):
    rc = read(out/"receipt.json")
    prep = read(HERE/"preparation.json")
    require(rc["phase"]==prep["phase"]=="P459" and rc["preparation"]==digest(HERE/"preparation.json")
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
            len(set(result["checks"]))==rc["checks"]==len(result["checks"])==45 and
            not result["independent_evaluation"] and result["phase"]=="P459","Özet")
    for obj in (rc,prep,result):
        require(not any(obj[k] for k in ("applied","training_applied","calibration_applied","production_changed","sealed_test_used")),
                "Deney sınırı")
    goal = read(HERE/"hedefler.json")
    units = {u["address"]:u for r in lines(BASE) for u in r["units"]}
    old = {t["position"]:t for t in lines(RUN/"izler.jsonl")}
    data = list(lines(out/"izler.jsonl"))
    traces = {t["position"]:t for t in data}
    require(len(data)==len(traces)==len(old)==totals["traces"]==1220 and old.keys()==traces.keys(),"Kapsam")
    modes=("sifat","ad","yerel","ortak","genis")
    meta=goal["items"]
    frozen=read(RUN/"kontroller.json")
    blocked=set(goal["separate"]+frozen["remaining"]+[goal["genitive_control"]])
    texts=read(HERE/"girdiler.json")
    require(len(meta)==totals["targets"]==len(rows)==19 and [r["position"]for r in rows]==list(meta)
            and {k for k,t in traces.items() if t["active"]}==set(meta),"19 konum")
    for k,t in traces.items():
        prior=old[k]
        require(not t["applied"] and t["kept"]==prior["kept"]==units[k]["keys"] and
                t["scope"]==prior["scope"] and t["outer"]==prior["outer"] and t["raw"]==units[k]["raw"]
                and t["previous"]==prior["modes"]["ortak"] and set(t["common"])<=set(t["kept"]),k)
        if not t["active"]:
            require(t["common"]==t["previous"] and not t["modes"] and not t["branches"],k)
            continue
        l=t["left"]
        require(l==meta[k]["left"]==prior["left"]["position"] and
                l not in blocked and k not in blocked and not t["previous"] and
                t["common"]==t["modes"]["ortak"]["head"] and set(t["modes"])==set(modes),k)
        for code,kind in (("K01.1","adj"),("K03.3","noun")):
            b=t["branches"][code]
            require(b["left"] and set(b["left"])==set(prior["left"][kind])<=set(units[l]["keys"])
                    and b["head"]==prior["modes"]["sinir"] and b["head"],k)
        for m,v in t["modes"].items():
            if v["branch"] is None:
                require(not v["left"] and not v["head"],k)
            else:
                b=t["branches"][v["branch"]]
                require(v["left"] and set(v["left"])<=set(b["left"]) and v["head"]==b["head"],k)
        e=t["evidence"]
        sites={p for name in ("cases","manner","varied","graded") for p in e[name]}
        require(all(p not in blocked and p in units and texts[p.split("/")[0]]!=texts[k.split("/")[0]]
                    for p in sites) and all(set(v)<=sites for v in t["sensitivity"].values()),k)
        if e["parallel"]:
            require(e["parallel"] not in blocked and e["parallel"].split("/")[0]==k.split("/")[0],k)
        if e["measure"] or e["idiom"]:
            require(not t["common"],k)
    for r in rows:
        k=r["position"]
        t,q=traces[k],meta[k]
        require(all(r[f]==x for f,x in q.items()) and not r["applied"] and
                r["evidence"]==t["evidence"] and r["sensitivity"]==t["sensitivity"]
                and q["left_source"] in units[q["left"]]["keys"] and q["source"] in units[k]["keys"],k)
        code={"ADJ":"K01.1","NOUN":"K03.3"}[json.loads(q["left_source"])[3]]
        require(r["expected"]==code and q["left_source"] in t["branches"][code]["left"]
                and r["head_available"]==(q["source"] in old[k]["head"]),k)
        for m in modes:
            v=t["modes"][m]
            a=r["scores"][m]
            left,head=q["left_source"] in v["left"],q["source"] in v["head"]
            require(a["branch"]==v["branch"] and a["reason"]==v["reason"] and a["typed"]==(code==v["branch"])
                    and a["left"]==left and a["head"]==head and a["pair"]==(head and left)
                    and a["single"]==(head and left and len(v["left"])==len(v["head"])==1)
                    and (a["left_count"],a["head_count"])==(len(v["left"]),len(v["head"])),k)
    require(stats["stages"]==totals["stages"] and set(totals["head_differences"])==set(goal["right_source_differences"]),
            "Baş alternatifleri")
    for m in modes:
        for summary,subset in [(totals["stages"][m],rows)]+[
                (stats[group][name][m],[r for r in rows if r[field]==name])
                for group,field in (("by_type","expected"),("by_group","group")) for name in stats[group]]:
            a=[r["scores"][m] for r in subset]
            require(summary["total"]==len(a) and summary["deferred"]==sum(not z["branch"] for z in a)
                    and summary["proposals"]==len(a)-summary["deferred"]
                    and summary["wrong_type"]==summary["proposals"]-summary["typed"] and
                    all(summary[f]==sum(z[f] for z in a) for f in ("typed","left","head","pair","single")),m)
    require(side["retained"]==1220 and side["keep_matches"]==goal["keep_matches"] and
            set(side["extras"])==set(goal["prior_extras"]) and set(side["numeric"])==set(goal["prior_multiple"])
            and set(v["position"]for v in side["separate"])==set(goal["separate"])
            and side["other_controls"]==frozen["remaining"],"P458 koruma")
    for q in frozen["separate"]:
        v=next(a for a in side["separate"] if a["position"]==q["position"])
        h=traces[q["position"]]["outer"]
        require(v["outer_ok"]==bool(h and q["outer"]==h["position"] and q["outer_source"] in h["keys"])
                and not v["active"],q["position"])
    for k,v in side["numeric"].items():
        require(v["physical"] and set(v["previous"])<=set(traces[k]["kept"]) and v["proposed"]==traces[k]["common"],k)
    with (out/"inceleme.tsv").open(encoding="utf-8-sig",newline="") as f:
        table=list(csv.reader(f,delimiter="\t"))
    require(len(table)==20 and all(len(r)==len(table[0]) for r in table)
            and [r[0] for r in table[1:]]==list(meta),"TSV")
    print("P459 makbuzu, 19 sol tür karşılaştırması, önceki kontroller ve 1.220 iz doğrulandı.")


if __name__=="__main__":
    out = (HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    audit(out)
