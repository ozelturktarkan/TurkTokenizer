"""Kapalı kararları kaynak yolları ve iyelik tabanının fiziksel çıktılarıyla karşılaştır."""
from collections import Counter
from experiments.p563_uc_sistem_dev_web.hazirla import pack
from experiments.p563_uc_sistem_dev_web.karar import dev_one,web_one,archived_web
from experiments.p563_uc_sistem_dev_web.veri import address,dev_reference,web_reference
from experiments.p563_uc_sistem_dev_web.olcum import write_table
from .hazirla import C,RUN,require,read,rows,stream
from .izler import ARMS,views,seal,predictions,signature

def snapshot(s):
    return s["state"],s["route"],s["choice"] or "",pack(s["ids"]),s["root"] or ""

def measure(out,tag,data,tick):
    require(read(out/"iz_makbuzu.json")==seal(out,tag),"P575 kapalı izler")
    base={v["address"]:v for v in rows(RUN/"kararlar.tsv.gz")}
    require(len(base)==28450,"P574 adresleri")
    logs=stream(out/"izler.jsonl.gz")
    for panel in ("DEV","P225"):
        tick(panel+" · kaynak durumu, sözcük yolu ve kimlikler")
        refs=dev_reference() if panel=="DEV" else web_reference()[0]
        for doc,live in zip(data[panel],predictions(C,panel,data[panel]),strict=True):
            line=next(logs)
            sid=doc["sentence"]
            require((line["panel"],line["sentence"])==(panel,sid),sid+" iz sırası")
            paths=views(live["spans"],line)
            require({k:signature(v) for k,v in paths.items()}==line["hashes"],sid+" dizi eşitliği")
            compact={k:archived_web(v) for k,v in paths.items()} if panel=="P225" else {}
            focus={(v["start"],v["end"]):v for v in line["trace"].values()}
            for w in refs.pop(sid):
                loc=w["start"],w["end"]
                a=address(panel,sid,*loc)
                b=base.pop(a)
                states={k:dev_one(w,v,k) if panel=="DEV" else web_one(w,v,compact[k],k)[0] for k,v in paths.items()}
                require(w["raw"]==b["raw"],a+" sözcük hizası")
                for k in ("iyelik","ortak"):
                    state,_,choice,ids,_=snapshot(states[k])
                    require((state,choice,ids)==(b[k+"_state"],b[k+"_choice"],b[k+"_ids"]),a+" P574 "+k)
                mark=focus.pop(loc,None)
                old=states["iyelik"]
                is_extra=snapshot(old)!=snapshot(states["ortak"])
                require(is_extra==bool(mark) and is_extra==(b["iyelik_effect"]!=b["ortak_effect"]),a+" kapsam")
                rec={k:b[k] for k in ("address","panel","raw","context","reference","a1","subset","shadow_hit",
                    "previous","P185_state","p571_state","iyelik_state","iyelik_choice","iyelik_ids","iyelik_effect",
                    "ortak_state","ortak_choice","ortak_ids","ortak_effect","bucket")}
                rec.update(target=b["ortak_effect"] if mark else "",family=mark["family"] if mark else "",
                    reason=mark["why"] if mark else "",left=mark["left"] if mark else [],right=mark["right"] if mark else [])
                for arm in ARMS:
                    v=states[arm]
                    changed=snapshot(v)!=snapshot(old)
                    require(changed==bool(mark and arm in mark["arms"]) and
                        (not changed or snapshot(v)==snapshot(states["ortak"])),a+" "+arm+" değişim")
                    effect="aynı"
                    if changed:
                        effect="kazanım" if old["state"]=="wrong" and v["state"]=="correct" else (
                            "kayıp" if old["state"]=="correct" and v["state"]=="wrong" else "diğer")
                    rec.update({arm+"_effect":effect,arm+"_state":v["state"],arm+"_choice":v["choice"] or "",
                                arm+"_ids":pack(v["ids"])})
                yield rec
            require(not focus,sid+" eşlenmemiş ek karar")
        require(not refs,panel+" referansları")
    require(not base and next(logs,None) is None,"Tam kaynak kapsamı")

