"""Kararlar kapandıktan sonra kaynak, konum ve kimlik denetimi."""
from collections import Counter
from experiments.p563_uc_sistem_dev_web.hazirla import pack
from experiments.p563_uc_sistem_dev_web.karar import dev_one,web_one,archived_web
from experiments.p563_uc_sistem_dev_web.olcum import write_table
from experiments.p563_uc_sistem_dev_web.veri import address,dev_reference,web_reference
from .hazirla import C,D,rows,read,stream,require,digest
from .izler import ARMS,predictions,project,signature

def evaluate(out,tag,data,tick):
    path=out/"izler.jsonl.gz"
    require(read(out/"iz_makbuzu.json")==dict(preparation=tag,hash=digest(path),sentences=2497,slots=28065),"Kapalı kararlar")
    base={x["address"]:x for x in rows(C/"kararlar.tsv.gz")}
    cases={x["address"]:x for x in rows(D/"yerel_388.tsv")}
    require(len(base)==28450 and len(cases)==388,"Adres listesi")
    logs=stream(path)
    records=[]
    for panel in ("DEV","P225"):
        tick(panel+" · kaynak yolları ve korumalar")
        refs=dev_reference() if panel=="DEV" else web_reference()[0]
        for doc,live in zip(data[panel],predictions(C,panel,data[panel]),strict=True):
            line=next(logs)
            sid=doc["sentence"]
            require((line["panel"],line["sentence"])==(panel,sid),sid+" sıra")
            paths={"p571":live["spans"]}
            for arm in ARMS:
                paths[arm]=project(paths["p571"],line["trace"],arm)
                require(signature(paths[arm])==line["hashes"][arm],sid+" kol")
            compact={k:archived_web(v) for k,v in paths.items()} if panel=="P225" else {}
            why={(paths["p571"][int(i)]["start"],paths["p571"][int(i)]["end"]):d["reason"] for i,d in line["trace"].items()}
            for w in refs.pop(sid):
                a=address(panel,sid,w["start"],w["end"])
                b=base.pop(a)
                case=cases.pop(a,{})
                require((b["p571_state"]=="wrong")==bool(case) and b["raw"]==w["raw"],a+" adres")
                states={k:dev_one(w,v,k) if panel=="DEV" else web_one(w,v,compact[k],k)[0] for k,v in paths.items()}
                old=states["p571"]
                def key(v):
                    return v["state"],v["route"],pack(v["ids"]),v["choice"] or "",v["root"] or ""
                require(key(old)==tuple(b["p571_"+k] for k in ("state","route","ids","choice","root")),a+" P571")
                rec={k:b[k] for k in ("address","panel","raw","context","a1","reference","subset","previous",
                                      "shadow_hit","P185_state","p571_state","p571_choice","p571_ids")}
                rec.update(group=case.get("group",""),bucket=case.get("bucket",""),
                           reason=why.get((w["start"],w["end"]),""))
                for arm in ARMS:
                    v=states[arm]
                    changed=key(v)!=key(old)
                    effect="aynı"
                    if changed:
                        if old["state"]=="correct":
                            effect="kayıp"
                        elif old["state"]=="wrong":
                            effect="kazanım" if v["state"]=="correct" else "farklı yanlış"
                        else:
                            effect="diğer değişim"
                    rec.update({arm+"_state":v["state"],arm+"_choice":v["choice"] or "",arm+"_ids":pack(v["ids"]),
                                arm+"_effect":effect})
                records.append(rec)
        require(not refs,panel+" referanslar")
    require(not cases and not base and next(logs,None) is None and len(records)==28450,"Tam kapsam")
    summary={}
    def save_table(name,items):
        write_table(out/name,items,list(records[0]))
    save_table("kararlar.tsv.gz",records)
    targets=[r for r in records if r["p571_state"]=="wrong"]
    alts=[r for r in targets if r["bucket"]=="doğrulanmış rakip"]
    gaps=[r for r in targets if r["a1"]=="absent"]
    require((len(targets),len(alts),len(gaps))==(388,42,98),"Hedefler")
    save_table("inceleme_388.tsv",targets)
    save_table("alternatif_42.tsv",alts)
    save_table("aday_eksik_98.tsv",gaps)
    save_table("degisimler.tsv",[r for r in records if any(r[k+"_effect"]!="aynı" for k in ARMS)])
    groups=dict(correct=[r for r in records if r["p571_state"]=="correct"],
                blocks=[r for r in records if r["P185_state"]=="wrong" and r["p571_state"]=="bpe"],
                history=[r for r in records if r["subset"] in ("original","additional") and r["shadow_hit"]=="True"],
                previous_gains=[r for r in records if r["previous"]=="gained"],
                previous_recovered=[r for r in records if r["previous"]=="lost"],gaps=gaps)
    require([len(v) for v in groups.values()]==[22021,27,489,46,42,98],"Koruma kapsamı")
    for arm in ARMS:
        col=arm+"_effect"
        counts=Counter(r[col] for r in records)
        keep={g:sum(r[col]=="aynı" for r in data) for g,data in groups.items()}
        total=dict(Counter(r[arm+"_state"] for r in records))
        gains=counts["kazanım"]
        losses=counts["kayıp"]
        require(total.get("correct",0)==22021+gains-losses and total.get("wrong",0)==388-gains+losses,
                arm+" ölçüm dengesi")
        summary[arm]=dict(gains=gains,losses=losses,other_wrong=counts["farklı yanlış"],other=counts["diğer değişim"],
            matched_alternatives=sum(r[col]=="kazanım" for r in alts),kept=keep,totals=total,
            preservation=all(keep[g]==len(data) for g,data in groups.items()) and not counts["farklı yanlış"]
                         and not counts["diğer değişim"])
    require((summary["dar"]["gains"],summary["dar"]["losses"])==(15,1),"P570 dar kolu")
    return summary

