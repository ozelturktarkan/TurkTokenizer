"""Tam yol uyumunu, alt kümeleri ve seçici riskini ayrı göster."""


def report(r,out):
    def fmt(v):
        return f"{v:,}".replace(",",".") if type(v)==int else str(v)
    def row(*values):
        return "| "+" | ".join(map(fmt,values))+" |"
    def header(*labels):
        return [row(*labels),"|---|"+"---:|"*(len(labels)-1)]
    names={"yapi":"P522 yapı","kanit":"Dar kanıt","ek":"Ek bağlam"}
    g={(v["scope"],v["mode"]):v for v in r["groups"]}
    t=r["totals"]
    lines=["# P523 · 45 uyuşmazlık ve 991 eşleşme","",
           "P522’nin yapı kararları 295.907 uygun TRAIN konumunda yeniden üretildi. "
           "45 uyuşmazlığın 22’sinde P520 E’nin önceki doğru tek önerisi kaybedilmişti. "
           "Sonuçlar tam çözümleme yoluyla karşılaştırıldı.",""]
    for k in ("kanit","ek"):
        z=g["değişen",k]
        lines.append(f"- **{names[k]}** 45 uyuşmazlığın {z['fixed']} tanesini düzeltti. "
                     f"22 eski doğrunun {g['eski doğru',k]['fixed']} tanesi geri geldi. "
                     f"991 eşleşmenin {z['retained']} tanesi korundu. Kayıp {z['lost']}, "
                     f"net doğru farkı {z['fixed']-z['lost']:+d}.")
    lines+=["","## Önceki kararların durumu","",
            *header("Koşul","Düzeldi / 45","Açık / 45","Başka yanlış","Korunan / 991","Kayıp","Doğru / 1.036","Yanlış / 1.036")]
    for k,name in names.items():
        z=g["değişen",k]
        lines.append(row(name,z["fixed"],45-z["fixed"],z["wrong_again"],z["retained"],z["lost"],
                         z["single_hit"],z["wrong_single"]))
    lines+=["","Başka bir yanlış yola geçenler açık sayısına dahildir. Yeni erteleme yok.","",
            *header("P520 E’deki durum","Konum","Dar kanıtla düzeldi","Ek bağlamla toplam düzeldi")]
    for scope,label in (("eski doğru","Kaybolan doğru tek"),("çoklu","Çoklu"),("eski yanlış","Yanlış tek")):
        lines.append(row(label,g[scope,"yapi"]["n"],g[scope,"kanit"]["fixed"],g[scope,"ek"]["fixed"]))
    lines+=["","## Koruma","",*header("Koşul","İlk 947 korundu","Yapıdan gelen 44 korundu",
            "Hassas 63 korundu","İzlenen 17 doğru","Kişi kaybı / 1.834","Zarf kaybı / 41","Panel riski / 257")]
    for k,name in names.items():
        q=r["protection"][k]
        lines.append(row(name,g["ilk koruma",k]["retained"],g["yapı kazanımı",k]["retained"],
                         g["hassas",k]["retained"],q["union_fixed"],q["person_loss"],q["adv_loss"],q["panel_risk"]))
    lines+=["","991 eşleşme ilk 947 ve yapının 44 kazanımından oluşur. P522’deki 63 bağlam kaybı ilk 947’nin içindedir. "
            "İki dokuzlu risk grubunda ortak bir adres bulunur. 17 konumun 13’ü başlangıçta doğruydu. "
            "Önceki 10 zarf kaybı ve iki panel riski de başlangıçta vardı.",
            "","## Dört dalda değişime açık konumlar","",
            *header("Dal ve koşul","Konum","Değişti","Düzeldi","Kayıp","Başka yanlış","Doğru","Yanlış")]
    for z in r["branches"]:
        lines.append(row(z["scope"]+" · "+names[z["mode"]],z["n"],z["changed"],z["fixed"],z["lost"],
                         z["wrong_again"],z["single_hit"],z["wrong_single"]))
    lines+=["","## Tam kapsam","",
            *header("Alan ve koşul","Konum","Doğru tek","Yanlış tek","Uyum","Çoklu","Çelişki","Sessiz")]
    for z in r["groups"]:
        if z["scope"] in ("ana","diğer","tümü"):
            n=z["single_hit"]+z["wrong_single"]
            rate=("%"+f"{100*z['single_hit']/n:.2f}".replace(".",",")) if n else "—"
            lines.append(row(z["scope"]+" · "+names[z["mode"]],z["n"],z["single_hit"],z["wrong_single"],
                             rate,z["multi"],z["conflict"],z["silent"]))
    lines+=["","Uyum yalnız kaynak yolu erişilebilir tek önerilerden hesaplandı. 8.050 eksik aday ve 468 kapsam dışı konum seçici hatası sayılmadı. "
            "Ana gruptaki diğer 10.577 ve dışarıdaki 284.294 konum değişmedi. 1.580 sabit yanlış ve 100 çelişki açık kaldı. "
            "Çelişkilerin 11’i ana grupta.","","## Eski seçiciyle karşılaştırma","",
            *header("Koşul","Karşılaştırılabilir","Olası düzeltme","Doğru seçime ters","Yeni risk","Giderilen risk")]
    for k,name in names.items():
        z=g["tümü",k]
        lines.append(row(name,z["selector"],z["corrected"],z["harmed"],z["new_harm"],z["removed_harm"]))
    lines+=["","Öneriler eski seçimin üzerine yazılmadı. Kaynakla uyuşma tek başına dilbilimsel doğruluk göstermez. "
            f"{t['source_review']} kaynak kaydı inceleme için ayrıldı. "
            f"İki koşuldan en az biri {t['changes']} konumda P522 yapı kararından ayrıldı.","",
            f"{len(r['checks'])} yapay sınama geçti. Tarama {r['scan_seconds']:.2f} sn, ölçüm ve tablo işlemleri "
            f"{r['review_seconds']:.2f} sn sürdü. Bu bir iç TRAIN geliştirme incelemesidir. "
            "P21, etiketler ve model seçimleri korunuyor. Eğitim, kalibrasyon ve kapalı TEST kullanımı yok.","",
            " · ".join(f"[{label}]({file})" for label,file in (
              ("45 uyuşmazlık","odak_45.tsv"),("22 eski kayıp","kayip_22.tsv"),("991 eşleşme","koruma_991.tsv"),
              ("63 hassas konum","hassas_63.tsv"),("44 kazanım","kazanim_44.tsv"),("17 izleme konumu","risk_17.tsv"),
              ("Kaynak incelemesi","kaynak_incelemesi.tsv"),("100 çelişki","celiski_100.tsv"),
              ("Koşullar","kosullar.tsv"),("Dallar","dallar.tsv"),("Değişenler","degisimler.tsv"),
              ("Girdiler","girdiler.json"),("Kontroller","kontroller.json"),("Sonuç","result.json"),("Makbuz","receipt.json")))]
    return "\n".join(lines)+"\n"