def evaluate(out,tag,data,tick):
    rr=list(measure(out,tag,data,tick))
    groups={
        "correct":[v for v in rr if v["iyelik_state"]=="correct"],
        "blocks":[v for v in rr if v["P185_state"]=="wrong" and v["iyelik_state"]=="bpe"],
        "history":[v for v in rr if v["subset"] in ("original","additional") and v["shadow_hit"]=="True"],
        "prior15":[v for v in rr if v["iyelik_effect"]=="kazanım"],
        "old46":[v for v in rr if v["previous"]=="gained"],
        "recovered42":[v for v in rr if v["previous"]=="lost"],
        "gaps":[v for v in rr if v["bucket"] in ("parçacık","diğer eksik")]}
    require({k:len(g) for k,g in groups.items()}==dict(correct=22036,blocks=27,history=489,
             prior15=15,old46=46,recovered42=42,gaps=98),"İyelik koruma grupları")
    require(Counter(v["iyelik_state"] for v in groups["history"])=={"correct":484,"bpe":5},"Tarihsel panel")
    require(Counter(v["iyelik_state"] for v in rr)==dict(correct=22036,wrong=373,unknown=1297,bpe=4634,split=110),"Başlangıç")
    winners=[v for v in rr if v["target"]=="kazanım"]
    losses=[v for v in rr if v["target"]=="kayıp"]
    focus=[v for v in rr if v["target"]]
    alts=[v for v in rr if v["bucket"]=="doğrulanmış rakip"]
    require((len(rr),len(winners),len(losses),len(focus),len(alts))==(28450,7,5,12,42),"Hedef grupları")
    summary={}
    for arm in ARMS:
        col=arm+"_effect"
        c=Counter(x[col] for x in rr)
        kept={k:sum(v[col]=="aynı" for v in g) for k,g in groups.items()}
        wins=sum(x[col]=="kazanım" for x in winners)
        spared=sum(x[col]=="aynı" for x in losses)
        totals=dict(Counter(x[arm+"_state"] for x in rr))
        solved=sum(x[arm+"_state"]=="correct" for x in alts)
        require(wins==c["kazanım"] and c["kayıp"]==5-spared and c["diğer"]==0 and
                totals["correct"]==22036+wins-c["kayıp"] and totals["wrong"]==373-wins+c["kayıp"]
                and solved==15+wins,arm+" denge")
        panels={p:dict(gains=sum(x[col]=="kazanım" for x in winners if x["panel"]==p),
                       losses=sum(x[col]=="kayıp" for x in losses if x["panel"]==p)) for p in ("DEV","P225")}
        summary[arm]=dict(gains=wins,losses=c["kayıp"],spared=spared,solved=solved,kept=kept,
            totals=totals,panels=panels,preservation=all(kept[k]==len(g) for k,g in groups.items()))
    for name,group in (("kararlar.tsv.gz",rr),("inceleme_12.tsv",focus),("yedi_kazanim.tsv",winners),
        ("bes_kayip.tsv",losses),("koruma_22036.tsv.gz",groups["correct"]),("engel_27.tsv",groups["blocks"]),
        ("tarihsel_489.tsv",groups["history"]),("alternatif_42.tsv",alts),
        ("degisimler.tsv",[v for v in rr if any(v[k+"_effect"]!="aynı" for k in ARMS)])):
        write_table(out/name,group,list(rr[0]))
    return summary

def report(summary):
    names={"temkinli":"Temkinli","baglam":"Ek bağlam"}
    lines=["# P575 · İyelik kolundan başlayan 12 karar","",
        "P574 iyelik tabanında 22.036 doğru ve 373 yanlış kabul var. Aşağıdaki farklar bu tabana göredir.",
        "","| Kol | Ek kazanım / 7 | Önlenen kayıp / 5 | Kayıp | Doğru | Yanlış | İlk 42 içinde doğru |",
        "|---|---:|---:|---:|---:|---:|---:|"]
    for arm in ARMS:
        v=summary[arm]
        lines.append(f"| {names[arm]} | {v['gains']} | {v['spared']} | {v['losses']} | {v['totals']['correct']} | {v['totals']['wrong']} | {v['solved']} |")
    lines+=["","| Kol | 22.036 doğru | 27 engel | 489 tarihsel | 15 yeni doğru | 98 eksik sabit | Korumalar |",
            "|---|---:|---:|---:|---:|---:|---|"]
    for arm in ARMS:
        v=summary[arm]
        k=v["kept"]
        lines.append(f"| {names[arm]} | {k['correct']} | {k['blocks']} | {k['history']} | {k['prior15']} | {k['gaps']} | "+("geçti" if v["preservation"] else "incele")+" |")
    lines+=["","Önlenen kayıp, P574 ortak kolunda bozulan bir doğrunun iyelik tabanındaki kimlikleriyle kalmasıdır. Ek kazanıma sayılmaz.",
            "Tarihsel 489 konumda 484 doğru kabul ve beş BPE vardır. 12 kararın gerekçeleri inceleme_12.tsv içindedir.",
            "28.450 DEV ve P225 konumu üzerinden regresyon karşılaştırması yapıldı. Sonuçlar bağımsız başarı ölçümü değildir.",
            "Karşılaştırma kopyaları üretime aktarılmadı. P21 ve GitHub sürümü korunuyor.",""]
    return "\n".join(lines)
