"""P516 izleri kapandıktan sonra kaynak yolları ve önceki önerilerle karşılaştır."""
from collections import Counter
import json
from experiments.p510_kok_siniri_cekim.bag import key
from experiments.p511_bulunma_iyelik.izler import stream
from experiments.p511_bulunma_iyelik.olcum import export
from .bag import SECOND,THIRD
from .hazirla import PREV,RUN,BASE,read,require,table
from .dosya import save


COLS=("address","raw","section","reference","support","previous","raw_hint","signal","person","source",
      "conflict","pair_status","reason","rival","closed","gap","evidence","anchor","anchor_keys","left_keys",
      "target_keys","prior_reason","prior_note","left_source","label_history","old_review","selector",
      "choice","retained_choice","gold","pairs","drop","document","context")


def compare(gold,pairs,hint,linked):
    """Önerilen kişi, kaynağın bulunduğu özgün çift üzerinden ölçülür."""
    if not hint:
        return "işaret yok"
    for a,b in pairs:
        if gold in (a,b):
            other=b if gold==a else a
            if gold in linked:
                return "uyum"
            if other in linked:
                return "ters yön"
            return "başka çift"
    return "çift dışı"


def counts(rows):
    return dict(n=len(rows),raw=Counter(r["pair_status"] for r in rows),
                reasons=Counter(r["reason"] for r in rows),
                raw_second=sum(r["raw_hint"]==SECOND for r in rows),
                raw_third=sum(r["raw_hint"]==THIRD for r in rows),
                conflict=sum(r["conflict"] for r in rows),
                eligible=sum(bool(r["signal"]) for r in rows),
                added=sum(r["source"]=="öbek" for r in rows),
                unchanged=sum(r["person"]==r["previous"] for r in rows),
                agreement=sum(bool(r["person"]) and r["person"]==r["reference"]
                              and r["support"]=="eş çift" for r in rows),
                disagreement=sum(bool(r["person"]) and r["person"]!=r["reference"]
                                 and r["support"]=="eş çift" for r in rows),
                abstain=sum(not r["person"] for r in rows))


