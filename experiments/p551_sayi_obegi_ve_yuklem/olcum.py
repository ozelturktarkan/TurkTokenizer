"""Öneriler kapandıktan sonra yüklem, hedef türü ve fiziksel yolları ayrı karşılaştır."""
from collections import Counter
import json
from experiments.p543_kontrollu_a3.dosya import export
from experiments.p548_dik_iki_yon.olcum import transition
from experiments.p550_bildirim_ve_ortak_bas.olcum import panels as prior_panels
from .hazirla import PREV,HERE,RUN,P549,OUTPUTS,FLAGS,table,read,digest,require
from .tarama import verify_trace
from .baglanti import evaluate,counts


def stats(rows):
    old=Counter(transition(w["P550"],w["selected"],w["gold"]) for w in rows)
    first=Counter(transition(w["first"],w["selected"],w["gold"]) for w in rows)
    return dict(n=len(rows),before=old["kept"]+old["loss"],after=old["kept"]+old["gain"],
        exact=old["kept"],gain=old["gain"],loss=old["loss"],other=old["other"],net=old["gain"]-old["loss"],
        P543_A=first["kept"]+first["loss"],base_gain=first["gain"],base_loss=first["loss"],
        restored=sum(v["P550"]!=v["gold"]==v["first"]==v["selected"]for v in rows),
        broad_hits=sum(v["broad"]==v["gold"] for v in rows))


def training(out,data):
    prior=table(RUN/"kontrol_146.tsv")
    focus={w["address"]:w for w in table(PREV/"inceleme_7.tsv")}
    saved=read(P549/"oneriler.json")["train"]
    require(len(prior)==146 and len(focus)==7 and set(data)=={w["address"]for w in prior},"Hedef adresleri")
    records=[]
    for w in prior:
        k=w["address"]
        d=data[k]
        v=saved[k]
        t=focus.get(k)
        g=w["gold"]
        require(w["first"]==d["first"]==v["first"] and d["previous"]==d["prior"]==w["selected"]
            and w["raw"]==d["raw"] and w["document"]==d["doc"] and g in v["keys"],k+" iç başlangıç")
        if t:
            require(t["P550"]==d["previous"] and t["P543_A"]==d["first"] and t["gold"]==g
                    and t["context"]==w["context"],k+" P550 incelemesi")
        new=d["selected"]
        require(all(key in v["keys"]for key in (new,d["broad"])) and
                (new==d["first"] or (d["allowed"] and any(new in p and d["first"]in p for p in v["pool"]))),
                k+" aynı çift")
        e=d["evidence"]
        group="koşul" if w["role"]=="koşul" else "ayrı" if w["selected"]!=g else "diğer"
        require((group=="koşul")==bool(d["link"]) and (group!="diğer")==bool(t),k+" kapsam")
        records.append(dict(address=k,document=w["document"],group=group,phrase=t["phrase"] if t else "",
            raw=w["raw"],context=w["context"],first=d["first"],P550=d["previous"],broad=d["broad"],
            selected=new,gold=g,previous_role=d["before_role"],role=e["group"],reason=e["why"],
            head=e["head"],via=" / ".join(e["via"]),support=e["support"],allowed=d["allowed"],
            root_guard=d["root_guard"],from_P550=transition(d["previous"],new,g),
            from_P543=transition(d["first"],new,g),source_changed=False))
    by={v["address"]:v for v in records}
    separate=[by[k] for k in focus if by[k]["group"]=="ayrı"]
    rest=[w for w in records if w["group"]=="diğer"]
    targets=evaluate(out,data,by)
    require(len(targets)==3 and len(separate)==4 and len(rest)==139 and stats(records)["before"]==142
            and stats(targets)["before"]==3 and stats(records)["P543_A"]==138,"P550 koruma paydaları")
    export(out/"ayri_4.tsv",separate)
    export(out/"kontrol_146.tsv",records)
    return dict(all=stats(records),main=stats(targets),other=stats(rest),separate=stats(separate),
        links=counts(targets),losses=[w["address"]for w in records if w["from_P550"]=="loss"],
        gains=[w["address"]for w in records if w["from_P550"]=="gain"],
        outside_changes=[w["address"]for w in records if w["group"]!="koşul" and w["P550"]!=w["selected"]])


def panels(out,data):
    # P547–P550 paneli aynı. P550'ye karşı hem anahtarı hem fiziksel diziyi ayrıca doğrula.
    prior={w["address"]:w for w in table(RUN/"panel_515.tsv")}
    result=prior_panels(out,data)
    rows=table(out/"panel_515.tsv")
    for w in rows:
        k=w["address"]
        v=prior[k]
        require(w["P549"]==v["proposal"]==data[k]["anchor"] and w["before"]==v["after"] and
                json.loads(v["ids_after"])==json.loads(w["ids_before"]),k+" P550 paneli")
        w["P550"]=v["proposal"]
    export(out/"panel_515.tsv",rows)
    return result


