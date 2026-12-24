"""Yalnız saklanmış P460 kayıtlarını ve makbuzlarını denetle."""
import csv
if __package__:
    from .hazirla import HERE,ROOT,RUN,PREV,A1,PIN,P416,BASE,read,lines,require,digest
else:
    from hazirla import HERE,ROOT,RUN,PREV,A1,PIN,P416,BASE,read,lines,require,digest


def audit(out):
    rc=read(out/"receipt.json")
    prep=read(HERE/"preparation.json")
    result=read(out/"result.json")
    stats=read(out/"karsilastirma.json")
    ctrl=read(out/"kontroller.json")
    goal=read(HERE/"hedefler.json")
    resume=prep["resume"]
    source=HERE/"runs"/resume["run"]
    require(rc["resume"]==resume and source.resolve().parent==(HERE/"runs").resolve()
            and source.resolve()!=out.resolve() and read(source/"run.json")["preparation"]==resume["preparation"]
            and digest(source/"izler.jsonl")==resume["trace_sha256"]==rc["outputs"]["izler.jsonl"]
            and result["checks"]==resume["checks"] and not resume["tests_repeated"]
            and not resume["scan_repeated"] and resume["traces"]==1220,"Tarama ve devam makbuzları")
    require(digest(PREV/"kosu_inceleme_makbuzu.json")==PIN and rc["source_run"]==prep["source_run"]==RUN.name
            and rc["preparation"]==digest(HERE/"preparation.json")==read(out/"run.json")["preparation"]
            and rc["a1_contract_id"]==prep["a1_contract_id"]==A1,"Makbuz")
    require(set(rc["outputs"])=={"izler.jsonl","inceleme.tsv","karsilastirma.json","kontroller.json","result.json","SONUC.md"},
            "Çıktı kümesi")
    for directory,table in ((ROOT,prep["package"]),(ROOT,prep["sources"]),(out,rc["outputs"])):
        for f,sha in table.items():
            path=(directory/f).resolve()
            require(path.is_relative_to(directory.resolve()) and digest(path)==sha,f)
    for item in (rc,prep,result):
        require(item["phase"]=="P460" and item["agent_draft"] and not any(item[k] for k in
                ("applied","training_applied","calibration_applied","production_changed","sealed_test_used")),"Deney sınırı")
    require(not result["independent_evaluation"] and not result["semantic_gold"] and
            rc["checks"]==len(result["checks"])==len(set(result["checks"]))==52
            and result["checks"]==ctrl["checks"] and ctrl==result["controls"] and not ctrl["prior_rerun"]
            and stats==result["comparison"] and rc["split_counts"]==result["totals"]
            and not stats["applied"] and not ctrl["applied"],"Özet")
    old={r["position"]:r for r in lines(RUN/"izler.jsonl")}
    units={u["address"]:u for r in lines(BASE) for u in r["units"]}
    data=list(lines(out/"izler.jsonl"))
    ts={t["position"]:t for t in data}
    totals=result["totals"]
    items=goal["items"]
    rows={r["position"]:r for r in result["rows"]}
    require(len(data)==len(ts)==len(old)==totals["traces"]==1220 and ts.keys()==old.keys()
            and len(rows)==len(result["rows"])==len(items)==19 and list(rows)==list(items)
            and {k for k,t in ts.items() if t["assessment"]}==set(items),"İzler")
    frozen=read(RUN/"kontroller.json")
    require(ctrl["prior"]==frozen and ctrl["kept"]==1220 and ctrl["preserved_common"]==goal["keep_common"]
            and ctrl["prior_pairs"]==goal["keep_pairs"] and ctrl["prior_extra"]==goal["wide_added"]
            and ctrl["prior_open"]==goal["open_wide"],"P459 koruma")
    blocked=set(frozen["other_controls"]+goal["separate"]+[goal["genitive_control"]])
    blocked.update(q["position"] for name in ("yazim","aday_eksigi")for q in read(P416/("kontrol_"+name+".json"))["rows"])
    require(len(blocked)==109 and not blocked.intersection(rows),"Ayrı kontrol adresleri")
    events=stats["events"]
    require(events=={k:t["context"] for k,t in ts.items() if t["context"]},"Bağlam izleri")
    texts=read(HERE/"girdiler.json")
    def sid(k):
        return k.split("/")[0]
    def content(k):
        return texts[sid(k)].replace("I","ı").replace("İ","i").lower()
    targets=set(rows)|{r["left"]for r in items.values()}
    for k,t in ts.items():
        q=old[k]
        require(not t["applied"] and t["raw"]==q["raw"]==units[k]["raw"]
                and t["kept"]==q["kept"]==units[k]["keys"] and t["scope"]==q["scope"]
                and t["outer"]==q["outer"] and t["prior_common"]==q["common"],k)
        if k in events:
            span=events[k]["span"]
            require(k in span and not (targets|blocked).intersection(span)
                    and all(x in ts and units[x]["complete"] and units[x]["keys"] and sid(x)==sid(k)
                            and units[x]["group"]==units[k]["group"] for x in span),k)
    for k in goal["keep_matches"]+goal["prior_extras"]:
        require(ts[k]["prior_common"] and k not in rows,k)
    for k,v in frozen["numeric"].items():
        require(len(v["previous"])==3 and set(v["previous"])<=set(ts[k]["kept"]),k)
    require(len(frozen["separate"])==2 and all(t["outer_ok"] and t["scope_ok"] for t in frozen["separate"])
            and not ts[goal["genitive_control"]]["prior_common"],"Dış baş ve ilgi")
    modes=("yerel","ortak","siklik_haric","kosut_haric","sayilan_haric","adlar_haric","esgudum_haric")
    labels={"olcu","teknik_kayit","siklik","ertele","kapsam_disi"}
    for k,r in rows.items():
        a=ts[k]["assessment"]
        l=items[k]["left"]
        require(all(r[f]==v for f,v in a.items()) and r["group"]==items[k]["group"] and
                a["pair"]["position"]==k and a["pair"]["left"]==l==old[k]["left"] and
                r["prior_common"]==old[k]["modes"]["ortak"]["branch"] and
                r["prior_wide"]==old[k]["modes"]["genis"]["branch"] and l not in blocked
                and items[k]["source"] in ts[k]["kept"] and items[k]["left_source"] in ts[l]["kept"],k)
        refs=r["evidence"]
        for kind,positions in refs.items():
            require(len(positions)==len(set(map(content,positions))) and all(x not in blocked and x in ts
                    and content(x)!=content(k) for x in positions),k)
            if kind in ("siklik","kosut_ad","sayilan_ad"):
                require(all(events[x]["kind"]==kind and events[x]["lemma"]==a["pair"]["lemma"] for x in positions),k)
            else:
                require(all(x in goal["focus"] for x in positions),k)
        sites={sid(x)for g in refs.values() for x in g}
        require(set(r["stages"])==set(r["removed"])==set(modes) and not r["removed"]["ortak"] and
                all(v["sense"] in labels for v in r["stages"].values()) and
                sites==set(r["without_sentence"])==set(r["removed"]["yerel"]) and
                all(set(g)<=sites for g in r["removed"].values()),k)
        require(r["changed"]==sorted(s for s,z in r["without_sentence"].items()
                                     if z["sense"]!=r["stages"]["ortak"]["sense"]),k)
        for m,roles in (("siklik_haric",["siklik"]),("kosut_haric",["kosut_ad"]),("sayilan_haric",["sayilan_ad"]),
                        ("adlar_haric",["kosut_ad","sayilan_ad"]),("esgudum_haric",["esgudum"])):
            require(set(r["removed"][m])=={sid(x) for role in roles for x in refs[role]},k)
        require(r["stages"]["adlar_haric"]["sense"]!="teknik_kayit",k)
        if r["stages"]["ortak"]["sense"]=="teknik_kayit":
            require(bool(refs["kosut_ad"] or refs["sayilan_ad"]) and a["pair"]["temporal"],k)
    main=goal["focus"]
    require(len(main)==11 and len(goal["comparison"])==8 and set(main+goal["comparison"])==set(items)
            and {k for k,r in rows.items() if r["group"]=="ana"}==set(main)
            and totals["main_stages"]==stats["groups"]["ana"] and totals["other_stages"]==stats["groups"]["karsilastirma"]
            and totals["technical"]==sorted(k for k in main if rows[k]["stages"]["ortak"]["sense"]=="teknik_kayit")
            and totals["sensitive"]==len(stats["changed"]) and stats["changed"]=={k:rows[k]["changed"]for k in main if rows[k]["changed"]},
            "11 ana ve sekiz karşılaştırma")
    for name,field in (("ana","focus"),("karsilastirma","comparison"),("onceki_ortak","keep_common"),
                       ("onceki_ek","wide_added"),("onceki_acik","open_wide")):
        for m in modes:
            require(stats["groups"][name][m]=={label:sum(rows[k]["stages"][m]["sense"]==label for k in goal[field])
                    for label in labels},name)
    for m in modes[0:1]+modes[2:]:
        require(stats["affected"][m]==sorted(k for k in main if rows[k]["stages"][m]["sense"]!=rows[k]["stages"]["ortak"]["sense"]),m)
    with (out/"inceleme.tsv").open(encoding="utf-8-sig",newline="")as f:
        table=list(csv.reader(f,delimiter="\t"))
    require(len(table)==20 and all(len(r)==len(table[0])for r in table) and [r[1]for r in table[1:]]==list(items),"TSV")
    print("P460 makbuzu, 11 ana ve sekiz karşılaştırma konumu, dayanaklar ve 1.220 iz doğrulandı.")


if __name__=="__main__":
    out=(HERE/"runs"/(HERE/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()).resolve()
    require(out.parent==HERE/"runs","Koşu yolu")
    audit(out)
