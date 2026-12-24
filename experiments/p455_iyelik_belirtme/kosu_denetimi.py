"""Yalnız tamamlanmış P455 kayıtlarını karşılaştırır. Deneyi tekrarlamaz."""
import csv
import json
if __package__:
    from .hazirla import HERE, ROOT, PREV, BASE, RUN, PIN, A1, digest, lines, read, require
else:
    from hazirla import HERE, ROOT, PREV, BASE, RUN, PIN, A1, digest, lines, read, require


def audit(out):
    rc=read(out/"receipt.json")
    prep=read(HERE/"preparation.json")
    require(rc["phase"]==prep["phase"]=="P455" and rc["preparation"]==digest(HERE/"preparation.json")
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
            and totals==rc["split_counts"] and len(rows)==12 and not result["applied"],"Sayaçlar")
    from collections import Counter
    goal=read(HERE/"hedefler.json")
    meta=goal["items"]
    side=read(out/"kontroller.json")
    stats=read(out/"karsilastirma.json")
    require(side==result["controls"] and stats==result["comparison"] and
            side["checks"]==result["checks"] and not side["rerun"] and not side["applied"]
            and not any(result[k] for k in ("independent_evaluation","production_changed",
                "training_applied","calibration_applied","sealed_test_used")),"Gruplar")
    modes=("komsu","obek","ortak","tercih")
    units={u["address"]:u for r in lines(BASE) for u in r["units"]}
    old={v["position"]:v for v in lines(RUN/"izler.jsonl")}
    data=list(lines(out/"izler.jsonl"))
    ts={v["position"]:v for v in data}
    require(len(ts)==len(data)==totals["traces"]==1220 and ts.keys()==old.keys() and
            len(meta)==totals["targets"]==12 and set(meta)=={r["position"] for r in rows} and
            not set(meta).intersection(goal["controls"]),"Kapsam")
    for pos,t in ts.items():
        u=units[pos]
        m=t["modes"]
        require(not t["applied"] and u["raw"]==t["raw"] and u["keys"]==t["kept"]==old[pos]["kept"]
                and set(m)==set(modes) and set(m["tercih"])<=set(m["ortak"])<=set(m["obek"])<=set(t["kept"])
                and set(m["komsu"])<=set(m["obek"]) and m["obek"]==t["branches"]["K04.1"],pos)
        for edge in (t["action"],t["head"],*(t["left"] or {}).values()):
            if not edge:
                continue
            k=edge["position"]
            require(k.split("/")[0]==pos.split("/")[0] and units[k]["raw"]==edge["raw"] and
                    units[k]["group"]==u["group"] and set(edge["keys"])<=set(units[k]["keys"]),pos)
        if t["bridge"]:
            require(t["action"] and not m["komsu"] and
                    [units[k]["raw"].lower() for k in t["bridge"]].count("hem")==2,pos)
        for branch,keys in t["branches"].items():
            for k in keys:
                tags=[v[0] for v in json.loads(k)[2]]
                require(k in u["keys"] and "CASE_ACC" in tags and
                        (branch=="K04.1" or any(tag.startswith("POSS_") for tag in tags)),pos)
        for k in m["ortak"]:
            root,kind,events,end=json.loads(k)
            tags=[v[0] for v in events]
            require(t["action"] and kind in ("NOUN","PROPN") and end in ("NOUN","PROPN")
                    and tags[-1]=="CASE_ACC" and all(v=="NUMBER_PL" or v.startswith("POSS_") for v in tags[:-1]),pos)
            if any(v.startswith("POSS_") for v in tags):
                require(k in t["branches"]["K04.3"] and t["relation"] in ("bare","gen")
                        and t["left"][t["relation"]],pos)
    for r in rows:
        pos=r["position"]
        t=ts[pos]
        q=meta[pos]
        require(not r["applied"] and r["source_kept"] and len(t["kept"])==8 and r["source"]==q["source"]
                and q["source"] in t["kept"] and r["common"]==t["modes"]["ortak"]
                and r["preference"]==t["modes"]["tercih"] and r["group"]==q["group"],pos)
        def paired(ref,edge):
            return bool(ref and edge and ref["position"]==edge["position"] and ref["key"] in edge["keys"])
        require(paired(q["action"],t["action"])==r["action_ok"] and paired(q["head"],t["head"])==r["head_ok"]
                and paired(q["left"],(t["left"] or {}).get(t["relation"]))==r["left_ok"],pos)
        for mode,keys in t["modes"].items():
            hit=q["source"] in keys
            if not q["action"]:
                status="yanlis_nesne" if keys else "disarida"
            else:
                status=("ertele" if not keys else "eylem_farki" if not r["action_ok"] else
                        "uyum" if hit else "yol_farki")
            require(r["scores"][mode]==dict(n=len(keys),hit=hit,verdict=status,
                    unique=status=="uyum" and len(keys)==1),pos)
    for section,expected in (("objects",10),("separate",2)):
        batch=[r for r in rows if bool(meta[r["position"]]["action"])==(section=="objects")]
        require(len(batch)==expected,section)
        for mode in modes:
            d=stats[section][mode]
            vals=[r["scores"][mode] for r in batch]
            require(d["total"]==len(vals) and d["verdicts"]==Counter(v["verdict"] for v in vals)
                    and d["unique"]==sum(v["unique"] for v in vals) and
                    d["multiple"]==sum(v["verdict"]=="uyum" and v["n"]>1 for v in vals),mode)
    require(stats["objects"]==totals["stages"] and totals["source_kept"]==12
            and totals["objects"]==10 and totals["other"]==2,"Özet")
    for label,k in (("kept","keep_matches"),("single","keep_unique"),("deferred","keep_deferred")):
        require(set(side[label])==set(goal["baseline"][k]),label)
    require(len(side["controls"])==49 and all(v["retained"] and not v["source_present"] for v in side["controls"])
            and {r["position"] for r in side["controls"]}==goal["controls"].keys()
            and side["extras"].keys()==set(goal["baseline"]["extra_controls"])
            and all(v["retained"] and v["source_kept"] for v in side["extras"].values()),"P454")
    cue=side["cue"]
    require(not cue["applied"] and cue["old"]==old[cue["target"]]["proof"]["virgul"]["key"]
            and cue["source"]==meta[cue["position"]]["source"] and cue["old"]!=cue["source"]
            and cue["joint"]==ts[cue["position"]]["modes"]["ortak"]
            and cue["preferred"]==ts[cue["position"]]["modes"]["tercih"],"Dayanak")
    with (out/"inceleme.tsv").open(encoding="utf-8-sig",newline="") as stream:
        table=list(csv.reader(stream,delimiter="\t"))
    require(len(table)==13 and all(len(r)==16 for r in table) and
            [r[0] for r in table[1:]]==[r["position"] for r in rows],"TSV")
    print("P455 makbuzu, 12 konum ve P454 koruma kayıtları doğrulandı.")


if __name__=="__main__":
    out=(HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    audit(out)