def summarize(out,tag,tick):
    verify_trace(out,tag)
    data=read(out/"oneriler.json")
    c=training(out,data["train"])
    tick("DEV ve web paneli · iki başlangıç, kanonik anahtarlar ve fiziksel kimlikler")
    pv=panels(out,data["panel"])
    return dict(phase="P551",source_run=RUN.name,components=read(HERE/"plan.json")["components"],
        controls=c,panel=pv,review="agent_draft",preserves_142=c["all"]["exact"]==142,
        preserves_489=pv["all"]["exact"]==489,rebuilds_489=pv["all"]["cold_exact"]==489,**FLAGS)


def audit(out,tag):
    proof=read(out/"receipt.json")
    result=read(out/"sonuclar.json")
    tests=read(out/"kontroller.json")["checks"]
    require(proof["phase"]==result["phase"]=="P551" and proof["source_run"]==result["source_run"]==RUN.name and
            proof["preparation"]==tag and
            proof["components"]==result["components"]==read(HERE/"plan.json")["components"] and
            all(proof[k]==result[k]==v for k,v in FLAGS.items()) and
            len(tests)==len(set(tests))==proof["checks"]==read(HERE/"preparation.json")["checks"] and
            proof["outputs"]=={f:digest(out/f)for f in OUTPUTS},"P551 makbuzu")
    verify_trace(out,tag)
    data=read(out/"oneriler.json")
    main=table(out/"takdirde_3.tsv")
    separate=table(out/"ayri_4.tsv")
    steps=table(out/"sayi_ve_yuklem.tsv")
    checks=table(out/"kontrol_146.tsv")
    ctl=result["controls"]
    mapped={r["address"]:r for r in checks}
    require(len(checks)==len(mapped)==146 and len(main)==len({v["address"]for v in main})==3
        and len(separate)==len({v["address"]for v in separate})==4 and stats(checks)==ctl["all"]
        and stats(main)==ctl["main"] and stats(separate)==ctl["separate"] and counts(main)==ctl["links"]
        and stats([w for w in checks if w["group"]=="diğer"])==ctl["other"],"3 + 4 + 139")
    require(all(mapped[r["address"]]==r and r["group"]=="ayrı" and r["P550"]!=r["gold"] for r in separate)
        and all(r["group"]=="koşul" and all(r[k]==v for k,v in mapped[r["address"]].items()) for r in main),
        "Kontrol alt kümeleri")
    require(all(v["source_changed"]=="False" and v["selected"]==data["train"][k]["selected"] and
        v["broad"]==data["train"][k]["broad"]for k,v in mapped.items()),"Seçim denetimi")
    require(sum(r["P550"]==r["selected"]==r["gold"]for r in checks)==ctl["all"]["exact"] and
        (ctl["all"]["exact"]==142)==result["preserves_142"],"142 eski seçim")
    require([(v["target"],int(v["offset"]),v["raw"],v["action"]) for v in steps]==
        [(r["address"],s["offset"],s["raw"],s["action"]) for r in main
          for s in data["train"][r["address"]]["link"]["steps"]],"Sayı ve yüklem izleri")
    for r in main:
        link=data["train"][r["address"]]["link"]
        hit=r["actual_address"]==r["expected_address"] and r["predicate"]==r["expected"]
        require(r["predicate"]==link["predicate"] and str(hit)==r["anchor_ok"] and
            str(hit and r["source_path"] in link["finite_keys"])==r["path_ok"] and
            str(r["selected"]==r["gold"])==r["target_ok"] and
            str(all(r[f]=="True" for f in ("boundary_ok","span_ok","path_ok")))==r["link_ok"],"Yüklem bağı")
    rows=table(out/"panel_515.tsv")
    require(len(rows)==len({r["address"]for r in rows})==515 and sum(w["before"]=="True"for w in rows)==489,
            "515 panel")
    for w in rows:
        r=data["panel"][w["address"]]
        require(w["proposal"]==r["selected"] and json.loads(w["ids_after"])==r["ids"] and
                w["cold"]==r["cold"] and json.loads(w["cold_ids"])==r["cold_ids"],w["address"]+" iki fiziksel yol")
    for col,ids,summary,flag in (("proposal","ids_after","exact","preserves_489"),
            ("cold","cold_ids","cold_exact","rebuilds_489")):
        n=sum(w["before"]=="True" and w["P550"]==w[col] and
              json.loads(w["ids_before"])==json.loads(w[ids])for w in rows)
        require(n==result["panel"]["all"][summary] and (n==489)==result[flag],summary)

    require(sum(w["preserved"]==w["cold_preserved"]=="True" for w in rows)==result["panel"]["both_exact"],
            "İki başlangıçta ortak koruma")
