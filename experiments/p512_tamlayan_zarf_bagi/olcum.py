"""Kapanan izleri karşılaştır. Eski anahtarlar ve ajan notları ilk kez burada eşlenir."""
from collections import Counter
import json
from experiments.p511_bulunma_iyelik.izler import stream
from experiments.p511_bulunma_iyelik.olcum import export,status,transition
from .dosya import save
from .hazirla import HERE,RUN,BASE,read,require,table,cohorts


def stats(items):
    def tally(k):
        return dict(Counter(r[k] for r in items))
    return dict(n=len(items),protected=sum(r["selector"]=="match" for r in items),
                previous=tally("old_status"),near=tally("near_status"),current=tally("status"),
                changes=tally("transition"),links=tally("attachment"),reasons=tally("reason"),
                candidate_adv=sum(r["adverb"] for r in items),
                adv_person=sum(bool(r["person"]) and r["adverb"] for r in items),
                old_hits_lost=sum(r["old_status"]=="uyum" and r["status"]!="uyum" for r in items),
                new_conflicts=sum(r["old_status"]!="incele" and r["status"]=="incele" for r in items))


def summarize(out,checks,tick):
    data=read(out/"girdiler.json")
    base=table(BASE/"konumlar_807.tsv")
    old={r["address"]:r for r in stream(RUN/"izler.jsonl.gz")}
    prev={r["address"]:r for r in table(RUN/"kisi_231.tsv")}
    hints={r["address"]:r for r in stream(out/"izler.jsonl.gz")}
    notes=read(HERE/"inceleme.json")["notes"]
    rival,adv=cohorts()
    main=rival|adv
    require(len(base)==len(hints)==data["positions"]==807 and hints.keys()==old.keys()
            and main==set(notes) and main<=prev.keys(),"Konumlar")
    rows=[]
    for b in base:
        a=b["address"]
        c=hints.pop(a)
        was=c["before"]
        paired=a in prev
        require(c["raw"]==b["raw"]==old[a]["raw"] and all(old[a][k]==v for k,v in was.items())
                and (c["attachment"]!="çift dışı")==paired,a+" iz")
        anchors=json.loads(b["anchor_views"])
        then=status(was["person"],anchors)
        if paired:
            require(prev[a]["status"]==then and prev[a]["person"]==was["person"],a+" P511")
        else:
            require(not any((was["person"],c["person"],c["proximity"])),a+" kapsam")
        require(b["choice"]==b["retained_choice"] and
                (not b["choice"] or b["choice"] in json.loads(b["original_keys"])),a+" seçim")
        group="ana" if a in main else "karşılaştırma" if paired else "dışarıda"
        record=dict(address=a,raw=b["raw"],group=group,rival=a in rival,adverb_group=a in adv,
            previous=was["person"],old_status=then,old_rule=was["rule"],old_proof=was["proof"],
            proximity=c["proximity"],near_status=status(c["proximity"],anchors),person=c["person"],
            status=status(c["person"],anchors),transition=transition(was["person"],c["person"]),
            attachment=c["attachment"],reason=c["reason"],proof=c["proof"],owner=c["owner"],
            adverb=c["adverb"],case=c["case"],right=c["right"],offset=c["offset"],head=c["head"],
            anchor_tail=b["anchor_tail"],note=notes.get(a,""),context=b["context"],document=b["document"],
            selector=b["selector"],choice=b["choice"],retained_choice=b["retained_choice"],gold=b["gold"],
            anchor_views=b["anchor_views"],views=b["views"],original_keys=b["original_keys"])
        rows.append(record)
    require(not hints,"Artan iz")
    pairs=[r for r in rows if r["address"] in prev]
    groups=dict(pairs=pairs,main=[r for r in pairs if r["address"] in main],
        comparison=[r for r in pairs if r["address"] not in main],
        rival=[r for r in pairs if r["rival"]],adverb=[r for r in pairs if r["adverb_group"]],
        correct=[r for r in rows if r["selector"]=="match"])
    inv=read(HERE/"preparation.json")["inventory"]
    require(all(len(v)==inv[k] for k,v in groups.items()),"Deney grupları")
    guards=groups["correct"]
    choices={r["address"]:r["retained_choice"] for r in rows if r["choice"]}
    protected={r["address"]:r["gold"] for r in guards}
    prior=read(RUN/"kontroller.json")
    overlap=dict(Counter(r["group"] for r in guards))
    require(choices==prior["original_choice"] and len(choices)==89 and protected==prior["protected"]
            and all(choices[a]==k for a,k in protected.items()) and
            overlap=={"ana":6,"karşılaştırma":19,"dışarıda":44},"Eski seçimler")
    delta=[r for r in pairs if r["previous"]!=r["person"]]
    lost=[r["address"] for r in pairs if r["old_status"]=="uyum" and r["status"]!="uyum"]
    conflict=[r["address"] for r in guards if r["status"]=="incele"]
    unlinked=[r["address"] for r in guards if r["status"]=="dayanak yok"]
    require(sum(bool(r["previous"]) for r in pairs)==21 and
            sum(r["old_status"]=="incele" for r in pairs)==10,"Önceki kişi ipuçları")
    metrics={k:stats(v) for k,v in groups.items()}
    totals=dict(positions=len(rows),pairs=len(pairs),main=len(groups["main"]),comparison=len(groups["comparison"]),
        retained=len(choices),correct=len(guards),correct_kept=len(protected),overlap=overlap,
        previous=21,current=sum(bool(r["person"]) for r in pairs),changed=len(delta),
        lost_agreement=len(lost),guard_conflicts=len(conflict),guard_unlinked=len(unlinked),
        neighbors=data["neighbors"],cached=data["cached"])
    tick("İki alt grup, ortak adres, karşılaştırma ve koruma tabloları")
    for k,file in (("pairs","kisi_231"),("main","ana_46"),("rival","tamlayan_37"),("adverb","zarf_10"),
                   ("comparison","karsilastirma_185"),("correct","koruma_69")):
        export(out/(file+".tsv"),groups[k],list(rows[0]))
    export(out/"degisimler.tsv",delta,list(rows[0]))
    save(out/"kontroller.json",dict(checks=checks,original_choice=choices,protected=protected,
        lost_agreement=lost,shared=sorted(rival&adv),conflicts=conflict,unlinked=unlinked,
        applied=False,labels_changed=False))
    def brief(r):
        return {k:r[k] for k in ("address","raw","rival","adverb_group","previous","proximity","person",
                               "reason","attachment","head","status","old_status","note")}
    return dict(phase="P512",source_run=RUN.name,totals=totals,checks=checks,groups=metrics,
        main=[brief(r) for r in groups["main"]],comparison_changes=[brief(r) for r in delta
        if r["group"]=="karşılaştırma"],agent_draft=True,applied=False,production_changed=False,
        training_applied=False,calibration_applied=False,independent_evaluation=False,
        labels_changed=False,model_scored=False,sealed_test_used=False)
