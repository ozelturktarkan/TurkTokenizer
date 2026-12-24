"""Etiketler ve 20 hedef yalnız kayıtlı kararlar kapandıktan sonra okunur."""
from collections import Counter
from experiments.p563_uc_sistem_dev_web.hazirla import pack
from experiments.p563_uc_sistem_dev_web.karar import dev_one,web_one,archived_web
from experiments.p563_uc_sistem_dev_web.veri import address,dev_reference,web_reference
from experiments.p563_uc_sistem_dev_web.olcum import write_table
from experiments.p575_iyelik_ve_ek_kararlar.olcum import snapshot
from .hazirla import prev,RUN,require,read,rows,stream
from .izler import ARMS,views,seal,batches,signature

def measure(out,tag,data,tick):
    require(read(out/"iz_makbuzu.json")==seal(out,tag),"P576 kapalı izler")
    saved={x["address"]:x for x in rows(RUN/"kararlar.tsv.gz")}
    targets={x["address"]:x for x in read(prev.HERE/"kosu_incelemesi.json")["remaining_alternatives"]}
    require(len(saved)==28450 and len(targets)==20,"P575 inceleme listesi")
    refs={"DEV":dev_reference(),"P225":web_reference()[0]}
    logs=stream(out/"izler.jsonl.gz")
    last=None
    for panel,doc,base,_,_n in batches(data):
        if last!=panel:
            tick(panel+" · tam kaynak yolları ve korumalar")
            last=panel
        sid=doc["sentence"]
        line=next(logs)
        require((line["panel"],line["sentence"])==(panel,sid),sid+" sıra")
        paths=views(base,line["trace"])
        require({k:signature(v) for k,v in paths.items()}==line["hashes"],sid+" kapalı diziler")
        compact={k:archived_web(v) for k,v in paths.items()} if panel=="P225" else {}
        lookup={(v["start"],v["end"]):v for v in line["trace"].values()}
        require(len(lookup)==len(line["trace"]),sid+" tekil aday sınırları")
        for w in refs[panel].pop(sid):
            loc=w["start"],w["end"]
            a=address(panel,sid,*loc)
            b=saved.pop(a)
            target=targets.pop(a,None)
            proposal=lookup.pop(loc,None)
            states={k:dev_one(w,v,k) if panel=="DEV" else web_one(w,v,compact[k],k)[0] for k,v in paths.items()}
            old=states["baglam"]
            state,_,choice,ids,_=snapshot(old)
            require((w["raw"],state,choice,ids)==(b["raw"],b["baglam_state"],b["baglam_choice"],b["baglam_ids"]),
                    a+" P575 tabanı")
            require(bool(target)==(b["bucket"]=="doğrulanmış rakip" and state=="wrong"),a+" hedef")
            if target:
                require(proposal and proposal["alt"]==b["reference"] and target["raw"]==b["raw"]
                        and (panel=="DEV" or proposal["ids"]==w["full_ids"]),a+" doğrulanmış rakip")
            v=proposal or {}
            row={k:b[k] for k in ("address","panel","raw","context","reference","a1","subset","shadow_hit",
                        "previous","P185_state","p571_state","bucket","baglam_state","baglam_choice","baglam_ids")}
            row.update(prior_target=b["target"],target=bool(target),group=target["group"] if target else "",
                       family=target["family"] if target else "",has_pair=bool(proposal),
                       same_ids=bool(v.get("same_ids")),alternative=v.get("alt",""),alt_ids=v.get("ids",[]),
                       left=v.get("left",[]),right=v.get("right",[]),reason=v.get("why",""))
            for arm in ARMS:
                cur=states[arm]
                changed=snapshot(cur)!=snapshot(old)
                require(changed==bool(proposal and arm in proposal["arms"]),a+" "+arm+" karar")
                effect="aynı"
                if changed:
                    require(old["route"]==cur["route"]=="MORPH" and old["ids"]!=cur["ids"]==v["ids"]
                            and cur["choice"]==v["alt"] and not row["same_ids"],a+" farklı fiziksel yol")
                    if state=="wrong":
                        effect="kazanım" if cur["state"]=="correct" else "farklı yanlış"
                    elif state=="correct":
                        effect="kayıp"
                    else:
                        effect="diğer değişim"
                row.update({arm+"_state":cur["state"],arm+"_choice":cur["choice"] or "",
                            arm+"_ids":pack(cur["ids"]),arm+"_effect":effect})
            yield row
        require(not lookup,sid+" eşlenmemiş aday çifti")
    require(not saved and not targets and not any(refs.values()) and next(logs,None) is None,"P576 kapsamı")

