"""Kapanmış P515 izlerini kaynak ve P514 kontrol gruplarıyla karşılaştır."""
from collections import Counter
import json
from experiments.p511_bulunma_iyelik.izler import stream
from experiments.p511_bulunma_iyelik.olcum import export
from .bag import SECOND,THIRD
from .hazirla import PREV,RUN,read,require,table
from .dosya import save

COLS=("address","raw","group","support","reference","previous","loose","signal","person",
      "source","conflict","head","local","owner","gap","reason","predicate","evidence",
      "diagnosis","old_reason","old_proof","label_history","left_source","original_label",
      "stored_label","scope","case","drop","selector","choice","retained_choice","gold",
      "pairs","document","context")


def label(support,reference,previous):
    if support!="eş çift":
        return "dış kontrol" if previous else "dış erteleme"
    if reference==THIRD:
        return "karşılaştırma"
    require(reference==SECOND,"Beklenmeyen kaynak")
    return {SECOND:"koruma",THIRD:"uyuşmazlık","":"erteleme"}[previous]


def diagnosis(r):
    """Yalnız izleri sınıflandır. Kaynak yönünü değiştirme."""
    if r["gap"]>=0:
        return r["reason"]
    if r["local"] not in ("başlangıç","açık ilgi yok"):
        return r["local"]
    if r["predicate"].startswith("ikinci tekil"):
        return "yalnız yüklem kişisi"
    return "açık tamlayan yok · "+r["head"]


def counts(items):
    def score(field):
        c=Counter(r[field] for r in items)
        return dict(second=c[SECOND],third=c[THIRD],deferred=c[""],
                    agreement=sum(bool(r[field]) and r[field]==r["reference"] for r in items),
                    mismatch=sum(bool(r[field]) and r[field]!=r["reference"] for r in items))
    return dict(n=len(items),previous=score("previous"),loose=score("loose"),combined=score("person"),
                raw_signals=sum(bool(r["signal"]) for r in items),
                conflicts=sum(bool(r["conflict"]) for r in items),
                new=sum(r["source"]=="uzak bağ" for r in items))


