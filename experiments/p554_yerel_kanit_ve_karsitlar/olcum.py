"""P554 · Geri kazanım, koruma ve yüklem sonuçlarını ayrı doğrula."""
from collections import Counter
import json
from experiments.p543_kontrollu_a3.dosya import export
from experiments.p548_dik_iki_yon.olcum import transition
from experiments.p553_kosul_kaniti_ve_tur.olcum import panels as prior_panels
from .hazirla import HERE,INPUT,RUN,P549,OUTPUTS,FLAGS,table,read,digest,require
from .tarama import verify_trace
from .baglanti import evaluate,counts,type_counts,verify_rows


def stats(rows):
    old=Counter(transition(w["P553"],w["selected"],w["gold"]) for w in rows)
    first=Counter(transition(w["first"],w["selected"],w["gold"]) for w in rows)
    return dict(n=len(rows),before=old["kept"]+old["loss"],after=old["kept"]+old["gain"],
        exact=old["kept"],gain=old["gain"],loss=old["loss"],other=old["other"],net=old["gain"]-old["loss"],
        P543_A=first["kept"]+first["loss"],base_gain=first["gain"],base_loss=first["loss"],
        restored=sum(v["P553"]!=v["gold"]==v["first"]==v["selected"]for v in rows),
        broad_hits=sum(v["broad"]==v["gold"] for v in rows))


def training(out,data):
    prior=table(RUN/"kontrol_146.tsv")
    saved=read(P549/"oneriler.json")["train"]
    require(len(prior)==146 and set(data)=={w["address"]for w in prior},"Kontrol adresleri")
    rows=[]
    for w in prior:
        k=w["address"]
        d=data[k]
        v=saved[k]
        g=w["gold"]
        new=d["selected"]
        require(w["first"]==d["first"]==v["first"] and d["base"]==w["selected"]
            and w["raw"]==d["raw"] and w["document"]==d["doc"] and g in v["keys"],k+" kontrol başlangıcı")
        require(all(key in v["keys"]for key in (new,d["broad"])) and
                (new==d["first"] or (d["allowed"] and any(new in p and d["first"]in p for p in v["pool"]))),
                k+" aynı çift")
        rows.append(dict(address=k,document=d["doc"],raw=d["raw"],context=w["context"],group=w["group"],
                  phrase=w["phrase"],first=d["first"],P553=d["base"],selected=new,gold=g,broad=d["broad"],
                  allowed=d["allowed"],role=d["evidence"]["group"],reason=d["evidence"]["why"],
                  change=transition(d["base"],new,g),source_changed=False))
    separate=[w for w in rows if w["group"]=="ayrı"]
    main=[w for w in rows if w["group"]=="koşul"]
    require(len(separate)==4 and len(main)==3 and stats(rows)["before"]==142 and stats(rows)["P543_A"]==138,
            "P553 koruma paydaları")
    export(out/"ayri_4.tsv",separate)
    export(out/"kontrol_146.tsv",rows)
    return {w["address"]:w for w in rows},dict(all=stats(rows),main=stats(main),separate=stats(separate),
        changes=[w["address"]for w in rows if w["selected"]!=w["P553"]],
        losses=[w["address"]for w in rows if w["change"]=="loss"],
        gains=[w["address"]for w in rows if w["change"]=="gain"])


def panels(out,data):
    # P547–P553 paneli aynı. P553'ye karşı hem anahtarı hem fiziksel diziyi ayrıca doğrula.
    prior={w["address"]:w for w in table(RUN/"panel_515.tsv")}
    result=prior_panels(out,data)
    rows=table(out/"panel_515.tsv")
    for w in rows:
        k=w["address"]
        v=prior[k]
        require(w["P552"]==v["proposal"]==data[k]["anchor"] and w["before"]==v["after"] and
                json.loads(v["ids_after"])==json.loads(w["ids_before"]),k+" P553 paneli")
        w["P553"]=v["proposal"]
    export(out/"panel_515.tsv",rows)
    result["scope_count"]=sum(any((v[k] or {}).get("scope") is not None for k in ("current","rebuild"))
                              for v in data.values())
    return result


def summarize(out,tag,tick):
    verify_trace(out,tag)
    data=read(out/"oneriler.json")
    by,c=training(out,data["train"])
    tick("P553 kontrolü ve iki başlangıçta DEV ile P225 web kimlikleri")
    pv=panels(out,data["panel"])
    tick("İki hedef, dokuz karşıt denetim, 110 sıfat-fiil ve 15 geri kazanım")
    focus=evaluate(out,data,by)
    return dict(phase="P554",source_run=RUN.name,components=read(HERE/"plan.json")["components"],
        controls=c,panel=pv,focus=focus,review="agent_draft",preserves_142=c["all"]["exact"]==142,
        preserves_489=pv["all"]["exact"]==489,rebuilds_489=pv["all"]["cold_exact"]==489,**FLAGS)


