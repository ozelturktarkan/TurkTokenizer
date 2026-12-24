"""TRAIN regresyonu. Başarı, önerinin tek başına kaynak yoluyla eşleşmesidir."""
from .bag import MODES
from .hazirla import PARTS

NAMES={"ekli33":"P533 ekli kök","ek32":"P532","ek33":"P533 ortak","kok34":"Kök denetimi",
       "bag34":"Bağ denetimi","dar34":"Dar ortak","ek34":"Ortak"}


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
    lines=["# P534 · Kök ve bağ seçimi","",
           f"{fmt(totals['eligible'])} uygun TRAIN konumunda P533 yeniden üretildi. "
           "Temel seçim ekli kök. Koruma hedefi 6.812 eşleşme.",""]
    for k in ("dar34","ek34"):
        z=panel[k]
        lines.append(f"- **{NAMES[k]}** koşulunda 52 kayıptan **{z['recovered']}** tanesi geri geldi. "
                     f"Yalnız P533 ortak koşulunun kazandığı 46 konumun **{z['extra']}** tanesi eşleşti. "
                     f"Diğer kazanım {z['other']}. Korunan **{fmt(z['retained'])}**, kayıp **{z['lost']}**, "
                     f"toplam **{fmt(z['total'])}** ve net fark **{z['net']:+d}**.")
    joint=panel["ek34"]
    lines+=["",f"Ortak koşulda 260 konumda {joint['focus_open']}, iki dalda {joint['active_open']} "
            f"ve ana alanda {m['ana','ek34']['wrong_single']} yanlış tek öneri kaldı. "
            f"373 ayrı gelecek konumunda {m['önceki açık','ek34']['changed']}, 284.294 dış konumda "
            f"{m['diğer','ek34']['changed']} değişim var.",
            "","## Aynı başlangıçtan yedi koşul","",
            "İlk üç satır eski kararları karşılaştırır. Her satırdaki değişim P533 ekli köke göre hesaplandı."]
    header("Koşul","Geri / 52","Ek / 46","Diğer / 18","Korundu / 6.812","Kayıp","Başka yanlış","Puan dışı değişim","Net","Toplam")
    for k in MODES:
        z=panel[k]
        row(NAMES[k],z["recovered"],z["extra"],z["other"],z["retained"],z["lost"],z["wrong_again"],
            z["unscored_change"],z["net"],z["total"])
    lines+=["","## İki farklı 6.812 kümesi","",
            "Yalnız ekli kökün eşleştirdiği 46 konum temel korumaya dahil. Yalnız ortak koşulun eşleştirdiği "
            "diğer 46 konum ek kazanım hedefidir. Tablodaki koruma kümeleri kesişir."]
    header("Koşul","P532 / 6.766","Ekli kök / 6.812","Ortak / 6.812","Yalnız ekli / 46",
           "Yalnız ortak / 46","Odak koruma / 143","Odak dışı / 6.669")
    for k in MODES:
        row(NAMES[k],*(m[g,k]["single_hit"] for g in ("eski koruma","koruma","ortak koruma","yalnız ekli",
                                                    "yalnız ortak","odak koruma","odak dışı koruma")))
    lines+=["","## Odak ve kontroller","",
            "İlk üç satır 260 öneri konumunu bölüşüyor. Bu alanda bir aday eksikliği var. "
            "Diğer satırlar iç içe geçebilir. Ölçülemeyen öneriler kazanım veya kayıp sayılmaz."]
    header("Küme","Sayı","Eski doğru","Dar doğru","Ortak doğru","Kazanım","Kayıp","Yanlış","Değişim")
    for g in (*PARTS,"odak","sağ komşu","aday eksiği","inceleme","risk","önceki açık","soru çifti",
              "K02.2","K04.2","K15.3","K16.2"):
        c=m[g,"ek34"]
        row(g,c["n"],m[g,"ekli33"]["single_hit"],m[g,"dar34"]["single_hit"],c["single_hit"],
            c["fixed"],c["lost"],c["wrong_single"],c["changed"])
    lines+=["",f"Ortak koşulda {data['review']['tied']} konumda eşit bağ kanıtı görüldü. "
            f"{data['review']['blocked']} konumda ekli kök korunarak bağ değişimi engellendi.",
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
            "- [260 karar](odak_260.tsv) · [Hedefler](hedefler.tsv) · [52 kayıp](kayip_52.tsv) · [Yalnız ortak](ortak_46.tsv)",
            "- [Yalnız ekli](ekli_46.tsv) · [Diğer açıklar](diger_18.tsv) · [6.812 ekli kök](koruma_6812.tsv) · [6.812 ortak](ortak_6812.tsv)",
            "- [P532 koruma](eski_6766.tsv) · [Odak koruma](odak_koruma_143.tsv) · [Odak dışı koruma](diger_6669.tsv) · [Aynı değişim](ayni_159.tsv)",
            "- [Farklı seçim](farkli_98.tsv) · [Eşit kanıt](esit_3.tsv) · [Sağ komşu](sag_28.tsv) · [Geri alınanlar](geri_alinan.tsv)",
            "- [Ek eşleşmeler](ek_eslesmeler.tsv) · [Tüm kazanımlar](kazanimlar.tsv) · [Yeni kayıplar](kayiplar.tsv) · [Başka yanlış](farkli_yanlis.tsv)",
            "- [Odakta kalanlar](odak_acik.tsv) · [İki dalda kalanlar](acik_kalan.tsv) · [Ortak koşul değişimleri](degisimler.tsv) · [Tüm değişimler](tum_degisimler.tsv)",
            "- [Gerekçeler](gerekceler.tsv) · [18 aday eksiği](puan_disi_18.tsv) · [373 kontrol](gelecek_373.tsv) · [Eski işaretler](eski_isaret_78.tsv)",
            "- [İki soru](baslik_cifti_2.tsv) · [Riskler](risk_17.tsv) · [Etiket şüpheleri](etiket_8.tsv) · [Kaynak](kaynak_9.tsv)",
            "- [Önceki 481](onceki_481.tsv) · [Çelişkiler](celiski_100.tsv) · [İki dal](etkin_5828.tsv) · [Ana alan](ana_11613.tsv)",
            "- [Koşullar](kosullar.tsv) · [Dallar](dallar.tsv) · [Kontroller](kontroller.json) · [Ölçüm](result.json)",
            "- [Girdiler](girdiler.json) · [İzler](izler.jsonl.gz) · [Makbuz](receipt.json)",
            ""]
    return "\n".join(lines)