def summarize(out,checks,tick):
    traces={r["address"]:r for r in stream(out/"izler.jsonl.gz")}
    require(len(traces)==read(out/"girdiler.json")["traced"]==19252,"İz sayısı")
    info={r["adres"]:r for r in table(PREV/"ikinci_tekil_143.tsv")}
    review=read(PREV/"kosu_incelemesi.json")
    items=[]
    for old in table(RUN/"kisiler.tsv"):
        if not old["source"]:
            continue
        a=old["address"]
        tr=traces.pop(a)
        who,prev=old["reference"],old["person"]
        require(old["raw"]==tr["raw"] and prev==tr["previous"] and
                tr["signal"] in ("",SECOND) and tr["person"]==(prev or tr["signal"]) and
                tr["loose"]==(SECOND if tr["gap"]>0 else "") and
                (not tr["signal"] or tr["loose"]==SECOND),a+" ipucu")
        group=label(old["support"],who,prev)
        meta=info.get(a,{})
        require(bool(meta)==(group in {"koruma","uyuşmazlık","erteleme"}),a+" kaynak")
        if old["support"]=="eş çift":
            side=0 if who==SECOND else 1
            require(any(pair[side]==old["gold"] for pair in json.loads(old["pairs"])),a+" anahtar")
        r={k:old[k] for k in ("reference","support","scope","case","drop","selector","choice",
                               "gold","pairs","document","context","old_reason","old_proof")}
        r.update(tr)
        r.update(group=group,loose=prev or tr["loose"],gap="" if tr["gap"]<0 else tr["gap"],
                 diagnosis=diagnosis(tr),retained_choice=old["choice"],
                 label_history=meta.get("etiket_geçmişi",""),left_source=meta.get("sol_çözüm",""),
                 original_label=meta.get("özgün",""),stored_label=meta.get("kayıtlı",""))
        items.append(r)
    require(not traces,"Artan iz")
    def select(name):
        return [r for r in items if r["group"]==name]
    risks,deferred,protected=map(select,("uyuşmazlık","erteleme","koruma"))
    main=[r for r in items if r["address"] in info]
    comp=select("karşılaştırma")
    other=select("dış kontrol")
    matched=[r for r in items if r["selector"]=="match"]
    paired=[r for r in matched if r["support"]=="eş çift"]
    outer=[r for r in other if r["selector"]=="match"]
    fresh=[r for r in items if r["source"]=="uzak bağ"]
    new_other=[r for r in fresh if r["support"]!="eş çift"]
    def addresses(xs):
        return [r["address"] for r in xs]
    require([len(x) for x in (items,main,risks,deferred,protected,comp,other,outer,matched,paired)]==
            [19252,143,8,126,9,16726,140,9,1805,1627],"P514 paydaları")
    require(set(addresses(risks))==set(review["second"]["previous_mismatches"]) and
            set(addresses(protected))==set(review["second"]["matches_p14"]) and
            set(addresses(outer))==set(review["outside"]["protected"]),"Koruma adresleri")
    require(all(r["person"]==SECOND and r["label_history"]=="P14_EXACT_CONTEXT_CORRECTION" for r in protected)
            and all(r["person"]==THIRD and r["label_history"]=="ORIGINAL" for r in risks)
            and all(r["person"]==r["previous"] for r in items if r["previous"])
            and all(r["choice"]==r["retained_choice"]==r["gold"] for r in matched),"Kayıtlı seçimler")
    tick("Kişi yönleri, tamlayan dayanakları ve koruma tabloları")
    for name,xs in (("ana_143",main),("uyusmazlik_8",risks),("erteleme_126",deferred),("koruma_9",protected),
                    ("ucuncu_16726",comp),("ana_disi_140",other),("yeni_oneriler",fresh)):
        export(out/(name+".tsv"),xs,COLS)
    groups={name:counts(xs) for name,xs in (
        ("second",main),("third",comp),("deferred",deferred),("paired_matches",paired),
        ("clean_second",[r for r in main if not r["drop"]]),("clean_third",[r for r in comp if not r["drop"]]))}
    totals=dict(traced=len(items),main=len(main),risks=len(risks),deferred=len(deferred),protected=len(protected),
                kept=sum(r["person"]==SECOND for r in protected),comparison=len(comp),outside=len(other),
                outside_protected=len(outer),original_matches=len(matched),paired_matches=len(paired),
                recovered=groups["deferred"]["new"],reverse=groups["third"]["new"],
                new_outside=len(new_other),new=len(fresh),new_on_matched=sum(r["selector"]=="match" for r in fresh),
                conflicts=sum(bool(r["conflict"]) for r in items),changed_choices=0)
    require(totals["new"]==totals["recovered"]+totals["reverse"]+totals["new_outside"],"Yeni bağlar")
    diagnostics=dict(risk=Counter(r["diagnosis"] for r in risks),
                     deferred=Counter(r["diagnosis"] for r in deferred),
                     deferred_head=Counter(r["head"] for r in deferred),
                     deferred_right=Counter(r["predicate"] or "belirsiz" for r in deferred),
                     outside=Counter(r["support"] for r in new_other))
    save(out/"kontroller.json",dict(checks=checks,risks=addresses(risks),protected=addresses(protected),
         outside_protected=addresses(outer),new=addresses(fresh),new_outside=addresses(new_other),
         new_on_matched=addresses([r for r in fresh if r["selector"]=="match"]),
         conflicts=addresses([r for r in items if r["conflict"]]),applied=False,labels_changed=False))
    return dict(phase="P515",source_run=RUN.name,checks=checks,totals=totals,groups=groups,diagnostics=diagnostics,
        agent_draft=True,applied=False,production_changed=False,training_applied=False,calibration_applied=False,
        sealed_test_used=False,independent_evaluation=False,model_scored=False,labels_changed=False)