def audit(out,tag):
    proof=read(out/"receipt.json")
    result=read(out/"sonuclar.json")
    tests=read(out/"kontroller.json")["checks"]
    require(proof["phase"]==result["phase"]=="P554" and proof["source_run"]==result["source_run"]==RUN.name and
            proof["preparation"]==tag and
            proof["components"]==result["components"]==read(HERE/"plan.json")["components"] and
            all(proof[k]==result[k]==v for k,v in FLAGS.items()) and
            len(tests)==len(set(tests))==proof["checks"]==read(HERE/"preparation.json")["checks"] and
            proof["outputs"]=={f:digest(out/f)for f in OUTPUTS},"P554 makbuzu")
    verify_trace(out,tag)
    data=read(out/"oneriler.json")
    main=table(out/"takdirde_21.tsv")
    types=table(out/"tur_18.tsv")
    steps=table(out/"aday_izleri.tsv")
    checks=table(out/"kontrol_146.tsv")
    separate=table(out/"ayri_4.tsv")
    ctl=result["controls"]
    focus=result["focus"]
    verify_rows(out,data,focus)
    mapped={r["address"]:r for r in checks}
    targets={r["address"]:r for r in main}
    more={w["address"]:w for w in types}
    require(len(main)==len(targets)==21 and len(checks)==len(mapped)==146 and len(types)==len(more)==18
        and targets.keys()&mapped.keys()=={k for k,v in mapped.items()if v["group"]=="koşul"}
        and len(targets.keys()|mapped.keys())==164 and targets.keys()-mapped.keys()==more.keys()==data["added"].keys()
        and mapped.keys()==data["train"].keys(),"3 ortak, 18 ek ve 164 farklı konum")
    require(stats(checks)==ctl["all"] and stats(separate)==ctl["separate"] and
            separate==[w for w in checks if w["group"]=="ayrı"] and len(separate)==4 and
            all(w["selected"]==data["train"][k]["selected"] for k,w in mapped.items()),"146 kontrol")
    require(counts(main)==focus["all"] and counts([r for r in main if r["origin"]=="ek"])==focus["extra"]
            and counts([r for r in main if r["origin"]=="kontrol"])==focus["overlap"]
            and counts([r for r in main if r["scope_review"]=="False"])==focus["clear"]
            and type_counts(types)==focus["types"],"Bağ ve tür sayaçları")
    traces={**data["train"],**data["added"]}
    refs={w["address"]:w for w in read(INPUT/"referans.json")["targets"]}
    for k,w in targets.items():
        d=traces[k]
        require(w["selected"]==d["selected"] and w["local_ref"]==refs[k]["local"]
                and w["outer_ref"]==refs[k]["outer"] and str(w["gold"]==w["selected"])==w["key_hit"]
                and str(json.loads(w["gold"])[-1]==json.loads(w["selected"])[-1])==w["type_hit"],k+" hedef")
        if k in more:
            require(more[k]["retry"]==d["retry"]["selected"] and more[k]["selected"]==d["selected"]
                    and more[k]["gold"]==w["gold"],k+" iki başlangıç")
        for field in ("local","outer","prior"):
            hit=bool(w[field+"_ref"] and w[field+"_ref"]==w[field+"_address"] and
                     w[field+"_word"]==w[field+"_raw"])
            require(str(hit)==w[field+"_ok"] and (hit or w[field+"_path"]=="False"),k+" "+field)
    require([(v["target"],int(v["offset"]),v["raw"]) for v in steps]==
        [(k,s["offset"],s["raw"]) for k in targets for s in (traces[k]["scope"] or {}).get("events",[])],
        "Bağ izleri")
    require(sum(r["P553"]==r["selected"]==r["gold"]for r in checks)==ctl["all"]["exact"] and
        (ctl["all"]["exact"]==142)==result["preserves_142"],"142 önceki seçim")
    rows=table(out/"panel_515.tsv")
    require(len(rows)==len({r["address"]for r in rows})==515 and sum(w["before"]=="True"for w in rows)==489,
            "515 panel")
    for w in rows:
        r=data["panel"][w["address"]]
        require(w["proposal"]==r["selected"] and json.loads(w["ids_after"])==r["ids"] and
                w["cold"]==r["cold"] and json.loads(w["cold_ids"])==r["cold_ids"],w["address"]+" iki fiziksel yol")
    for col,ids,summary,flag in (("proposal","ids_after","exact","preserves_489"),
            ("cold","cold_ids","cold_exact","rebuilds_489")):
        n=sum(w["before"]=="True" and w["P553"]==w[col] and
              json.loads(w["ids_before"])==json.loads(w[ids])for w in rows)
        require(n==result["panel"]["all"][summary] and (n==489)==result[flag],summary)

    require(sum(w["preserved"]==w["cold_preserved"]=="True" for w in rows)==result["panel"]["both_exact"],
            "İki başlangıçta ortak koruma")
