"""Kapanmış gözlemleri iki tabanla karşılaştır. Hedefler kontrolün alt kümesi."""
from collections import Counter
import json
from experiments.p543_kontrollu_a3.dosya import export
from experiments.p548_dik_iki_yon.olcum import transition,panel_eval
from .hazirla import PREV,HERE,RUN,OUTPUTS,GROUPS,FLAGS,table,read,digest,require
from .tarama import verify_trace


def stats(rows):
    old=Counter(transition(w["P549"],w["selected"],w["gold"]) for w in rows)
    first=Counter(transition(w["first"],w["selected"],w["gold"]) for w in rows)
    return dict(n=len(rows),before=old["kept"]+old["loss"],after=old["kept"]+old["gain"],
        exact=old["kept"],gain=old["gain"],loss=old["loss"],other=old["other"],net=old["gain"]-old["loss"],
        P543_A=first["kept"]+first["loss"],base_gain=first["gain"],base_loss=first["loss"],
        restored=sum(v["P549"]!=v["gold"]==v["first"]==v["selected"]for v in rows),
        broad_hits=sum(v["broad"]==v["gold"] for v in rows))


def training(out,data):
    prior=table(RUN/"kontrol_146.tsv")
    focus={w["address"]:w for w in table(PREV/"oncelikli_10.tsv")}
    saved=read(RUN/"oneriler.json")["train"]
    require(len(prior)==146 and len(focus)==10 and set(data)=={w["address"]for w in prior},"Hedef adresleri")
    records=[]
    for w in prior:
        k=w["address"]
        d=data[k]
        v=saved[k]
        t=focus.get(k)
        g=w["gold"]
        require(w["first"]==d["first"]==v["first"] and d["previous"]==w["selected"]==v["selected"]
            and w["raw"]==d["raw"] and w["document"]==d["doc"] and g in v["keys"],k+" iç başlangıç")
        if t:
            require(t["P549"]==d["previous"] and t["P543_A"]==d["first"] and t["source"]==g
                    and t["context"]==w["context"],k+" P549 öncelik")
        new=d["selected"]
        require(all(key in v["keys"]for key in (new,d["broad"])) and
                (new==d["first"] or (d["allowed"] and any(new in p and d["first"]in p for p in v["pool"]))),
                k+" aynı çift")
        e=d["evidence"]
        records.append(dict(address=k,document=w["document"],group=t["group"] if t else "diğer",
            phrase=t["phrase"] if t else "",raw=w["raw"],context=w["context"],first=d["first"],P549=d["previous"],
            broad=d["broad"],selected=new,gold=g,previous_role=d["before_role"],role=e["group"],
            reason=e["why"],head=e["head"],via=" / ".join(e["via"]),support=e["support"],allowed=d["allowed"],
            root_guard=d["root_guard"],from_P549=transition(d["previous"],new,g),
            from_P543=transition(d["first"],new,g),source_changed=False))
    by={v["address"]:v for v in records}
    targets=[by[k]for k in focus]
    rest=[v for v in records if v["address"]not in focus]
    require(Counter(v["group"]for v in targets)==GROUPS and len(rest)==136 and
            stats(records)["before"]==137 and stats(targets)["before"]==2 and stats(records)["P543_A"]==138,
            "P549 koruma paydaları")
    export(out/"hedef_10.tsv",targets)
    export(out/"kontrol_146.tsv",records)
    return dict(all=stats(records),main=stats(targets),other=stats(rest),
        groups={g:stats([v for v in targets if v["group"]==g]) for g in GROUPS},
        by_role={name:stats([v for v in records if v["role"]==name]) for name in sorted({t["role"]for t in records})},
        losses=[w["address"]for w in records if w["from_P549"]=="loss"],
        gains=[w["address"]for w in records if w["from_P549"]=="gain"])


def roots(out):
    rows=[w for w in table(RUN/"hedef_27.tsv") if w["group"]=="kök"]
    require(len(rows)==4 and all(w["root_choice"]==w["broad"]==w["root_hypothesis"] and
            w["first"]==w["selected"] and w["source_changed"]=="False" for w in rows),"P549 kök kayıtları")
    export(out/"kok_4.tsv",rows)
    return dict(n=len(rows),origin="P549",recomputed=False,source_changed=False)


