"""Koruma ve risk tablolarıyla TRAIN incelemesi."""


def report(r,out):
    if r.get("recovered_from"):
        timing=(f"İlk koşuda {len(r['checks'])} yapay sınama geçti. Tarama {r['scan_seconds']:.2f} sn sürdü. "
                "Rapor, kayıtlı kararlar ve tablolardan tamamlandı. İlk raporlama süresi kaydedilemedi. "
                "Sınamalar ve tarama tekrarlanmadı. ")
    else:
        timing=(f"{len(r['checks'])} yapay sınama geçti. Tarama {r['scan_seconds']:.2f} sn, "
                f"kaynak ve tablo işlemleri {r['review_seconds']:.2f} sn sürdü. ")
    def show(x):
        return f"{x:,}".replace(",",".") if type(x)==int else str(x)
    def row(*values):
        return "| "+" | ".join(map(show,values))+" |"
    def header(*labels):
        return [row(*labels),"|---|"+"---:|"*(len(labels)-1)]
    def rate(x):
        n=x["single_hit"]+x["wrong_single"]
        return ("%"+f"{100*x['single_hit']/n:.2f}".replace(".",",")) if n else "—"
    names={"dar":"P521 dar","yapi":"Yapı","baglam":"Yapı ve bağlam"}
    groups={(g["scope"],g["mode"]):g for g in r["groups"]}
    t=r["totals"]
    lines=["# P522 · Dar koşulun 1.036 değişikliği","",
           "**P521 dar kararları 295.907 konumda yeniden üretildi.** "
           f"İki yeni koşuldan en az biri {show(t['changes'])} konumda farklı karar verdi. "
           "Önceki eşleşmelerin adresleri yalnız ölçüm için kullanıldı.",""]
    for k in ("yapi","baglam"):
        x=groups["değişen",k]
        lines.append(f"- **{names[k]}** 89 uyuşmazlığın {x['fixed']} tanesini düzeltti. "
                     f"947 eski eşleşmenin {x['retained']} tanesini korudu. "
                     f"Net doğru farkı {x['fixed']-x['lost']:+d}.")
    lines+=["","## 89 uyuşmazlık ve 947 koruma","",
            *header("Koşul","Düzeldi","Hâlâ farklı / 89","Başka yanlış","Korunan / 947","Kayıp","Doğru / 1.036","Toplam yanlış")]
    for k,label in names.items():
        x=groups["değişen",k]
        lines.append(row(label,x["fixed"],89-x["fixed"],x["wrong_again"],x["retained"],x["lost"],x["single_hit"],x["wrong_single"]))
    lines+=["","Bir yanlışın başka bir yanlışla yer değiştirmesi düzeltme sayılmaz. Yeni koşullar tek öneriyi ertelemez. "
            "Çelişkilerin tamamı açık bırakıldı.","","## Dallar","",
            *header("Dal ve koşul","Konum","Değişti","Düzeldi","Kayıp","Başka yanlış","Doğru tek","Yanlış tek")]
    for z in r["branches"]:
        lines.append(row(z["scope"]+" · "+names[z["mode"]],z["n"],z["changed"],z["fixed"],z["lost"],
                         z["wrong_again"],z["single_hit"],z["wrong_single"]))
    lines+=["","Bu dal tablosunda yalnız P521 dar koşulunun E’ye göre değiştirdiği 1.036 konum var. "
            "Dört dalın diğer 10.577 konumu ve dışarıdaki 284.294 konum değişmedi. "
            "Daha önce değişmemiş 1.580 yanlış bu turda açık kaldı.","","## Kapsam karşılaştırması","",
            *header("Grup ve koşul","Konum","Doğru tek","Yanlış tek","Teklerde uyum","Çoklu","Çelişki","Sessiz")]
    for g in r["groups"]:
        if g["scope"] in ("ana","tümü","diğer"):
            lines.append(row(g["scope"]+" · "+names[g["mode"]],g["n"],g["single_hit"],g["wrong_single"],
                             rate(g),g["multi"],g["conflict"],g["silent"]))
    lines+=["","Payda kaynak yolu erişilebilir tek önerilerdir. 8.050 aday eksiği ve diğer 468 kapsam dışı konum seçici hatası sayılmadı.",
            "","## Koruma grupları","",
            *header("Koşul","Risk düzeldi / 9","Destek geri geldi / 9","Tekil düzelme / 17",
                    "Kişi kaybı / 1.834","Zarf kaybı / 41","Panel riski / 257")]
    for k,label in names.items():
        p=r["protection"][k]
        lines.append(row(label,p["risk_fixed"],p["multi_recovered"],p["union_fixed"],p["person_loss"],
                         p["adv_loss"],p["panel_risk"]))
    lines+=["","Önceki iki dokuzlu grubun bir adresi ortak. Eski 100 çelişkinin 11’i ana grupta. "
            "P521 dar temelinde 10 zarf kaybı ve iki panel riski zaten vardı.","",
            *header("Tüm alan","Ortak seçici","Olası düzeltme","Eski doğruya ters","Yeni risk","Giderilen risk")]
    for k,label in names.items():
        x=groups["tümü",k]
        lines.append(row(label,x["selector"],x["corrected"],x["harmed"],x["new_harm"],x["removed_harm"]))
    lines+=["","Bu karşılaştırma eski seçimin üzerine tek öneri yazılsaydı oluşabilecek etkiyi gösterir. Hiçbir seçim değiştirilmedi.","",
            f"Kaynak inceleme tablosunda {show(t['source_review'])} kayıt var. Önceden işaretlenen örnekler ve "
            "aynı yazımın birden fazla kaynak yolu bulunan kullanımları birlikte gösterildi. "
            "Farklı okuma tek başına etiket hatası kanıtı değildir.","",
            timing+"Aynı TRAIN kayıtlarındaki geliştirme incelemesidir. Genelleme ölçülmedi. "
            "P21, etiket ve model seçimleri sabit. Eğitim, kalibrasyon ve kapalı TEST kullanımı yok.","",
            " · ".join(f"[{label}]({file})" for label,file in (
                ("89 uyuşmazlık","odak_89.tsv"),("947 eşleşme","koruma_947.tsv"),("17 izleme konumu","risk_17.tsv"),
                ("Kaynak incelemesi","kaynak_incelemesi.tsv"),("100 çelişki","celiski_100.tsv"),
                ("Koşullar","kosullar.tsv"),("Dallar","dallar.tsv"),("Değişiklikler","degisimler.tsv"),
                ("Girdiler","girdiler.json"),("Kontroller","kontroller.json"),("Sonuç","result.json"),("Makbuz","receipt.json")))]
    return "\n".join(lines)+"\n"
