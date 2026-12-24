"""TRAIN regresyonu. Başarı, önerinin tek başına kaynak yoluyla eşleşmesidir."""
from .bag import MODES

NAMES={"ek35":"P535 ortak","ek34":"P534 ortak","eski36":"Eski seçenekler",
       "incele36":"Önceki inceleme","ad36":"K02.2 yeni","iyelik36":"K04.2 yeni",
       "dar36":"Dar ortak","ek36":"Ortak"}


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
    j=panel["ek36"]
    lines=["# P536 · Dört grupta aday seçimi","",
           f"P535’teki 6.884 eşleşmeden **{fmt(j['retained'])}** tanesi korundu. "
           f"{j['fixed']} kazanım ve {j['lost']} kayıpla dört ana dalda **{fmt(j['total'])}** eşleşme var "
           f"(net {j['net']:+d}).","",
           f"363 uyuşmazlıktan {j['focus_open']} tanesi açık kaldı. "
           f"Yeni kayıplarla birlikte iki dalda {j['active_open']} uyuşmazlık var. "
           f"Odak dışında {j['outside_changed']} seçim değişti. Önceki 28 kazanımın {j['kept_gains']} tanesi korundu.","",
           f"{fmt(totals['eligible'])} uygun TRAIN konumunun kayıtları karşılaştırıldı. "
           "Kaynakla eşleşme tek önerinin kayıtlı yolla aynı olduğunu gösterir. "
           "Kaynak etiketleri ve üretim seçimi korunur.",
           "","## Kaynak yolunun dört gruptaki durumu","",
           "Öneri sütununda yalnız incelemeye alınan yollar da sayılır. Yarışan sütunu kanıt düzeyi en az 1 olanları, "
           "tek grup sütunu yalnız ilgili kural açıkken kaynakla eşleşenleri gösterir. Son iki sütun birleşik seçimlerdir."]
    header("Grup","Konum","Öneri","Yarışan","Tek grup","Dar","Ortak","Açık")
    stages=data["review"]["stages"]
    total=dict(group="Toplam",**{k:sum(r[k] for r in stages)
               for k in ("n","proposed","eligible","single","narrow","selected")})
    for z in [*stages,total]:
        row(z["group"],z["n"],z["proposed"],z["eligible"],z["single"],z["narrow"],z["selected"],z["n"]-z["selected"])
    lines+=["","## 6.884 eşleşmenin durumu","",
            "Bütün farklar P535 ortak seçimine göre hesaplandı. "
            "Önceki 44 açık, 363 konumun içindedir. P535’te kazanılan 28 konum koruma listesindedir."]
    header("Koşul","Korunan","Kayıp","Kazanım","Net","Toplam","Başka yanlış","Puan dışı değişim","Odak dışı değişim")
    for k in MODES:
        b=panel[k]
        row(NAMES[k],b["retained"],b["lost"],b["fixed"],b["net"],b["total"],
            b["wrong_again"],b["unscored_change"],b["outside_changed"])
    header("Koşul","Eski / 37","İnceleme / 93","K02.2 / 139","K04.2 / 94","Korunan / 28","Açık / 44","Açık / 363","İki dalda açık")
    for k in MODES:
        b=panel[k]
        row(NAMES[k],b["old"],b["weak"],b["noun"],b["possessor"],b["kept_gains"],
            b["previous_open"],b["focus_open"],b["active_open"])
    lines+=["",f"Ortak seçimde eşitlik nedeniyle korunan karar sayısı {data['review']['tied']}. "
            "İki dalda 18 aday eksiği puan dışındadır. Diğer dallardaki 373 önceki açık ayrıca izlenir.",
            "","## Tüm tarama","",
            "Tek doğruluk yalnız kaynak adayının bulunduğu tek önerilerde hesaplanır. 100 çelişki ayrı izlenir."]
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
            "- [363 adres](odak_363.tsv) · [Kaynak yolu ve gerekçe](aday_denetimi_363.tsv) · [Aşamalar](yol_ozeti.tsv) · [Hedefler](hedefler.tsv)",
            "- [37 eski seçim](eski_secim_37.tsv) · [93 inceleme](inceleme_93.tsv) · [139 ad](ad_139.tsv) · [94 iyelik](iyelik_94.tsv)",
            "- [6.884 koruma](koruma_6884.tsv) · [5.447 etkin](etkin_koruma_5447.tsv) · [1.437 sabit](sabit_koruma_1437.tsv) · [6.856 eski](eski_6856.tsv)",
            "- [Önceki 134](onceki_134.tsv) · [44 açık](eski_acik_44.tsv) · [15 yol](eski_yol_15.tsv) · [28 kazanım](kazanim_28.tsv)",
            "- [Kazanımlar](kazanimlar.tsv) · [Kayıplar](kayiplar.tsv) · [Farklı yanlışlar](farkli_yanlis.tsv) · [Odakta kalanlar](odak_acik.tsv)",
            "- [İki dalda kalanlar](acik_kalan.tsv) · [Ortak değişimler](degisimler.tsv) · [Odak dışı](odak_disi_degisimler.tsv) · [Tüm değişimler](tum_degisimler.tsv)",
            "- [Gerekçeler](gerekceler.tsv) · [18 aday eksiği](puan_disi_18.tsv) · [373 kontrol](gelecek_373.tsv) · [Eski işaretler](eski_isaret_78.tsv)",
            "- [İki soru](baslik_cifti_2.tsv) · [Riskler](risk_17.tsv) · [Etiket şüpheleri](etiket_8.tsv) · [Kaynak](kaynak_9.tsv)",
            "- [Çelişkiler](celiski_100.tsv) · [İki dal](etkin_5828.tsv) · [Ana alan](ana_11613.tsv)",
            "- [Koşullar](kosullar.tsv) · [Dallar](dallar.tsv) · [Kontroller](kontroller.json) · [Ölçüm](result.json)",
            "- [Girdiler](girdiler.json) · [İzler](izler.jsonl.gz) · [Makbuz](receipt.json)",
            ""]
    return "\n".join(lines)
