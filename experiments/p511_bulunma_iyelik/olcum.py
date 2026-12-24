"""Kapanmış kişi ipuçlarını P510 ile aynı adreslerde karşılaştır."""
from collections import Counter
import csv
import io
import json
from experiments.p510_kok_siniri_cekim.bag import axes
from .hazirla import HERE,PREV,RUN,read,require,table
from .dosya import save,atomic
from .izler import stream
from .kisi import SECOND,THIRD


def cell(value):
    text=str(value).replace("\n"," ").replace("\r"," ").replace("\t"," ")
    return "'"+text if text.lstrip().startswith(("=","+","-","@")) else text


def export(path,items,columns):
    fp=io.StringIO(newline="")
    writer=csv.writer(fp,delimiter="\t",lineterminator="\n")
    writer.writerow(columns)
    for r in items:
        writer.writerow([cell(r[k]) for k in columns])
    atomic(path,"\ufeff"+fp.getvalue())


def status(person,anchors):
    if not person:
        return "öneri yok"
    if not anchors:
        return "dayanak yok"
    return "uyum" if axes(anchors[0])[1]==(person,) else "incele"


def transition(old,new):
    if old==new:
        return "sürdü" if old else "çekimser kaldı"
    if not old:
        return "yeni"
    return "kişi değişti" if new else "geri çekildi"


def counts(items):
    return dict(n=len(items),forms=len({r["raw"] for r in items}),
        previous=sum(bool(r["suggest"]) for r in items),current=sum(bool(r["person"]) for r in items),
        second=sum(r["person"]==SECOND for r in items),third=sum(r["person"]==THIRD for r in items),
        before=dict(Counter(r["cue_status"] for r in items)),after=dict(Counter(r["status"] for r in items)),
        changes=dict(Counter(r["transition"] for r in items)),
        lost_agreement=sum(r["cue_status"]=="uyum" and r["status"]!="uyum" for r in items),
        rules=dict(Counter(r["rule"] for r in items)),strength=dict(Counter(r["strength"] for r in items)),
        protected=sum(r["selector"]=="match" for r in items))


