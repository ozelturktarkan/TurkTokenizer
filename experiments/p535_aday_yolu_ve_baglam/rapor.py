"""TRAIN regresyonu. Başarı, önerinin tek başına kaynak yoluyla eşleşmesidir."""
from .bag import MODES

NAMES={"ek34":"P534 ortak","dar34":"P534 dar","ekli33":"P533 ekli kök",
       "yol35":"Yalnız yeni yollar","bag35":"Yalnız eski yollar","dar35":"Dar ortak","ek35":"Ortak"}


def fmt(n):
    return f"{n:,}".replace(",",".")


def report(data,out):
    m={(r["scope"],r["mode"]):r for r in data["groups"]+data["branches"]}
    totals=data["totals"]
    def row(*cells):
        lines.append("| "+" | ".join(fmt(c) if isinstance(c,int) else str(c) for c in cells)+" |")
    def header(*cells):
        lines.append("")
        row(*cells)
        row("---",*(["---:"]*(len(cells)-1)))
    panel={z["mode"]:z for z in data["breakdown"]}
    j=panel["ek35"]
    c=m["ana","ek35"]
    lines=["# P535 · Aday yolu ve bağlam","",
           f"Ortak koşul, P534’teki 6.856 eşleşmenin **{fmt(j['retained'])}** tanesini korudu. "
           f"{j['lost']} kayıp ve {c['fixed']} kazanımla toplam **{fmt(j['total'])}** eşleşme elde edildi "
           f"(net {j['net']:+d}).","",
           f"Odaktaki 62 kazanımın {j['kept_gains']} tanesi korundu. "
           f"72 açıktan {j['recovered']+j['previous']+j['other']} tanesi kaynakla eşleşti. "
           f"Odak dışında {j['outside_changed']} seçim değişti. "
           f"İki dalda {j['active_open']} uyuşmazlık kaldı.","",
           f"{fmt(totals['eligible'])} uygun TRAIN konumunda önceki izler karşılaştırıldı. "
           "Sayılar tek önerinin kayıtlı kaynak yoluyla eşleşmesini gösterir. "
           "Koşullar araştırma amaçlıdır. Hiçbir değişiklik otomatik uygulanmadı.",
           "","## Önceki havuzda bulunmayan 15 kaynak yolu","",
           "15 yol da P21 adayları arasında ve izinliydi. Yeni öneri, inceleme için kaydedilen yolu da içerir. "
           "Yarışan sütunu ek kanıtla seçime girebilenleri gösterir. Son iki sütun seçilen kaynak yollarıdır."]
    header("Önceki engel","Konum","Yeni öneri","Yarışan","Dar seçim","Ortak seçim")
    stages=data["review"]["stages"]
    for z in [*stages,dict(family="Toplam",**{k:sum(r[k] for r in stages)
              for k in ("n","proposed","eligible","narrow","selected")})]:
        row(z["family"],z["n"],z["proposed"],z["eligible"],z["narrow"],z["selected"])
    lines+=["","## 134 konum ve koruma","",
            "Değişimler P534 ortak seçimine göredir. 15 yol, 72 açığın alt kümesidir. "
            "Odak dışı kazanım ve kayıplar toplamın içindedir."]
    header("Koşul","Korunan / 6.856","Kayıp","Kazanım","Net","Toplam","Başka yanlış","Puan dışı değişim")
    for k in MODES:
        b=panel[k]
        row(NAMES[k],b["retained"],b["lost"],m["ana",k]["fixed"],b["net"],b["total"],
            b["wrong_again"],b["unscored_change"])
    header("Koşul","Korunan / 62","Dönen / 18","Hedef / 38","Diğer / 16","Kaynak / 15",
           "Odakta açık","Dış kazanım","Dış kayıp","İki dalda açık")
    for k in MODES:
        b=panel[k]
        row(NAMES[k],b["kept_gains"],b["recovered"],b["previous"],b["other"],b["missed"],
            b["focus_open"],b["outside_fixed"],b["outside_lost"],b["active_open"])
    lines+=["",f"Ortak koşulda {data['review']['tied']} eşitlikte önceki seçim korundu. "
            "Aday eksiği olan 18 konum ve önceki 373 uyuşmazlık ayrı izlenir.",
            "","## Tüm tarama","",
            "Tek doğruluk yalnız kaynak adayı bulunan tek önerilerde hesaplanır. 100 önceki çelişki korunur."]
    header("Alan ve koşul","Uygun","Tek doğru","Tek yanlış","Tek ölçülemedi","Tek doğruluk","Çoklu","Çelişki","Sessiz","Değişim")
    for scope in ("ana","diğer","tümü"):
        for k in MODES:
            c=m[scope,k]
            n=c["single_hit"]+c["wrong_single"]
            ratio=("%"+format(100*c["single_hit"]/n,".2f").replace(".",",")) if n else "—"
            row(scope+" · "+NAMES[k],c["n"],c["single_hit"],c["wrong_single"],c["single"]-n,ratio,
                c["multi"],c["conflict"],c["silent"],c["changed"])
    lines+=["","## Eski kontroller","",
            "Önceki sapmalar temel satırda görünür. Seçici sütunlarında yalnız karşılaştırılabilir tek öneriler sayılır."]
    header("Koşul","Kişi dışı / 1.834","Zarf farkı / 41","Panel riski / 257","Doğru / 17 risk","Seçici sayısı","Olası düzeltme","Ters öneri")
    for k in MODES:
        p=data["protection"][k]
        c=m["tümü",k]
        row(NAMES[k],p["person_loss"],p["adv_loss"],p["panel_risk"],p["union_fixed"],
            c["selector"],c["corrected"],c["harmed"])
    lines+=["",f"{len(data['checks'])} yapay sınama geçti. Tarama {data['scan_seconds']:.1f} saniye, "
            f"kaynak ölçümü {data['review_seconds']:.1f} saniye sürdü. "
            "Mevcut TRAIN üzerindeki bu karşılaştırma bağımsız başarı ölçümü değildir. Eğitim ve üretim değişikliği yok.",
            "","## Dosyalar","",
            "- [15 yolun gerekçesi](aday_denetimi_15.tsv) · [Aşamalar](yol_ozeti.tsv) · [15 karar](onerilmemis_15.tsv) · [134 konum](odak_134.tsv)",
            "- [62 kazanım](kazanim_62.tsv) · [18 kayıp](kayip_18.tsv) · [38 hedef](hedef_38.tsv) · [16 diğer](diger_16.tsv)",
            "- [56 eski seçim](eski_secim_56.tsv) · [Eşitlik](esit_1.tsv) · [Önceki 260](onceki_260.tsv) · [36 fark](farkli_36.tsv)",
            "- [6.856 koruma](koruma_6856.tsv) · [Odak dışı koruma](diger_6794.tsv) · [Dar koruma](dar_6851.tsv) · [P533 koruma](eski_6812.tsv)",
            "- [Eski kayıplar](eski_kayip_35.tsv) · [Eski ekler](eski_ek_3.tsv) · [Sağ komşu](sag_28.tsv) · [Hedefler](hedefler.tsv)",
            "- [Kazanımlar](kazanimlar.tsv) · [Kayıplar](kayiplar.tsv) · [Başka yanlış](farkli_yanlis.tsv) · [Odakta kalanlar](odak_acik.tsv)",
            "- [İki dalda kalanlar](acik_kalan.tsv) · [Ortak değişimler](degisimler.tsv) · [Odak dışı](odak_disi_degisimler.tsv) · [Tüm değişimler](tum_degisimler.tsv)",
            "- [Gerekçeler](gerekceler.tsv) · [18 aday eksiği](puan_disi_18.tsv) · [373 kontrol](gelecek_373.tsv) · [Eski işaretler](eski_isaret_78.tsv)",
            "- [İki soru](baslik_cifti_2.tsv) · [Riskler](risk_17.tsv) · [Etiket şüpheleri](etiket_8.tsv) · [Kaynak](kaynak_9.tsv)",
            "- [Çelişkiler](celiski_100.tsv) · [İki dal](etkin_5828.tsv) · [Ana alan](ana_11613.tsv)",
            "- [Koşullar](kosullar.tsv) · [Dallar](dallar.tsv) · [Kontroller](kontroller.json) · [Ölçüm](result.json)",
            "- [Girdiler](girdiler.json) · [İzler](izler.jsonl.gz) · [Makbuz](receipt.json)",
            ""]
    return "\n".join(lines)
