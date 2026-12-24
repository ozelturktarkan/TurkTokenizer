"""TRAIN regresyonu. Başarı, önerinin tek başına kaynak yoluyla eşleşmesidir."""
from .bag import MODES

NAMES={"dar36":"P536 dar","ek36":"P536 geniş","kok37":"Ad ve türetim",
       "kesme37":"Kesme ve iyelik","diger37":"Diğer türler","bag37":"Ek fiil",
       "dar37":"P537 dar","ek37":"P537 ortak","yorum37":"Kaynak yorumu"}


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
    j=panel["ek37"]
    lines=["# P537 · Kök sınırı ve ek fiil","",
           f"P537 ortak koşulu 6.918 kaynak eşleşmesinin **{fmt(j['retained'])}** tanesini korudu. "
           f"P536 geniş koşulunun 16 ek kazanımından **{j['extra']}** tanesini aldı. "
           f"Diğer kazanım sayısı {j['beyond']}, kayıp sayısı {j['lost']}.","",
           f"Dört ana dalda toplam **{fmt(j['total'])}** eşleşme (net {j['net']:+d}). "
           f"Önceki beş kayıptan {j['rescued']} tanesinde dar koşulun seçimi korundu. "
           f"28 adres dışında {j['outside_changed']} seçim değişti. "
           f"İki dalda {j['active_open']} uyuşmazlık kaldı.","",
           f"{fmt(totals['eligible'])} uygun TRAIN konumu karşılaştırıldı. "
           "Kaynakla eşleşme tek önerinin kayıtlı yolla aynı olduğunu gösterir. "
           "Kaynak etiketleri ve üretim seçimi korundu.",
           "","## Dört grupta kaynak eşleşmesi","",
           "28 adresten 27’si puanlanabilir. “Sorumluluğu” için aday türü eksik. "
           "Kazanım ve kayıp P537 ortak seçiminin P536 dar seçimine göre farkıdır."]
    header("Grup","Konum","Puanlanan","P536 dar","P536 geniş","P537 dar","P537 ortak","Yorum","Kazanım","Kayıp")
    stages=data["review"]["stages"]
    total=dict(group="Toplam",**{k:sum(r[k] for r in stages)
               for k in ("n","scored","before","broad","tight","selected","shadow","fixed","lost")})
    for z in [*stages,total]:
        row(z["group"],z["n"],z["scored"],z["before"],z["broad"],z["tight"],z["selected"],z["shadow"],z["fixed"],z["lost"])
    lines+=["","## 6.918 eşleşme ve 16 ek kazanım","",
            "6.934, iki eski eşleşme listesinin birleşimidir. Yeni koşullar için ölçülen toplamlar aşağıdadır. "
            "Yorum koşulu, olası kaynak sorunlarının sayılara etkisini ayrı gösterir."]
    header("Koşul","Korunan","Kayıp","Ek / 16","Diğer kazanım","Net","Toplam","Başka yanlış","Puan dışı değişim")
    for k in MODES:
        b=panel[k]
        row(NAMES[k],b["retained"],b["lost"],b["extra"],b["beyond"],b["net"],b["total"],
            b["wrong_again"],b["unscored_change"])
    header("Koşul","Korunan / 5","Korunan / 34","Eşitlik / 1","Ek fiil / 2","Tartışmalı / 4",
           "Odak dışı kazanım","Odak dışı kayıp","İki dalda açık")
    for k in MODES:
        b=panel[k]
        row(NAMES[k],b["rescued"],b["earlier"],b["tie"],b["copula"],b["questioned"],
            b["outside_fixed"],b["outside_lost"],b["active_open"])
    lines+=["",f"Ortak koşulda eşitlik nedeniyle korunan karar sayısı {data['review']['tied']}. "
            "Dört kaynak yorumu 28 adresin içindedir. İki dalda 18 aday eksiği puan dışındadır.",
            "","## Tüm tarama","",
            "Tek doğruluk yalnız kaynak adayının bulunduğu tek önerilerde hesaplanır. 100 çelişki ayrıca izlenir."]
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
            "- [28 adres](odak_28.tsv) · [Aday yolu ve gerekçe](aday_denetimi_28.tsv) · [Gruplar](yol_ozeti.tsv) · [Hedefler](hedefler.tsv)",
            "- [Ad ve türetim](turetim_10.tsv) · [Kesme ve iyelik](kesme_5.tsv) · [Diğer kazanımlar](diger_10.tsv) · [Bağlam](baglam_3.tsv)",
            "- [24 koşul farkı](karsilastirma_24.tsv) · [16 ek kazanım](ek_kazanim_16.tsv) · [5 kayıp](genis_kayip_5.tsv) · [İki farklı yanlış](eski_farkli_2.tsv)",
            "- [Sorumluluğu](puan_disi_1.tsv) · [Eşitlik](esitlik_1.tsv) · [Ek fiil](ek_fiil_2.tsv) · [Dört kaynak yorumu](kaynak_kontrol_4.tsv)",
            "- [6.918 koruma](koruma_6918.tsv) · [Geniş seçim](genis_6929.tsv) · [Etkin koruma](etkin_koruma_5481.tsv) · [Sabit koruma](sabit_koruma_1437.tsv)",
            "- [Önceki 34 kazanım](dar_kazanim_34.tsv) · [Önceki 363 adres](onceki_363.tsv) · [93 inceleme](inceleme_93.tsv) · [18 aday eksiği](puan_disi_18.tsv)",
            "- [Kazanımlar](kazanimlar.tsv) · [Kayıplar](kayiplar.tsv) · [Farklı yanlışlar](farkli_yanlis.tsv) · [Odakta kalanlar](odak_acik.tsv)",
            "- [İki dalda kalanlar](acik_kalan.tsv) · [Ortak değişimler](degisimler.tsv) · [Odak dışı](odak_disi_degisimler.tsv) · [Tüm değişimler](tum_degisimler.tsv)",
            "- [Gerekçeler](gerekceler.tsv) · [373 kontrol](gelecek_373.tsv) · [İki soru](baslik_cifti_2.tsv) · [Riskler](risk_17.tsv)",
            "- [Çelişkiler](celiski_100.tsv) · [İki dal](etkin_5828.tsv) · [Ana alan](ana_11613.tsv)",
            "- [Koşullar](kosullar.tsv) · [Dallar](dallar.tsv) · [Kontroller](kontroller.json) · [Ölçüm](result.json)",
            "- [Girdiler](girdiler.json) · [İzler](izler.jsonl.gz) · [Makbuz](receipt.json)",
            ""]
    return "\n".join(lines)
