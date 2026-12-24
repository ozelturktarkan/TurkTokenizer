"""Seçim izleri kapandıktan sonra kaynak ve ajan desteğini ayrı say."""
from collections import Counter,defaultdict
from experiments.p463_yerel_bag.olcum import tsv
from experiments.p483_kok_taniklari.olcum import metrics
from experiments.p480_coklu_yol_kaniti.bag import parse,tags
from .hazirla import HERE,RUN,read,require,lines
from .dosya import save


def source_state(source,keys,paths):
    if not source:
        return "kaynak tanımsız"
    if source in paths:
        return "kaynak destekli"
    if "UNSUPPORTED:" in source:
        return "kaynak etiketi desteklenmiyor"
    if source not in keys:
        return "kaynak adayı yok"
    return "kaynak adayı var, destek dışı"


def difference(a,b):
    if a==b:
        return "aynı anahtar"
    sa,sb=tags(a),tags(b)
    if sa[-1:]==("CONV_KEN",) and sb[-2:]==("TAM_AOR","CONV_KEN"):
        return "geniş zaman ve -ken"
    if {sa[-1:],sb[-1:]}=={("CONV_KEN",),("COP_WHILE",)}:
        return "ek fiil ve -ken"
    if ((sa[-1:]==("CONV_MADAN",) and sb[-2:]==("VN_MA","CASE_ABL")) or
            (sb[-1:]==("CONV_MADAN",) and sa[-2:]==("VN_MA","CASE_ABL"))):
        return "-madan ve eylem adı"
    if ("TAM_OPT" in sa)!=("TAM_OPT" in sb):
        return "istek kipi"
    if sa==sb:
        return "aynı ek etiketleri, farklı anahtar"
    if parse(a)[:2]==parse(b)[:2]:
        return "diğer ek farkı"
    return "diğer kök veya tür farkı"


def count(rows,mode):
    result={f:sum(r[mode][f] for r in rows) for f in ("one","multi","preferred","source")}
    for field in ("one","preferred","source","root_support"):
        result[field+"_loss"]=[f"P{r['package']} · {r['position']}" for r in rows
            if r["old"][field] and not r[mode][field]]
    result["changed"]=sum(r[mode]["paths"]!=r["old"]["paths"] for r in rows)
    return result


def rows_tsv(out,name,rows,fields):
    tsv(out/(name+".tsv"),fields,[[row[f] for f in fields] for row in rows])


def summarize(out,checks):
    goal=read(HERE/"hedefler.json")
    bank={(v["package"],v["position"]):v for v in lines(out/"izler.jsonl")}
    entries={(v["package"],v["position"]):v for d in lines(out/"birimler.jsonl") for v in d["entries"]}
    targets={(q["package"],q["position"]) for q in goal["questions"]}
    rows,sources,hits=[],[],[]
    grouped=defaultdict(list)
    for q in goal["questions"]:
        k=q["package"],q["position"]
        v=bank[k]
        require(q["raw"]==v["raw"] and q["observed"]==v["branch"],k)
        path=q["source"]
        r=dict(q,kind=v["kind"],note=v["note"],local=v["local"],choice=v["choice"],
               left=v["left"],right=v["right"],side=v["side"])
        for mode,keys in (("old",v["old"]),("local_only",v["local"] or v["old"]),("full",v["full"])):
            score=metrics(q,keys)
            if mode=="old":
                require(score==q["baseline"],k)
            score["root_support"]=bool(path and (score["one"] or score["multi"]) and
                                       any(parse(path)[:2]==parse(x)[:2] for x in keys))
            r[mode]=score
        r["witnesses"]={side:len(data) for side,data in v["groups"].items()}
        rows.append(r)
        grouped[k[1]].append(r)
        if r["old"]["one"] or r["old"]["multi"]:
            states={m:source_state(path,entries[k]["keys"],v[m]) for m in ("old","full")}
            diff=" | ".join(sorted({difference(path,x) for x in v["old"]})) if states["old"]=="kaynak adayı var, destek dışı" else ""
            sources.append(dict(package=k[0],position=k[1],raw=v["raw"],branch=q["branch"],before=states["old"],
                after=states["full"],difference=diff,source=path,previous=v["old"],paths=v["full"]))
    for k,v in bank.items():
        for side,proof in v["groups"].items():
            hits.extend(dict(package=k[0],target=k[1],kind=v["kind"],side=side,**x) for x in proof)
    controls=[r for r in rows if r["group"]=="korunan"]
    main=[r for r in rows if r["group"]=="çoklu"]
    gaps=[r for r in rows if r["status"]!="uyum"]
    pairs=[dict(position=pos,raw=qs[0]["raw"],same=all(set(qs[0][m]["paths"])==set(qs[1][m]["paths"])
            for m in ("old","local_only","full"))) for pos,qs in grouped.items() if len(qs)==2]
    extra=[v for k,v in bank.items() if k not in targets and v["old"]!=v["full"]]
    rivals=[dict(package=k[0],position=k[1],raw=v["raw"],case=v["case"],proposal=v["proposal"],
                 hint=v["hint"],old=v["old"],full=v["full"]) for k,v in bank.items() if v["proposal"] or v["hint"]]
    totals=dict(questions=len(rows),addresses=len(grouped),traces=len(bank),units=len({k for n,k in bank}),
        paired=len(pairs),divergent=sum(not x["same"] for x in pairs),extra_changed=len(extra),unresolved=len(gaps),
        witnesses=len(hits),source_before=dict(Counter(r["before"] for r in sources)),
        source_after=dict(Counter(r["after"] for r in sources)),
        differences=dict(Counter(r["difference"] for r in sources if r["difference"])),
        **{name:{m:count(rs,m) for m in ("old","local_only","full")}
           for name,rs in (("all_rows",rows),("main",main),("controls",controls))})
    require(totals["source_before"]==goal["source_counts"],"P483 kaynak desteği")
    fields=["package","position","raw","branch","status","kind","left","right","witnesses","note","local","choice",
            "source","preferred","old","local_only","full"]
    for name,data in (("inceleme",rows),("coklu",main),("kontroller",controls),("acik",gaps)):
        rows_tsv(out,name,data,fields)
    rows_tsv(out,"taniklar",hits,["package","target","kind","side","sid","document","position","raw","left","right"])
    rows_tsv(out,"kaynak",sources,list(sources[0]))
    rows_tsv(out,"rakipler",rivals,list(rivals[0]))
    rows_tsv(out,"yan_etkiler",extra,["package","position","raw","branch","old","full","note"])
    comparison=dict(totals=totals,paired=pairs,extra=extra,rivals=rivals,sources=sources,applied=False)
    save(out/"karsilastirma.json",comparison)
    save(out/"kontroller.json",dict(rows=controls,unresolved=gaps,checks=checks,excluded=goal["excluded"],
        active=goal["active"],controls=goal["controls"],applied=False))
    return dict(phase="P484",source_run=RUN.name,totals=totals,checks=checks,rows=rows,controls=controls,
        comparison=comparison,agent_draft=True,relation_gold=False,independent_evaluation=False,
        applied=False,training_applied=False,calibration_applied=False,production_changed=False,sealed_test_used=False)
