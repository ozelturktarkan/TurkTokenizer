"""Ham kaynakla uyum ve önceki ajan taslağı aynı sayaca girmez."""
from collections import Counter
import json
from .hazirla import require, table


def describe(key):
    root,pos,tags,end=json.loads(key)
    text=root+" · "+pos
    if tags:
        text+=" + "+" + ".join(t[0] for t in tags)
    return text+(" → "+end if end!=pos else "")


def report(r,out):
    def fmt(v):
        return f"{v:,}".replace(",",".") if type(v)==int else str(v).replace("|",r"\|").replace("\n"," ")
    def row(*values):
        return "| "+" | ".join(map(fmt,values))+" |"
    def header(*labels):
        return [row(*labels),"|---|"+"---:|"*(len(labels)-1)]
    names={"kanit":"P523 dar kanıt","ek":"P523 ek bağlam","ortak":"P524 ortak"}
    g={(v["scope"],v["mode"]):v for v in r["groups"]}
    z=g["değişen","ortak"]
    keep=g["koruma","ortak"]
    items=table(out/"odak_14.tsv")
    disputed=[x for x in items if x["disputed"]=="1"]
    require(len(disputed)==r["totals"]["disputed"]==8,"Sekiz kaynak ve taslak ayrımı")
    lines=["# P524 · Yedi uyuşmazlık ve yedi “tarihi” kullanımı","",
        f"**Ortak kural 1.022 eşleşmenin {fmt(keep['single_hit'])} tanesini korudu.** "
        f"Koruma kaybı {keep['lost']}. Önceki ek bağlamda açık kalan yedi konumun "
        f"{g['açık','ortak']['single_hit']} tanesi kaynakla eşleşti. "
        f"Önceki iki yeni kaybın {g['ilk kayıp','ortak']['single_hit']} tanesi geri geldi.","",
        f"Dar kanıta göre 1.036 konumda {z['fixed']} düzeltme, {z['lost']} kayıp ve "
        f"{z['wrong_again']} yanlıştan başka yanlışa geçiş görüldü. Net doğru farkı {z['fixed']-z['lost']:+d}. "
        "Sayılar özgün kaynak yollarına göredir. Taslakla uyum bu sayıları değiştirmez.","",
        "## Özgün kaynakla eşleşen tek öneriler","",
        *header("Koşul","Önceki yedide eşleşme / 7","Tarihi / 7","Odak / 14","Koruma / 1.022","Toplam / 1.036","Eski / 991","İki kayıp / 2")]
    for k,label in names.items():
        lines.append(row(label,*(g[s,k]["single_hit"] for s in ("açık","tarihi","odak","koruma","değişen","eski koruma","ilk kayıp"))))
    lines+=["","İlk 991 eşleşmenin 989’u koruma grubunda, ikisi odakta. Alt gruplar toplama yeniden eklenmez. "
           "Açık yedili P523 ek bağlamına göre tanımlandı. Düzeltme ve kayıplar P523 dar kanıtına göre sayıldı.","",
           "## Kaynakla taslağın ayrıldığı sekiz konum","",
           *header("Koşul","Yalnız kaynak","Yalnız taslak","İkisi de farklı","Sıfat taslağı / 4","İyelik kontrolü / 3")]
    for k,label in names.items():
        # review bütün 14 konumu içerir. “Diğer” kararı iki grupta da olabilir.
        v=Counter(x[k+"_review"] for x in disputed)
        require(v["yalnız kaynak"]+v["yalnız taslak"]+v["diğer"]==len(disputed)
                and v["yalnız kaynak"]==g["inceleme",k]["single_hit"],k+" inceleme toplamı")
        adj=sum(x["cohort"]=="tarihi" and x[k+"_review"]=="yalnız taslak" for x in disputed)
        lines.append(row(label,v.get("yalnız kaynak",0),v.get("yalnız taslak",0),v.get("diğer",0),adj,
                         g["iyelik",k]["single_hit"]))
    lines+=["","İlk üç sütun sekiz olası etiket uyuşmazlığını böler. Sıfat sütunu bunların içindeki dört “tarihi” örneğidir. "
            "Üç iyelik kontrolü kaynakla taslağın birleştiği ayrı örneklerdir. Ajan taslağı bağımsız insan doğrulaması sağlamaz.",
            "","## 14 kararın gerekçesi","",
            *header("Konum","Bağlam","Kaynak","Ortak karar","Taslakla karşılaştırma","Kural")]
    for x in items:
        rule=json.loads(x["rule"])
        why=rule["reason"] or "Dar kanıt korundu"
        if rule["reason"] and not rule["selected"] and rule["options"]!=json.loads(x["kanit"]):
            why+=" (yol seçilmedi)"
        lines.append(row(x["address"],x["context"],describe(x["gold"]),describe(json.loads(x["ortak"])[0]),
                         x["ortak_review"],why))
    lines+=["","[Sekiz olası etiket sorununun adayları ve önceki gerekçeler](aday_etiket_8.tsv). "
            "“İkisi” kaynak ve taslağın birlikte eşleştiğini belirtir. “Diğer” her iki yoldan da farklıdır.",
            "","## Kapsam ve koruma","",
            *header("Alan ve koşul","Konum","Doğru tek","Yanlış tek","Uyum","Çoklu","Çelişki","Sessiz")]
    for y in r["groups"]:
        if y["scope"] in ("ana","diğer","tümü"):
            n=y["single_hit"]+y["wrong_single"]
            rate=("%"+f"{100*y['single_hit']/n:.2f}".replace(".",",")) if n else "—"
            lines.append(row(y["scope"]+" · "+names[y["mode"]],y["n"],y["single_hit"],y["wrong_single"],
                             rate,y["multi"],y["conflict"],y["silent"]))
    lines+=["","Uyum yalnız kaynak yolu erişilebilir tek öneriler üzerinden hesaplandı. 8.050 eksik aday ve "
            "468 kapsam dışı konum seçici hatası sayılmadı. 10.577 sabit ana ve 284.294 dış konum değişmedi. "
            "1.580 sabit yanlış ve 100 çelişki açık kaldı.","",
            *header("Koşul","Eski doğru / 22","Hassas / 63","Yapı / 44","Risk / 17 doğru",
                    "Kişi kaybı / 1.834","Zarf kaybı / 41","Panel riski / 257")]
    for k,label in names.items():
        p=r["protection"][k]
        lines.append(row(label,g["eski kayıp",k]["single_hit"],g["hassas",k]["single_hit"],
                         g["yapı kazanımı",k]["single_hit"],p["union_fixed"],p["person_loss"],p["adv_loss"],p["panel_risk"]))
    lines+=["","## Eski seçiciyle karşılaştırma","",
            *header("Koşul","Karşılaştırılabilir","Olası düzeltme","Doğruya ters","Yeni risk","Giderilen risk")]
    for k,label in names.items():
        y=g["tümü",k]
        lines.append(row(label,y["selector"],y["corrected"],y["harmed"],y["new_harm"],y["removed_harm"]))
    lines+=["","P523 kararları 295.907 uygun konumda doğrulandı. "
            f"{len(r['checks'])} yapay sınama geçti. Tarama {r['scan_seconds']:.2f} sn, ölçüm ve tablo işlemleri "
            f"{r['review_seconds']:.2f} sn sürdü. İç TRAIN geliştirme incelemesidir. P21, etiketler ve model seçimleri korunuyor. "
            "Eğitim, kalibrasyon ve kapalı TEST kullanımı yok.","",
            " · ".join(f"[{label}]({file})" for label,file in (
              ("14 konum","odak_14.tsv"),("Önceki yedi uyuşmazlık","acik_7.tsv"),("Tarihi","tarihi_7.tsv"),
              ("1.022 koruma","koruma_1022.tsv"),("Eski 991","eski_991.tsv"),("17 risk","risk_17.tsv"),
              ("Önceki kaynak incelemesi","kaynak_incelemesi_26.tsv"),("Çelişkiler","celiski_100.tsv"),
              ("Koşullar","kosullar.tsv"),("Dallar","dallar.tsv"),("Değişenler","degisimler.tsv"),
              ("Girdiler","girdiler.json"),("Kontroller","kontroller.json"),("Sonuç","result.json"),("Makbuz","receipt.json")))]
    if r.get("recovered_from"):
        lines+=["","## Rapor onarımı","",
                f"İlk koşuda ({r['recovered_from']}) tarama tamamlandı. Seçici sütununun TSV gösterimi "
                "düzeltilince aynı kayıtlar üzerinden rapor tamamlandı. Sekiz konumluk tablo yalnız kaynakla "
                "taslağın ayrıldığı kayıtları sayar. Sınamalar ve tarama yinelenmedi. "
                "Ölçüm süresi tamamlanan raporlamaya aittir."]
    return "\n".join(lines)+"\n"
