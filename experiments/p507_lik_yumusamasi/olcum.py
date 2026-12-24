"""Kapanmış fiziksel izleri P506'nın seçim ve alternatifleriyle karşılaştır."""
from collections import Counter
import csv
import gzip
import io
import json
from .bag import key
from .dosya import atomic,save
from .hazirla import RUN,read,require,rows,focus

TRACE_COLS=["address","raw","scope","chosen","matches","original","analysis","mid","record","partner",
            "base","suffix","input","output","rest","next_char","cut","rules","lemma","ids","flags",
            "tier","view","reason"]


def export(out,name,items,fields=None):
    stream=io.StringIO(newline="")
    writer=csv.DictWriter(stream,fieldnames=fields or list(items[0]),delimiter="\t",lineterminator="\n")
    writer.writeheader()
    writer.writerows(items)
    atomic(out/name,"\ufeff"+stream.getvalue())


def state(matches,selected):
    if selected in matches:
        return "kayıtlı seçim"
    return "yalnız başka aday" if matches else "eşleşme yok"


def compare(row,nodes,traces,main):
    addr,raw=row["address"],row["raw"]
    scope="hedef" if main else "kontrol"
    selected,goal=row["previous"],row["target"]
    before={(k,h["view"]) for k,v in nodes.items() for h in v["links"] if h["tier"]!="özel"}
    extra={(t["original"],t["view"]) for t in traces if t["view"] and t["tier"] in ("dar","geniş")}
    after=before|extra
    old={k for k,v in before if v==goal}
    new={k for k,v in after if v==goal}
    old_alt=sorted(old-{selected})
    new_alt=sorted(new-{selected})
    require((selected in old)==(row["aligned"]=="True") and len(old_alt)==int(row["other_matches"])
            and (selected not in old and bool(old_alt))==(row["other_only"]=="True")
            and (selected in nodes if selected else not nodes) and goal not in nodes,addr)
    witnesses=[]
    for t in traces:
        witnesses.append(dict(address=addr,raw=raw,scope=scope,chosen=t["original"]==selected,
            matches=t["view"]==goal,**{k:key(v) if isinstance(v,list) else v for k,v in t.items()}))
    hit=[t for t in traces if t["original"]==selected and t["view"]==goal]
    rec=dict(scope=scope,address=addr,raw=raw,group=row["group"],document=row["document"],
        root=row["root"],pos=row["pos"],before=state(old,selected),after=state(new,selected),
        selected_before=selected in old,selected_after=selected in new,added_selected=selected in new-old,
        old_alts=len(old_alt),new_alts=len(new_alt),added_alts=len(new-old-{selected}),
        match_changed=old!=new,alt_changed=old_alt!=new_alt,views_added=len(after-before),
        any_change=before!=after,prior_lost=bool(before-after),candidates=len(nodes),
        visible=bool(selected) and selected in nodes,raw_exact=goal in nodes,
        evidence=" | ".join(sorted({t["record"]+" → "+t["partner"] for t in hit})),
        stem=" | ".join(sorted({t["lemma"] for t in hit})),rest=" | ".join(sorted({t["rest"] for t in hit})),
        records=len(traces),old_reason=row["reason"],context=row["context"],source=row["source"],old=row["old"],
        old_keys=key(old_alt),new_keys=key(new_alt),added_views=key(sorted(after-before)),
        target=goal,previous=selected)
    return rec,witnesses


def counts(items):
    def n(k):
        return sum(bool(r[k]) for r in items)
    return dict(n=len(items),before=n("selected_before"),after=n("selected_after"),
                other_before=sum(r["before"]=="yalnız başka aday" for r in items),
                other_after=sum(r["after"]=="yalnız başka aday" for r in items),
                before_any=sum(r["before"]!="eşleşme yok" for r in items),
                after_any=sum(r["after"]!="eşleşme yok" for r in items),
                new_selected=n("added_selected"),changed=n("match_changed"),alt_changed=n("alt_changed"),
                any_change=n("any_change"),lost=n("prior_lost"),visible=n("visible"),
                raw_exact=n("raw_exact"),empty=sum(not r["candidates"] for r in items))


def summarize(out,checks):
    data=read(out/"girdiler.json")
    base=read(RUN/"girdiler.json")["forms"]
    main=focus()
    records=rows()
    with gzip.open(out/"izler.jsonl.gz","rb") as f:
        traced=[json.loads(line) for line in f]
    require(len(traced)==91 and {v["address"]:v["raw"] for v in traced}==
            {v["address"]:v["raw"] for v in records},"Adresler")
    merged=[]
    traces=[]
    for row in records:
        raw=row["raw"]
        result,paths=compare(row,base[raw]["nodes"],data["forms"][raw]["traces"],row["address"] in main)
        merged.append(result)
        traces.extend(paths)
    targets=[r for r in merged if r["scope"]=="hedef"]
    controls=[r for r in merged if r["scope"]=="kontrol"]
    changes=[r for r in merged if r["any_change"]]
    require(len(targets)==7 and len(controls)==84,"7 + 84")
    for name,batch in (("konumlar_91",merged),("hedef_7",targets),("kontrol_84",controls),("degisenler",changes)):
        export(out,name+".tsv",batch,list(merged[0]))
    export(out,"fiziksel_izler.tsv",traces,TRACE_COLS)
    export(out,"ek_ciftleri.tsv",[dict(v,inputs=" | ".join(v["inputs"])) for v in data["pairs"].values()])
    scope={k:counts(batch) for k,batch in (("hedef",targets),("kontrol",controls),("sinir",[
           r for r in merged if r["group"]=="sinir"]))}
    groups={g:counts([r for r in controls if r["group"]==g])
            for g in ("sinir","uyusmazlik","tur","bos")}
    totals=dict(**counts(merged),traces=len(traces),pairs=len(data["pairs"]),forms=len(data["forms"]),
                documents=len({v["document"] for v in merged}),roots=len({v["root"] for v in merged}))
    require(totals["before"]==43 and totals["other_before"]==7 and totals["visible"]==70
            and not totals["raw_exact"] and not totals["lost"],"P506 başlangıcı")
    prior=read(RUN/"kontroller.json")
    save(out/"kontroller.json",dict(checks=checks,applied=False,
        main=sorted(main),controls=sorted(v["address"] for v in controls),
        changed_matches=[v["address"] for v in controls if v["match_changed"]],
        changed_views=[v["address"] for v in controls if v["any_change"]],
        **{k:prior[k] for k in ("excluded","typed","contrast","conflicts")}))
    def brief(v):
        return {k:v[k] for k in ("address","raw","before","after","evidence","rest","added_alts","views_added","match_changed")}
    return dict(phase="P507",source_run=RUN.name,checks=checks,totals=totals,scope=scope,groups=groups,
        main=[brief(v) for v in targets],control_changes=[brief(v) for v in controls if v["any_change"]],
        reasons=dict(Counter(v["reason"] for v in traces)),independent_evaluation=False,agent_draft=True,
        applied=False,model_scored=False,network_used=False,labels_changed=False,
        production_changed=False,training_applied=False,calibration_applied=False,sealed_test_used=False)