def panels(out,data):
    # P547–P549 aynı 515 kararı taşıyor. Sözleşme hem DEV'i hem P225 kimliklerini sınar.
    prior={w["address"]:w for w in table(RUN/"panel_515.tsv")}
    result=panel_eval(out,data)
    seq=table(out/"panel_515.tsv")
    changes=[]
    for w in seq:
        k=w["address"]
        v=prior[k]
        d=data[k]
        require(v["proposal"]==w["P547"]==d["anchor"] and v["after"]==w["before"] and
                json.loads(v["ids_after"])==json.loads(w["ids_before"]),k+" panel başlangıcı")
        cold=d["cold_evidence"] or {}
        w.update(P549=v["proposal"],cold_signal=cold.get("group",""),cold_reason=cold.get("why",""),
                 cold_deferred=d["cold_deferred"],carry=d["carry"])
        if w["same"]!="True" or w["cold"]!=v["proposal"] or w["cold_ids"]!=v["ids_after"]:
            changes.append(k)
    export(out/"panel_515.tsv",seq)
    result["changes"]=changes
    result["both_exact"]=sum(w["preserved"]==w["cold_preserved"]=="True"for w in seq)
    return result


def summarize(out,tag,tick):
    verify_trace(out,tag)
    data=read(out/"oneriler.json")
    c=training(out,data["train"])
    tick("P549 kök notları, DEV ve web anahtarları, fiziksel kimlikler")
    pv=panels(out,data["panel"])
    return dict(phase="P550",source_run=RUN.name,components=read(HERE/"plan.json")["components"],
        controls=c,panel=pv,roots=roots(out),review="agent_draft",preserves_137=c["all"]["exact"]==137,
        preserves_489=pv["all"]["exact"]==489,rebuilds_489=pv["all"]["cold_exact"]==489,**FLAGS)


def audit(out,tag):
    proof=read(out/"receipt.json")
    result=read(out/"sonuclar.json")
    tests=read(out/"kontroller.json")["checks"]
    require(proof["phase"]==result["phase"]=="P550" and proof["source_run"]==result["source_run"]==RUN.name and
            proof["preparation"]==tag and
            proof["components"]==result["components"]==read(HERE/"plan.json")["components"] and
            all(proof[k]==result[k]==v for k,v in FLAGS.items()) and
            len(tests)==len(set(tests))==proof["checks"]==read(HERE/"preparation.json")["checks"] and
            proof["outputs"]=={f:digest(out/f)for f in OUTPUTS},"P550 makbuzu")
    verify_trace(out,tag)
    data=read(out/"oneriler.json")
    main=table(out/"hedef_10.tsv")
    checks=table(out/"kontrol_146.tsv")
    ctl=result["controls"]
    mapped={r["address"]:r for r in checks}
    require(len(checks)==len(mapped)==146 and len(main)==len({v["address"]for v in main})==10
            and all(mapped[r["address"]]==r for r in main) and stats(checks)==ctl["all"] and
            stats(main)==ctl["main"] and Counter(r["group"]for r in main)==GROUPS,"10 ve 146")
    require(all(v["source_changed"]=="False" and v["selected"]==data["train"][k]["selected"] and
        v["broad"]==data["train"][k]["broad"]for k,v in mapped.items()),"Seçim denetimi")
    require(sum(r["P549"]==r["selected"]==r["gold"]for r in checks)==ctl["all"]["exact"] and
        (ctl["all"]["exact"]==137)==result["preserves_137"] and len(table(out/"kok_4.tsv"))==4,"137 eski seçim")
    rows=table(out/"panel_515.tsv")
    require(len(rows)==len({r["address"]for r in rows})==515 and sum(w["before"]=="True"for w in rows)==489,
            "515 panel")
    for w in rows:
        r=data["panel"][w["address"]]
        require(w["proposal"]==r["selected"] and json.loads(w["ids_after"])==r["ids"] and
                w["cold"]==r["cold"] and json.loads(w["cold_ids"])==r["cold_ids"],w["address"]+" iki fiziksel yol")
    for col,ids,summary,flag in (("proposal","ids_after","exact","preserves_489"),
            ("cold","cold_ids","cold_exact","rebuilds_489")):
        n=sum(w["before"]=="True" and w["P549"]==w[col] and
              json.loads(w["ids_before"])==json.loads(w[ids])for w in rows)
        require(n==result["panel"]["all"][summary] and (n==489)==result[flag],summary)
