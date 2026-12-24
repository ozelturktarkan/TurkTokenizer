"""P555 gerileme denetimi ve P556 toplu ölçümünü ayrı sakla."""
import json
from collections import Counter
from experiments.p555_soru_parcacigi_ve_yuklem.olcum import training,panels,stats
from experiments.p555_soru_parcacigi_ve_yuklem.baglanti import evaluate,verify_rows,counts,type_counts
from .hazirla import HERE,INPUT,RUN,OUTPUTS,FLAGS,table,read,digest,require
from .tarama import verify_trace
from .olcek import calculate,by,score,COHORTS,ARMS
from .bag import FORMS


def compare(out,data,sweep):
    controls=by(table(RUN/"kontrol_146.tsv"))
    known=by(table(out/"koruma_22.tsv"))
    addresses={k for k,w in data["train"].items()if w["scope"] is not None}
    require(addresses==known.keys()&controls.keys() and len(addresses)==3,
            "Kontroldeki koşul adresleri")
    current=by(table(out/"kontrol_146.tsv"))
    require(controls.keys()==current.keys(),"P555 kontrol grubu")
    old=by(table(RUN/"panel_515.tsv"))
    panel=by(table(out/"panel_515.tsv"))
    require(old.keys()==panel.keys()==data["panel"].keys(),"P555 panel grubu")
    # Birlikte kolu yalnız daha önce koşul kapsamına girmiş aynı çiftte öneri verir.
    active=sum(any((w[a] or {}).get("scope") is not None for a in ("current","rebuild"))
               for w in data["panel"].values())
    require(active==0,"Koşul dalı panelde etkinleşti, ayrıca ölçülmeli")
    held=[]
    for k,w in controls.items():
        new=current[k]["selected"]
        if k in addresses:
            require(known[k]["baseline"]==new,k+" P555 eş çift")
            new=known[k]["combined"]
        if w["selected"]==w["gold"] and new==w["gold"]:
            held.append(k)
    same=exact=0
    for k,v in panel.items():
        p=old[k]
        agree=(v["proposal"]==p["proposal"] and v["cold"]==p["cold"] and
               v["ids_after"]==p["ids_after"] and v["cold_ids"]==p["cold_ids"])
        same+=int(agree)
        exact+=int(agree and p["after"]=="True")
    return dict(control_kept=len(held),panel_kept=exact,unchanged_panel=same,
        control_scopes=len(addresses),panel_scopes=active,
        all_kept=(sweep["retained"]==17 and sweep["preserved"]==22 and
                  sweep["same_links"]==22 and len(held)==142 and exact==489))


def summarize(out,tag,tick):
    verify_trace(out,tag)
    data=read(out/"oneriler.json")
    tick("P555 · 146 kontrol ve 515 panelde iki başlangıç")
    by_addr,c=training(out,data["train"])
    pv=panels(out,data["panel"])
    focus=evaluate(out,data,by_addr)
    tick("P435 kaynak yolları · üç yapı, iyelik kişileri ve aynı kişide karşıt türler")
    sweep=calculate(out)
    protection=compare(out,data,sweep)
    return dict(phase="P556",source_run=RUN.name,components=read(HERE/"plan.json")["components"],
        controls=c,panel=pv,focus=focus,review="agent_draft",sweep=sweep,protection=protection,
        preserves_142=c["all"]["exact"]==142,preserves_489=pv["all"]["exact"]==489,
        rebuilds_489=pv["all"]["cold_exact"]==489,**FLAGS)


def audit(out,tag):
    proof=read(out/"receipt.json")
    result=read(out/"sonuclar.json")
    tests=read(out/"kontroller.json")["checks"]
    require(proof["phase"]==result["phase"]=="P556" and proof["source_run"]==result["source_run"]==RUN.name and
            proof["preparation"]==tag and
            proof["components"]==result["components"]==read(HERE/"plan.json")["components"] and
            all(proof[k]==result[k]==v for k,v in FLAGS.items()) and
            len(tests)==len(set(tests))==proof["checks"]==read(HERE/"preparation.json")["checks"] and
            proof["outputs"]=={f:digest(out/f)for f in OUTPUTS},"P556 makbuzu")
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
    require(sum(r["P554"]==r["selected"]==r["gold"]for r in checks)==ctl["all"]["exact"] and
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
        n=sum(w["before"]=="True" and w["P554"]==w[col] and
              json.loads(w["ids_before"])==json.loads(w[ids])for w in rows)
        require(n==result["panel"]["all"][summary] and (n==489)==result[flag],summary)

    require(sum(w["preserved"]==w["cold_preserved"]=="True" for w in rows)==result["panel"]["both_exact"],
            "İki başlangıçta ortak koruma")

    sweep=result["sweep"]
    entries=table(out/"gecisler.tsv")
    pairs=table(out/"ciftler.tsv")
    matched=[w for w in pairs if w["scored"]=="True"]
    known=table(out/"koruma_22.tsv")
    inv=read(out/"tarama.json")
    arms=table(out/"kollar.tsv")
    require(sweep["sentences"]==27512 and len(entries)==sweep["hits"]==len(inv["rows"]) and
            [v["hit"]for v in entries]==[v["hit"]for v in inv["rows"]] and
            sum(int(w["n"])for w in table(out/"kaynak_dagilimi.tsv"))==len(entries) and
            Counter(w["status"]for w in entries)==sweep["status"],"Geçiş dökümü")
    require(len(pairs)==sweep["pair_trials"]==sum(int(w["pair_count"])for w in entries)
            and len(matched)==len(by(matched))==sweep["matched"]==22+sweep["additional"]
            and sum(int(r["n"])for r in table(out/"dagilim.tsv"))==len(matched),"Kaynak paydaları")
    require(len(known)==22 and sum(w["kept"]=="True"for w in known)==sweep["preserved"] and
            sum(w["restored"]=="True"for w in known)==17 and
            sum(w["restored_kept"]=="True"for w in known)==sweep["retained"] and
            result["protection"]==compare(out,data,sweep),"P555 ve P556 koruma")
    require(len(arms)==len(ARMS)*len(COHORTS)*(len(FORMS)+1),"Kol kapsamı")
    for w in arms:
        part=[t for t in matched if t["cohort"]==w["cohort"] and
              (w["spelling"]=="tümü" or t["spelling"]==w["spelling"])]
        require(all(int(w[k])==v for k,v in score(part,w["arm"]).items()),"İki başlangıç")
    for f,q in sweep["forms"].items():
        require(q["hits"]==sum(t["spelling"]==f for t in entries) and
                q["matched"]==sum(t["spelling"]==f for t in matched),f+" sayımı")
    require(all((r["mixed"]=="True")==bool(int(r["noun"]) and int(r["adj"]))
                for r in table(out/"karsit_tur.tsv")),"Karşıt türlerin ayrımı")