def summarize(out,checks,tick):
    saved=read(out/"girdiler.json")
    prior=table(RUN/"konumlar_807.tsv")
    clues={r["address"]:r for r in stream(out/"izler.jsonl.gz")}
    notes=read(HERE/"inceleme.json")["notes"]
    expected={r["adres"]:"bulunma" if r["bulunma"]=="True" else "karşılaştırma"
              for r in table(PREV/"kisi_ciftleri_231.tsv")}
    require(len(clues)==len(prior)==saved["positions"]==807 and len(saved["pairs"])==538,"Kapsam")
    rows=[]
    for r in prior:
        a=r["address"]
        c=clues.pop(a)
        pairs=saved["pairs"][r["raw"]]
        require(c["raw"]==r["raw"] and c["group"]==expected.get(a,"dışarıda") and
                all(cell(c["before"][k])==r[k] for k in ("cue","suggest","evidence")),a+" iz")
        anchors=json.loads(r["anchor_views"])
        require(len(anchors)<=1 and status(r["suggest"],anchors)==r["cue_status"],a+" önceki ipucu")
        require(r["retained_choice"]==r["choice"] and (not r["choice"] or
                r["choice"] in json.loads(r["original_keys"])),a+" seçim")
        p=c["person"]
        require(p in ("",SECOND,THIRD) and (not p or pairs),a+" kişi")
        now=status(p,anchors)
        change=transition(r["suggest"],p)
        selected=r["selected_view"]
        require(not selected or (r["choice"] and selected in json.loads(r["views"])),a+" seçim bağlantısı")
        selected_person=axes(selected)[1] if selected else ()
        row=dict(address=a,raw=r["raw"],group=c["group"],word=r["word"],anchor_tail=r["anchor_tail"],
            cue=r["cue"],evidence=r["evidence"],suggest=r["suggest"],cue_status=r["cue_status"],
            rule=c["rule"],proof=c["proof"],strength=c["strength"],person=p,status=now,
            transition=change,changed=(p!=r["suggest"] or c["rule"]!=r["cue"] or cell(c["proof"])!=r["evidence"]),
            note=notes.get(a,""),context=r["context"],document=r["document"],scope=r["scope"],
            selector=r["selector"],choice=r["choice"],retained_choice=r["retained_choice"],gold=r["gold"],
            selected_view=selected,selected_person="+".join(selected_person),
            original_keys=r["original_keys"],views=r["views"],anchor_views=r["anchor_views"],
            pair_count=len(pairs),all_tails=r["all_tails"])
        rows.append(row)
    require(not clues,"Artan iz")
    loc=[r for r in rows if r["group"]=="bulunma"]
    comp=[r for r in rows if r["group"]=="karşılaştırma"]
    pairs=[r for r in rows if r["group"]!="dışarıda"]
    guards=[r for r in rows if r["selector"]=="match"]
    changed=[r for r in rows if r["changed"]]
    choices={r["address"]:r["retained_choice"] for r in rows if r["choice"]}
    previous=[r for r in pairs if r["suggest"]]
    require([len(g) for g in (loc,comp,pairs,guards,choices,previous)]==[19,212,231,69,89,14]
            and {r["address"] for r in loc}==set(notes) and all(r in pairs for r in changed),"Gruplar")
    kept={r["address"]:r["retained_choice"] for r in guards}
    require(kept=={r["address"]:r["gold"] for r in table(RUN/"koruma_69.tsv")} and
            all(r["retained_choice"]==r["gold"] for r in guards),"69 koruma")
    overlap=dict(Counter(r["group"] for r in guards))
    require(overlap=={"bulunma":2,"karşılaştırma":23,"dışarıda":44},"Koruma kesişimi")
    groups={k:counts(g) for k,g in (("locative",loc),("comparison",comp),("pairs",pairs),
            ("previous",previous),("correct",guards))}
    require(groups["locative"]["previous"]==groups["comparison"]["previous"]==7,"P510 paydaları")
    conflicts=[r["address"] for r in guards if r["status"]=="incele"]
    missing=[r["address"] for r in guards if r["status"]=="dayanak yok"]
    lost=[r["address"] for r in pairs if r["cue_status"]=="uyum" and r["status"]!="uyum"]
    seconds=[r for r in pairs if r["suggest"]==SECOND]
    require(seconds and all(r["person"]==SECOND for r in seconds),"Açık ikinci kişi")
    totals=dict(positions=len(rows),pairs=len(pairs),locative=len(loc),comparison=len(comp),
        retained=len(choices),correct=len(guards),correct_kept=len(kept),overlap=overlap,
        previous=len(previous),current=groups["pairs"]["current"],changed=len(changed),
        lost_agreement=len(lost),guard_conflicts=len(conflicts),guard_unlinked=len(missing),
        second_kept=len(seconds),neighbors=saved["neighbors"],cached=saved["cached"])
    tick("Önceki ipuçları, özgün seçimler ve kişi uyuşmazlıkları")
    for name,group in (("kisi_231",pairs),("bulunma_19",loc),("karsilastirma_212",comp),
                       ("koruma_69",guards),("degisimler",changed)):
        export(out/(name+".tsv"),group,list(rows[0]))
    save(out/"kontroller.json",dict(checks=checks,original_choice=choices,protected=kept,
        conflicts=conflicts,unlinked=missing,lost_agreement=lost,applied=False,labels_changed=False))
    def brief(r):
        return {k:r[k] for k in ("address","raw","anchor_tail","suggest","rule","person","proof",
                                 "transition","status","note","selector","selected_person")}
    return dict(phase="P511",source_run=RUN.name,totals=totals,checks=checks,groups=groups,
        locative=[brief(r) for r in loc],changes=[brief(r) for r in changed],
        previous_second=[brief(r) for r in seconds],agent_draft=True,applied=False,production_changed=False,
        training_applied=False,calibration_applied=False,independent_evaluation=False,
        labels_changed=False,model_scored=False,sealed_test_used=False)
