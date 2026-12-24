"""Tamamlanmış bağlantı izlerini doğrular. Kuralı veya deneyi yeniden çalıştırmaz."""
import csv
import json
if __package__:
    from .hazirla import HERE,ROOT,RUN,PREV,A1,PIN,P416,BASE,read,lines,require,digest,exclusions
else:
    from hazirla import HERE,ROOT,RUN,PREV,A1,PIN,P416,BASE,read,lines,require,digest,exclusions


def audit(out):
    rc=read(out/"receipt.json")
    prep=read(HERE/"preparation.json")
    result=read(out/"result.json")
    stats=read(out/"karsilastirma.json")
    ctrl=read(out/"kontroller.json")
    goal=read(HERE/"hedefler.json")
    marker=read(out/"tarama.json")
    require(digest(PREV/"kosu_inceleme_makbuzu.json")==PIN and rc["source_run"]==prep["source_run"]==RUN.name
            and rc["preparation"]==digest(HERE/"preparation.json")==read(out/"run.json")["preparation"]==marker["preparation"]
            and rc["a1_contract_id"]==prep["a1_contract_id"]==A1 and rc["checkpoint"]==digest(out/"tarama.json")
            and rc["outputs"]["izler.jsonl"]==marker["trace_sha256"],"Makbuz")
    require(set(rc["outputs"])=={"izler.jsonl","inceleme.tsv","karsilastirma.json","kontroller.json","result.json","SONUC.md"},
            "Çıktı kümesi")
    for directory,table in ((ROOT,prep["package"]),(ROOT,prep["sources"]),(out,rc["outputs"])):
        for f,sha in table.items():
            path=(directory/f).resolve()
            require(path.is_relative_to(directory.resolve()) and digest(path)==sha,f)
    for item in (rc,prep,result):
        require(item["phase"]=="P461" and item["agent_draft"] and not any(item[k] for k in
                ("applied","training_applied","calibration_applied","production_changed","sealed_test_used")),"Deney sınırı")
    totals=result["totals"]
    require(not result["independent_evaluation"] and not result["relation_gold"] and result["role_only"]
            and rc["checks"]==len(result["checks"])==len(set(result["checks"]))==prep["inventory"]["checks"]==55
            and result["checks"]==ctrl["checks"]==marker["checks"] and ctrl==result["controls"] and not ctrl["prior_rerun"]
            and stats==result["comparison"] and rc["split_counts"]==totals and not stats["applied"] and not ctrl["applied"],"Özet")
    old={r["position"]:r for r in lines(RUN/"izler.jsonl")}
    units={u["address"]:u for r in lines(BASE) for u in r["units"]}
    data=list(lines(out/"izler.jsonl"))
    ts={t["position"]:t for t in data}
    items=goal["items"]
    rows={r["conjunction"]:r for r in result["rows"]}
    require(len(data)==len(ts)==len(old)==totals["traces"]==ctrl["retained"]==1220 and ts.keys()==old.keys()
            and len(rows)==len(result["rows"])==len(items)==totals["targets"]==5 and list(rows)==list(items),"İzler")
    require(ctrl["previous"]==read(RUN/"kontroller.json") and set(ctrl["previous_main"]+ctrl["previous_comparison"])==
            {k for k,t in ts.items() if t["assessment"]},"P460")
    blocked=exclusions()|{q["position"] for name in ("yazim","aday_eksigi")for q in read(P416/("kontrol_"+name+".json"))["rows"]}
    links={k:t["relation"]for k,t in ts.items()if t["relation"]}
    require(len(blocked)==109 and len(links)==totals["conjunctions"]==38 and
            set(links)=={k for k,t in ts.items() if t["raw"].lower() in ("veya","ve","yahut")},"Bağlaçlar")
    for k,t in ts.items():
        require({f:v for f,v in t.items() if f!="relation"}==old[k] and not t["applied"]
                and t["raw"]==units[k]["raw"] and t["kept"]==units[k]["keys"],k)
    for k,q in links.items():
        act=q["action"]
        flags=q["modes"]
        require(k==q["position"] and not q["applied"] and flags["ortak"]==bool(q["branch"])==bool(act)
                and flags["bitisik"]==bool(act and not act["gap"]) and flags["hal"]==bool(q["case"]),k)
        if not flags["hal"]:
            require(not act and not q["echo"],k)
            continue
        for name in ("left","right"):
            seq=q[name+"_keys"]
            require(seq and set(seq)<=set(ts[q[name]]["kept"]) and
                    all(json.loads(a)[2][-1][0]==q["case"] for a in seq),k)
        if not act:
            continue
        require(q["branch"]=="K18.2" and q["signals"]==["esgudum_siniri","ortak_bas_kaniti"]
                and act["keys"] and set(act["keys"])<=set(ts[act["position"]]["kept"]) and
                q["role"]=={"CASE_ACC":"belirtili_nesne","CASE_ABL":"kaynak"}[q["case"]],k)
        span=[q["left"],k,*q["prefix"],q["right"],*act["gap"],act["position"]]
        sid,idx=k.split("/")
        require(span==[f"{sid}/{j}" for j in range(int(idx)-1,int(idx)-1+len(span))]
                and not blocked.intersection(span) and len(q["prefix"])<=2 and len(act["gap"])<=3 and
                all(units[x]["complete"] and units[x]["word"] and units[x]["keys"]
                    and units[x]["group"]==units[k]["group"] for x in span),k)
        for peer in q["echo"]:
            t=links[peer["conjunction"]]
            require(q["case"]=="CASE_ACC" and t["case"]=="CASE_ABL" and bool(t["branch"])
                    and t["position"].split("/")[0]==sid and peer["keys"] and set(peer["keys"])<=set(q["left_keys"]),k)
    negative=goal["separate_predicates"][2]["position"]
    counted=goal["counted_control"][2]["position"]
    remaining=set(links)-set(items)-{negative}
    require(ctrl["negative"]["trace"]==links[negative] and ctrl["negative"]["avoided"]==bool(not links[negative]["branch"])
            and ctrl["counted"]["prior"]==ts[counted]["context"] and ctrl["counted"]["used_as_conjunction"]==(counted in links)
            and set(ctrl["remaining"])==remaining and ctrl["unscored"]==sorted(k for k in remaining if links[k]["branch"])
            and len(ctrl["unscored"])==totals["extra"],"Kontroller")
    for k,r in rows.items():
        q=links[k]
        ref=items[k]
        require(all(r[f]==v for f,v in ref.items()) and not r["applied"] and r["relation"]==q,k)
        l,c,h,v=ref["positions"]
        require(all(x["source"] in ts[x["position"]]["kept"] for x in (l,c,h,v)),k)
        case=json.loads(h["source"])[2][-1][0]
        ends=q["left"]==l["position"] and q["right"]==h["position"]
        act=q["action"]
        require(case==r["reference_case"] and r["echo_317"]==(None if not r["prior_317"] else
                any(r["prior_317"] in item["keys"] for item in q["echo"])),k)
        for m in ("hal","bitisik","ortak"):
            mode=q["modes"][m]
            hit=mode and ends and case==q["case"] and (m=="hal" or act["position"]==v["position"])
            sl=mode and q["left"]==l["position"] and l["source"] in q["left_keys"]
            sr=mode and q["right"]==h["position"] and h["source"] in q["right_keys"]
            sv=mode and m!="hal" and act["position"]==v["position"] and v["source"] in act["keys"]
            earlier=mode and ends and r["prior_317"] in q["left_keys"] if r["prior_317"] else None
            require(r["scores"][m]==dict(proposed=mode,match=hit,conflict=mode and not hit,left=sl,right=sr,
                    pair=sl and sr,verb=sv,triple=hit and sl and sr and sv,earlier=earlier),k)
    require(stats["stages"]==totals["stages"] and set(stats["patterns"])==set(goal["patterns"])
            and len(stats["patterns"])==totals["patterns"]==3 and totals["matched_patterns"]==stats["matched_patterns"],"Kalıplar")
    groups=[(stats["stages"],list(rows))]
    for text,info in stats["patterns"].items():
        keys=[k for k,r in rows.items() if r["raw"]==text]
        require(info["positions"]==keys,text)
        groups.append((info["stages"],keys))
    for case,summary in stats["by_case"].items():
        groups.append((summary,[k for k,r in rows.items()if r["reference_case"]==case]))
    for m in ("hal","bitisik","ortak"):
        require(stats["matched_patterns"][m]==sum(all(rows[k]["scores"][m]["match"] for k in g["positions"])
                for g in stats["patterns"].values()),m)
        for group,keys in groups:
            g=group[m]
            require(g["total"]==len(keys) and g["deferred"]==len(keys)-g["proposed"] and
                    all(g[f]==sum(rows[k]["scores"][m][f] is True for k in keys) for f in
                        ("proposed","match","conflict","left","right","pair","verb","triple","earlier")),m)
    with (out/"inceleme.tsv").open(encoding="utf-8-sig",newline="")as f:
        table=list(csv.reader(f,delimiter="\t"))
    require(len(table)==6 and [r[0]for r in table[1:]]==list(rows) and all(len(r)==len(table[0]) for r in table),"TSV")
    print("P461 makbuzu, beş bağlantı, üç kalıp, 38 bağlaç ve 1.220 iz doğrulandı.")


if __name__=="__main__":
    out=(HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    audit(out)
