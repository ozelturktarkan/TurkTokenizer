"""Kaynakla kişi karşılaştırması ve türetme yolu incelemesi. Kapanmış izleri kullanır."""
from collections import Counter
import json
from experiments.p510_kok_siniri_cekim.bag import unpack
from experiments.p511_bulunma_iyelik.izler import stream
from experiments.p511_bulunma_iyelik.olcum import export,status,transition
from .dosya import save
from .hazirla import HERE,RUN,BASE,read,require,table,cohorts


def export_paths(path,items):
    """İç içe değerleri JSON olarak yaz. Diğer hücreler P511 biçiminde kalır."""
    fields=("source_tail","via_roots","matching_edges")
    encoded=[]
    for row in items:
        copy=row.copy()
        for field in fields:
            require(isinstance(row[field],(list,tuple)),field+" dizi olmalı")
            copy[field]=json.dumps(row[field],ensure_ascii=False,separators=(",",":"))
        encoded.append(copy)
    export(path,encoded,list(items[0]))


def suffix_info(source,person,form):
    """Bağsız önerilerde aynı son iki olayı göster. Kaynak anahtarını dönüştürme."""
    root,_,ev,end=unpack(source)
    source_tail=ev[-2:]
    comparable=[]
    for k,v in form["edges"]:
        _,_,tail,final=unpack(v)
        if len(tail)==2 and tail[0][0]==person and final==end:
            comparable.append((k,v,tail))
    matching=[(k,v) for k,v,tail in comparable if len(source_tail)==2 and
              source_tail==tail and unpack(k)[2][-2:]==tail and unpack(k)[3]==end]
    return dict(source_root=root,source_tail=source_tail,source_present=source in form["keys"],
        via_roots=sorted({unpack(k)[0] for k,v,_ in comparable}),
        same_suffix=bool(matching),direct_path=any(source==k or source==v for k,v in matching),
        matching_edges=matching)


def stats(items):
    def tally(k):
        return dict(Counter(r[k] for r in items))
    return dict(n=len(items),protected=sum(r["selector"]=="match" for r in items),
        previous=tally("old_status"),near=tally("near_status"),signal=tally("signal_status"),
        current=tally("status"),changes=tally("transition"),reasons=tally("reason"),
        extra=sum(r["source"]=="ek bağlam" for r in items),conflicts=sum(r["conflict"] for r in items),
        lost=sum(r["old_status"]=="uyum" and r["status"]!="uyum" for r in items),
        new_conflicts=sum(r["old_status"]!="incele" and r["status"]=="incele" for r in items))