def summarize(out,checks,tick):
    traces={x["address"]:x for x in stream(out/"izler.jsonl.gz")}
    previous={x["address"]:x for x in stream(RUN/"izler.jsonl.gz")}
    review=read(PREV/"kosu_incelemesi.json")
    meta={r["address"]:r for r in table(RUN/"ana_143.tsv")}
    remote=set(review["remote"]["blocked"])
    risk=set(review["review"]["mismatch"])
    surname=review["predicate"]["surname"]
    require(traces.keys()==previous.keys() and len(traces)==19252,"P515 ve P516 izleri")
    records=[]
    for r in table(BASE/"kisiler.tsv"):
        if not r["source"]:
            continue
        a=r["address"]
        prior=previous[a]
        t=traces.pop(a)
        prev=prior["person"]
        ref=r["reference"]
        ps=json.loads(r["pairs"])
        raw=t["raw_hint"]
        linked=t["target_keys"]
        require(r["raw"]==prior["raw"]==t["raw"] and t["previous"]==prev and
                t["person"]==(prev or t["signal"]) and t["signal"] in ("",raw)
                and raw in ("",SECOND,THIRD) and bool(linked)==bool(raw) and
                set(linked)<={pair[int(raw==THIRD)] for pair in ps},a+" özgün çiftler")
        if a in remote:
            group="uzak"
        elif a in risk:
            group="uyuşmazlık"
        elif r["support"]=="eş çift":
            if prev and prev==ref:
                group="ikinci koruma" if prev==SECOND else "üçüncü koruma"
            elif ref==SECOND:
                group="erteleme"
            elif a in surname:
                group="sağ bağlam"
            else:
                group="karşılaştırma"
        else:
            group="dış kontrol" if prev else "çift dışı"
        row={k:r[k] for k in ("reference","support","selector","choice","gold","pairs","drop","document","context")}
        row.update(t)
        row.update(section=group,retained_choice=r["choice"],prior_reason=prior["reason"],
                   gap="" if t["gap"]<0 else t["gap"],pair_status=compare(r["gold"],ps,raw,linked),
                   prior_note=review["remote"]["review"].get(a,""),left_source=meta.get(a,{}).get("left_source",""),
                   label_history=meta.get(a,{}).get("label_history",""),old_review=surname.get(a,""))
        for field in ("target_keys","anchor_keys","left_keys"):
            row[field]=key(t[field])
        records.append(row)
    require(not traces,"Eksik adres")
    def select(*labels):
        return [r for r in records if r["section"] in labels]
    def addresses(items):
        return [r["address"] for r in items]
    main=select("uzak","uyuşmazlık")
    blocked=select("uzak")
    errors=select("uyuşmazlık")
    protected=select("ikinci koruma","üçüncü koruma")
    second=select("ikinci koruma")
    third=select("üçüncü koruma")
    waiting=select("erteleme")
    outside=select("dış kontrol")
    dur=select("sağ bağlam")
    added=[r for r in records if r["source"]=="öbek"]
    changed=[r for r in records if r["conflict"] or r["source"]=="öbek"]
    matched=[r for r in records if r["selector"]=="match"]
    pairs=[r for r in records if r["support"]=="eş çift"]
    require([len(z) for z in (records,pairs,main,blocked,errors,second,third,waiting,outside,dur,matched)]==
            [19252,16869,18,10,8,10,1775,125,140,7,1805],"P515 dağılımı")
    require(set(addresses(waiting))=={r["adres"] for r in table(PREV/"kalan_125.tsv")} and
            all(r["person"]==r["reference"]==r["previous"] for r in protected) and
            all(r["person"]==r["previous"] for r in records if r["previous"]) and
            all(r["retained_choice"]==r["choice"]==r["gold"] for r in matched),"Koruma")
    tick("Kaynak ve eş aday, önceki öneriler ve ayrı kontrol grupları")
    for file,items in (("ana_18",main),("uzak_10",blocked),("uyusmazlik_8",errors),
                       ("koruma_1785",protected),("kalan_125",waiting),("ana_disi_140",outside),
                       ("dur_7",dur),("degisimler",changed)):
        export(out/(file+".tsv"),items,COLS)
    groups={name:counts(xs) for name,xs in (("main",main),("remote",blocked),("risks",errors),
        ("protected",protected),("second",second),("third",third),("deferred",waiting),
        ("outside",outside),("surname",dur),("paired",pairs),("added",added),("matches",matched),
        ("clean",[r for r in pairs if not r["drop"]]))}
    raw_misses=[r for r in matched if r["pair_status"]=="ters yön"]
    old_control=[r for r in outside if r["selector"]=="match"]
    totals=dict(traced=len(records),paired=len(pairs),main=len(main),remote=len(blocked),risks=len(errors),
                protected=len(protected),second=len(second),third=len(third),kept=groups["protected"]["agreement"],
                protected_conflicts=groups["protected"]["conflict"],deferred=len(waiting),outside=len(outside),
                outside_protected=len(old_control),surname=len(dur),original_matches=len(matched),
                paired_matches=sum(r["support"]=="eş çift" for r in matched),
                matched_raw_reverse=len(raw_misses),new=len(added),new_agreement=groups["added"]["agreement"],
                new_reverse=groups["added"]["disagreement"],new_outside=sum(r["support"]!="eş çift" for r in added),
                new_on_matches=groups["matches"]["added"],changed_choices=0)
    require(totals["new"]==totals["new_agreement"]+totals["new_reverse"]+totals["new_outside"],"Yeni öneriler")
    save(out/"kontroller.json",dict(checks=checks,remote=addresses(blocked),risks=addresses(errors),
        second=addresses(second),third=addresses(third),deferred=addresses(waiting),surname=addresses(dur),
        outside_protected=addresses(old_control),new=addresses(added),matched_raw_reverse=addresses(raw_misses),
        conflicts=addresses([r for r in records if r["conflict"]]),applied=False,labels_changed=False))
    return dict(phase="P516",source_run=RUN.name,checks=checks,totals=totals,groups=groups,
                agent_draft=True,applied=False,production_changed=False,training_applied=False,
                calibration_applied=False,sealed_test_used=False,independent_evaluation=False,
                model_scored=False,labels_changed=False)