def evaluate(out,tag,data,tick):
    rr=list(measure(out,tag,data,tick))
    goals=[x for x in rr if x["target"]]
    equal=[x for x in goals if x["same_ids"]]
    all42=[x for x in rr if x["bucket"]=="doğrulanmış rakip"]
    require(Counter(x["group"] for x in goals)=={"kök türü":12,"ek zinciri veya son tür":7,"kök":1}
            and len(equal)==2 and len(all42)==42,"20 hedef ve kimlikler")
    require(Counter(x["baglam_state"] for x in rr)==dict(correct=22043,wrong=366,unknown=1297,bpe=4634,split=110)
            and len(rr)==28450 and sum(x["has_pair"] for x in rr)==411 and sum(x["same_ids"] for x in rr)==89,
            "Başlangıç sayıları")
    groups=dict(correct=[x for x in rr if x["baglam_state"]=="correct"],
        blocks=[x for x in rr if x["P185_state"]=="wrong" and x["baglam_state"]=="bpe"],
        history=[x for x in rr if x["subset"] in ("original","additional") and x["shadow_hit"]=="True"],
        prior22=[x for x in all42 if x["baglam_state"]=="correct"],
        prevented5=[x for x in rr if x["prior_target"]=="kayıp"],
        other248=[x for x in rr if x["bucket"]=="yeni seçim kanıtı gerekli"],
        gaps=[x for x in rr if x["bucket"] in ("parçacık","diğer eksik")],
        old46=[x for x in rr if x["previous"]=="gained"],recovered42=[x for x in rr if x["previous"]=="lost"])
    require({k:len(g) for k,g in groups.items()}==dict(correct=22043,blocks=27,history=489,prior22=22,
            prevented5=5,other248=248,gaps=98,old46=46,recovered42=42),"P576 korumaları")
    require(Counter(x["baglam_state"] for x in groups["history"])=={"correct":484,"bpe":5},"Tarihsel panel")
    summary={}
    for arm in ARMS:
        col=arm+"_effect"
        effects=Counter(x[col] for x in rr)
        kept={k:sum(x[col]=="aynı" for x in group) for k,group in groups.items()}
        totals=Counter(x[arm+"_state"] for x in rr)
        wins=sum(x[col]=="kazanım" for x in goals)
        losses=effects["kayıp"]
        gains=effects["kazanım"]
        solved=sum(x[arm+"_state"]=="correct" for x in all42)
        require(totals["correct"]==22043+gains-losses and totals["wrong"]==366-gains+losses
                and solved==kept["prior22"]+wins and all(x[col]=="aynı" for x in equal),arm+" sayı dengesi")
        panels={p:dict(gains=sum(x[col]=="kazanım" for x in rr if x["panel"]==p),
                       losses=sum(x[col]=="kayıp" for x in rr if x["panel"]==p)) for p in ("DEV","P225")}
        summary[arm]=dict(gains=gains,target_gains=wins,remaining=20-wins,solved=solved,losses=losses,
            other_wrong=effects["farklı yanlış"],other=effects["diğer değişim"],
            outside=sum(x[col]!="aynı" for x in rr if not x["target"]),
            families={fam:sum(x["group"]==fam and x[col]=="kazanım" for x in goals)
                      for fam in ("kök türü","ek zinciri veya son tür","kök")},
            totals=dict(totals),kept=kept,panels=panels,
            preservation=all(kept[k]==len(group) for k,group in groups.items()) and
                         not effects["farklı yanlış"] and not effects["diğer değişim"])
    for name,group in (("kararlar.tsv.gz",rr),("inceleme_20.tsv",goals),("ayni_kimlik.tsv",equal),
        ("koruma_22043.tsv.gz",groups["correct"]),("engel_27.tsv",groups["blocks"]),
        ("tarihsel_489.tsv",groups["history"]),("alternatif_42.tsv",all42),
        ("degisimler.tsv",[x for x in rr if any(x[k+"_effect"]!="aynı" for k in ARMS)]),
        ("kayiplar.tsv",[x for x in rr if any(x[k+"_effect"]=="kayıp" for k in ARMS)])):
        write_table(out/name,group,list(rr[0]))
    return summary

def report(summary):
    names={"yapisal":"Yapısal","genis":"Geniş"}
    lines=["# P576 · Kalan 20 alternatif","",
        "P575 ek bağlam kolu 22.043 doğru ve 366 yanlış kabulle başladı. 20 hedeften ikisi aynı token kimliklerini paylaşır. "
        "Bu ikisinde çözümleme farkı ayrıca kaydedildi ve seçim korundu.",
        "","| Kol | Hedef / 20 | Tüm kazanımlar | Kayıp | Doğru | Yanlış | İlk 42 içinde doğru | Hedef dışı değişim |",
        "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for arm in ARMS:
        v=summary[arm]
        lines.append(f"| {names[arm]} | {v['target_gains']} | {v['gains']} | {v['losses']} | {v['totals']['correct']} | {v['totals']['wrong']} | {v['solved']} | {v['outside']} |")
    lines+=["","| Kol | 22.043 doğru | 27 engel | 489 tarihsel | 22 kazanım | 5 önlenen kayıp | 248 diğer | 98 eksik | Koruma |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---|"]
    for arm in ARMS:
        v=summary[arm]
        k=v["kept"]
        lines.append(f"| {names[arm]} | {k['correct']} | {k['blocks']} | {k['history']} | {k['prior22']} | {k['prevented5']} | {k['other248']} | {k['gaps']} | "+("geçti" if v["preservation"] else "incele")+" |")
    lines+=["","| Kol | Kök türü / 12 | Ek veya son tür / 7 | Kök / 1 | Farklı yanlış | Diğer değişim |",
            "|---|---:|---:|---:|---:|---:|"]
    for arm in ARMS:
        v=summary[arm]
        k=v["families"]
        lines.append(f"| {names[arm]} | {k['kök türü']} | {k['ek zinciri veya son tür']} | {k['kök']} | {v['other_wrong']} | {v['other']} |")
    lines+=["","Ayrıntılar inceleme_20.tsv, ayni_kimlik.tsv, degisimler.tsv ve kayiplar.tsv dosyalarında.",
        "Tarihsel grupta 484 doğru kabul ve beş BPE var. Tüm korumalar seçim ve kimlik dizileriyle ölçüldü.",
        "28.450 DEV ve P225 konumu üzerinde geliştirme denetimi yapıldı. Kural tasarımında bu örnekler incelendi. "
        "Bağımsız test yapılmadı. P21, P571 ve yayımlanan paket değişmedi.",""]
    return "\n".join(lines)