def report(summary):
    lines=["# P574 · Yanlış kabuller için aday karşılaştırması","",
           "P571'in 28.450 konumu yeniden değerlendirildi. Her kolda yalnız karşılaştırma kopyasındaki aday değişir.",
           "","| Kol | Kazanım | Kayıp | 42 içinde kazanım | Doğru kabul | Yanlış kabul | Farklı yanlış | Diğer değişim |",
           "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for k,v in summary.items():
        lines.append(f"| {k} | {v['gains']} | {v['losses']} | {v['matched_alternatives']} | {v['totals'].get('correct',0)} | {v['totals'].get('wrong',0)} | {v['other_wrong']} | {v['other']} |")
    lines+=["","| Kol | 22.021 doğru | 27 engel | 489 tarihsel | 46 kazanım | 42 geri alınan | 98 eksik sabit | Korumalar |",
            "|---|---:|---:|---:|---:|---:|---:|---|"]
    for k,v in summary.items():
        lines.append("| "+k+" | "+" | ".join(map(str,v["kept"].values()))+" | "+("geçti" if v["preservation"] else "incele")+" |")
    lines+=["","Dar kol P570 tekrarıdır. İyelik kolu eylem adının kişi ve dış hâlini sınar. Ortak kol buna diğer bağlamları ekler.",
        "42 alternatif ve geri alınmış 42 eski doğru ayrı gruplardır. Tarihsel 489, 484 doğru kabul ve beş BPE konumundan oluşur.",
        "Adayı eksik konumlar ayrı izlendi. Korumaların geçmesi yayın kararı vermez. P571 ve GitHub sürümü değişmedi.",
        "Bu bir DEV ve P225 regresyon ölçümüdür. Yeni A3 veya A2 uygulanmadı. Canlıya aktarım için ayrı kalibrasyon gerekir.",""]
    return "\n".join(lines)
