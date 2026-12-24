"""Yalnız tamamlanmış P453 kayıtlarını karşılaştırır. Deneyi tekrarlamaz."""
import csv
import json
if __package__:
    from .hazirla import HERE, ROOT, PREV, RUN, PIN, A1, digest, lines, read, require
else:
    from hazirla import HERE, ROOT, PREV, RUN, PIN, A1, digest, lines, read, require


def audit(out):
    rc=read(out/"receipt.json")
    prep=read(HERE/"preparation.json")
    require(rc["phase"]==prep["phase"]=="P453" and rc["preparation"]==digest(HERE/"preparation.json")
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
            and totals==rc["split_counts"] and len(rows)==37 and not result["applied"],"Sayaçlar")
    from collections import Counter
    goal=read(HERE/"hedefler.json")
    data=read(HERE/"girdiler.json")
    groups=read(out/"kontroller.json")
    summary=read(out/"karsilastirma.json")
    require(summary==result["comparison"] and groups==result["controls"] and
            groups["checks"]==result["checks"] and not groups["included_in_main"]
            and not any(result[k] for k in ("independent_evaluation","production_changed",
                "training_applied","calibration_applied","sealed_test_used")),"Gruplar")
    side=groups["rows"]
    require(len(side)==totals["controls"]==49 and totals["main"]==37 and
            {r["position"] for r in rows}==set(goal["items"]) and
            {r["position"] for r in side}==set(goal["controls"]) and
            goal["items"].keys().isdisjoint(goal["controls"]) and
            Counter(r["status"] for r in side)==groups["counts"]==totals["separate"]==
            {"empty":47,"root_gap":2},"37 + 49")
    records=list(lines(out/"izler.jsonl"))
    require(len(records)==totals["records"]==len(data)==84 and
            {r["sid"] for r in records}==set(data),"Cümleler")
    units={}
    traces={}
    for rec in records:
        sid=rec["sid"]
        require(data[sid]==" ".join(u["raw"] for u in rec["units"]),sid)
        for i,u in enumerate(rec["units"]):
            pos=f"{sid}/{i}"
            require(pos==u["address"] and data[sid][u["start"]:u["end"]]==u["raw"],pos)
            units[pos]=u
        for t in rec["traces"]:
            pos=t["position"]
            u=units[pos]
            require(pos not in traces and not t["applied"] and u["word"] and t["kept"]==u["keys"]
                    and t["start"]==u["start"] and t["raw"]==u["raw"],pos)
            traces[pos]=t
            m=t["modes"]
            require(set(m["baglam"])<=set(m["ad"])<=set(m["bicim"])<=set(t["kept"]),pos)
            for key in m["bicim"]:
                _,kind,events,_=json.loads(key)
                require(kind=="VERB" and any(tag=="V_AGENT" for tag,_ in events),pos)
            for key in m["ad"]:
                require(any(p["key"]==key and p["family"] in ("dogrudan","ara_fiil")
                            and p["tail"][0][1]=="POSS_3_SING" for p in t["parts"]),pos)
            if m["baglam"]:
                require({v["kind"] for v in t["cues"]}=={"teknik"} and t["span"] is not None,pos)
            for v in t["cues"]:
                w=rec["units"][v["index"]]
                require(w["raw"]==v["raw"] and v["key"] in w["keys"] and 1<=v["distance"]<=6
                        and (w["end"]<=t["span"][0] or w["start"]>=u["end"]),pos)
    require(len(units)==1356 and len(traces)==totals["traces"]==1220
            and traces[goal["nearby"]]["reason"]=="ayri_kontrol","İzler")
    ids={}
    for r in rows+side:
        pos=r["position"]
        main=pos in goal["items"]
        q=goal["items" if main else "controls"][pos]
        t=traces[pos]
        require(units[pos]["complete"] and r["raw"]==q["raw"]==t["raw"] and
                r["candidates"]==q["candidates"]==len(t["kept"]) and not r["applied"] and
                r["source_present"]==(q["source"] in t["kept"])==main and
                r["span_ok"]==(t["span"]==q["span"]) and r["name"]==q["name"] and
                all("".join(v["pieces"])==r["raw"] for v in t["parts"]),pos)
        if not main:
            require(not r["scores"] and ((not t["kept"])==(r["status"]=="empty")),pos)
            continue
        ids.setdefault((q["signature"],q["start"]),r)
        for mode,keys in t["modes"].items():
            hit=q["source"] in keys
            verdict="ertele" if not keys else "yol_farki" if not hit else (
                "uyum" if mode=="bicim" or r["span_ok"] else "sinir_farki")
            v=r["scores"][mode]
            require(v["n"]==len(keys) and v["source"]==hit and v["verdict"]==verdict and
                    v["unique"]==(len(keys)==1 and verdict=="uyum"),pos)
    require(len(ids)==totals["main_unique"]==36 and totals["preserved"]==37 and
            totals["segments"]==sum(r["segments_match"] for r in rows) and
            totals["span"]==sum(r["span_ok"] for r in rows) and
            totals["modes"]==summary["modes"] and
            totals["rivals"]==Counter(f for r in rows for f in set(r["rivals"].values())),"Özet")
    for batch,section in ((rows,"modes"),(list(ids.values()),"deduplicated")):
        for mode in ("bicim","ad","baglam"):
            d=summary[section][mode]
            vals=[r["scores"][mode] for r in batch]
            require(d["total"]==len(vals) and Counter(v["verdict"] for v in vals)==d["verdicts"]
                    and d["source"]==sum(v["source"] for v in vals)
                    and d["unique"]==sum(v["unique"] for v in vals),mode)
    with (out/"inceleme.tsv").open(encoding="utf-8-sig",newline="") as stream:
        table=list(csv.reader(stream,delimiter="\t"))
    require(len(table)==87 and [v[1] for v in table[1:]]==[r["position"] for r in rows+side]
            and all(len(v)==13 for v in table) and all(v[6:9]==["","",""] for v in table[38:]),"TSV")
    print("P453 makbuzu, 37 ana konum ve 49 ayrı kontrol doğrulandı.")


if __name__=="__main__":
    out=(HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    audit(out)