def summarize(out,checks,tick):
    pending,controls,paths=cohorts()
    main=pending|controls|paths
    notes=read(HERE/"inceleme.json")["notes"]
    prior={r["address"]:r for r in table(RUN/"kisi_231.tsv")}
    base=table(BASE/"konumlar_807.tsv")
    forms=read(BASE/"girdiler.json")["forms"]
    old={r["address"]:r for r in stream(RUN/"izler.jsonl.gz")}
    hints={r["address"]:r for r in stream(out/"izler.jsonl.gz")}
    require(len(base)==len(hints)==len(old)==807 and main==set(notes),"Başlangıç")
    rows=[]
    path_rows=[]
    for b in base:
        a=b["address"]
        t=hints.pop(a)
        was=old[a]
        require(t["raw"]==b["raw"]==was["raw"] and
                all(v==was[k] for k,v in t["before"].items()),a+" iz")
        anchors=json.loads(b["anchor_views"])
        before=status(was["person"],anchors)
        near=status(was["proximity"],anchors)
        if a in prior:
            require(prior[a]["status"]==before and prior[a]["near_status"]==near
                    and prior[a]["person"]==was["person"],a+" P512")
        else:
            require(not (t["person"] or t["signal"] or was["person"]),a+" grup dışı")
        require(b["retained_choice"]==b["choice"] and (not b["choice"] or
                b["choice"] in json.loads(b["original_keys"])),a+" seçim")
        group="ana" if a in main else "karşılaştırma" if a in prior else "dışarıda"
        sub="erteleme" if a in pending else "kontrol" if a in controls else "türetme" if a in paths else ""
        row=dict(address=a,raw=b["raw"],group=group,subgroup=sub,
            previous=was["person"],old_status=before,old_reason=was["reason"],
            proximity=was["proximity"],near_status=near,signal=t["signal"],
            signal_status=status(t["signal"],anchors),reason=t["reason"],proof=t["proof"],
            conflict=t["conflict"],source=t["source"],person=t["person"],status=status(t["person"],anchors),
            transition=transition(was["person"],t["person"]),old_link=was["attachment"],old_head=was["head"],
            note=notes.get(a,""),document=b["document"],context=b["context"],
            selector=b["selector"],choice=b["choice"],retained_choice=b["retained_choice"],
            gold=b["gold"],anchor_tail=b["anchor_tail"],anchor_views=b["anchor_views"],
            original_keys=b["original_keys"],views=b["views"])
        rows.append(row)
        if a in paths:
            require(not anchors and before=="dayanak yok",a+" bağlı kaynak")
            info=suffix_info(b["gold"],t["person"],forms[b["raw"]])
            require(not info["direct_path"],a+" beklenmeyen doğrudan bağlantı")
            path_rows.append(dict(**row,**info))
    require(not hints,"Artan izler")
    pairs=[r for r in rows if r["address"] in prior]
    groups=dict(pairs=pairs,main=[r for r in pairs if r["group"]=="ana"],
        comparison=[r for r in pairs if r["group"]=="karşılaştırma"],
        pending=[r for r in pairs if r["address"] in pending],
        controls=[r for r in pairs if r["address"] in controls],
        paths=path_rows,correct=[r for r in rows if r["selector"]=="match"])
    inv=read(HERE/"preparation.json")["inventory"]
    require(all(len(v)==inv[k] for k,v in groups.items()),"Gruplar")
    delta=[r for r in pairs if r["previous"]!=r["person"]]
    guards=groups["correct"]
    choices={r["address"]:r["retained_choice"] for r in rows if r["choice"]}
    protected={r["address"]:r["gold"] for r in guards}
    checkpoint=read(RUN/"kontroller.json")
    overlap=dict(Counter(r["group"] for r in guards))
    require(choices==checkpoint["original_choice"] and len(choices)==89 and
            protected==checkpoint["protected"] and all(choices[a]==k for a,k in protected.items())
            and overlap=={"ana":4,"karşılaştırma":21,"dışarıda":44},"Koruma")
    metrics={k:stats(v) for k,v in groups.items()}
    require(metrics["pairs"]["previous"]=={"uyum":51,"incele":10,"dayanak yok":2,"öneri yok":168}
            and metrics["pending"]["near"]=={"uyum":12},"P512 başlangıcı")
    lost=[r["address"] for r in pairs if r["old_status"]=="uyum" and r["status"]!="uyum"]
    conflicts=[r["address"] for r in guards if r["status"]=="incele"]
    unlinked=[r["address"] for r in guards if r["status"]=="dayanak yok"]
    totals=dict(positions=len(rows),pairs=len(pairs),main=len(groups["main"]),comparison=len(groups["comparison"]),
        correct=len(guards),correct_kept=len(protected),retained=len(choices),overlap=overlap,
        previous=63,current=sum(bool(r["person"]) for r in pairs),changed=len(delta),
        recovered=sum(r["status"]=="uyum" for r in groups["pending"]),
        control_hints=sum(bool(r["person"]) for r in groups["controls"]),
        same_suffix=sum(r["same_suffix"] for r in path_rows),lost_agreement=len(lost),
        guard_conflicts=len(conflicts),guard_unlinked=len(unlinked))
    tick("12 erteleme, dört bağ kontrolü, iki türetme ve özgün seçimler")
    for k,file in (("pairs","kisi_231"),("main","ana_18"),("pending","erteleme_12"),
                   ("controls","bag_kontrol_4"),
                   ("comparison","karsilastirma_213"),("correct","koruma_69")):
        export(out/(file+".tsv"),groups[k],list(groups[k][0]))
    export_paths(out/"turetme_2.tsv",path_rows)
    export(out/"degisimler.tsv",delta,list(rows[0]))
    save(out/"kontroller.json",dict(checks=checks,original_choice=choices,protected=protected,
        lost_agreement=lost,conflicts=conflicts,unlinked=unlinked,applied=False,labels_changed=False))
    def brief(r):
        return {k:r[k] for k in ("address","raw","subgroup","old_status","status","previous","person",
                  "signal","reason","proof","source","old_head","note")}
    return dict(phase="P513",source_run=RUN.name,totals=totals,groups=metrics,checks=checks,
        main=[brief(r) for r in groups["main"]],paths=[{k:r[k] for k in
            ("address","raw","source_root","via_roots","same_suffix","direct_path","source_present")}
            for r in path_rows],comparison_changes=[brief(r) for r in delta if r["group"]=="karşılaştırma"],
        agent_draft=True,applied=False,production_changed=False,training_applied=False,calibration_applied=False,
        independent_evaluation=False,labels_changed=False,model_scored=False,sealed_test_used=False)
