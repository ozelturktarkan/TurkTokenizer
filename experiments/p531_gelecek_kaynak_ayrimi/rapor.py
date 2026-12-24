"""TRAIN regresyonu. Başarı, önerinin tek başına kaynak yoluyla eşleşmesidir."""
from .bag import MODES, REASONS

NAMES={"ek30":"P530 ek","sinir31":"Başlık","dar31":"Dar","ek31":"Ek","rakip31":"Gevşek karşılaştırma"}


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
    lines=["# P531 · Gelecek biçimlerinde dört grup ve kaynak incelemesi",""]
    for k in ("sinir31","dar31","ek31"):
        c=m["ana",k]
        lines.append(f"- **{NAMES[k]}** koşulunda 386 uyuşmazlığın {c['fixed']} tanesi kaynakla eşleşti. "
                     f"6.753 eski eşleşmenin {fmt(c['retained'])} tanesi korundu. "
                     f"Kayıp {c['lost']}, net {c['fixed']-c['lost']:+d}, toplam {fmt(c['single_hit'])}.")
    review=data["review"]
    lines+=["",f"Ek koşulda gelecek grubunda {m['gelecek','ek31']['wrong_single']} açık uyuşmazlık var. "
            f"İki kök eksiği puan dışı. Olası kaynak sorunları için işaretlenen {review['total']} konum "
            "puanlamada tutuldu.","","## Karşılaştırma","",
            "Başlık, dar ve ek koşulları birbirini kapsar. Gevşek karşılaştırma bağımsız olarak P530’dan başlar. "
            "Daha zayıf koşullarda korumanın ne ölçüde bozulduğunu gösterir."]
    header("Koşul","Düzeldi / 386","Farklı yanlış","Korundu / 549","Sabit / 6.204","Kayıp","Net","Toplam / 7.632","Gelecekte açık")
    for k in MODES:
        c=m["ana",k]
        row(NAMES[k],c["fixed"],c["wrong_again"],m["etkin koruma",k]["single_hit"],
            m["sabit koruma",k]["single_hit"],c["lost"],f"{c['fixed']-c['lost']:+d}",c["single_hit"],
            m["gelecek",k]["wrong_single"])
    lines+=["","## Dört grup","",
            "Dört grupta 937 konum var. 386 açık konum ve 549 eşleşme puanlanıyor. İki kök eksiği ayrıca sayılıyor."]
    header("Grup","Koşul","Toplam","Başlangıçta açık","Düzeldi","Korundu","Kayıp","Kalan yanlış","Net")
    for code,title in REASONS.items():
        for k in MODES:
            c=m[code,k]
            row(title,NAMES[k],c["n"],m[code,"ek30"]["wrong_single"],c["fixed"],c["retained"],c["lost"],
                c["wrong_single"],f"{c['fixed']-c['lost']:+d}")
    lines+=["","## Olası kaynak sorunları","",
            "İşaretler otomatik inceleme önerileridir. Aynı konum birden fazla satırda yer alabilir. "
            "Farklı bağlamlardaki etiketler tek başına hata kanıtı sayılmaz.",
            f"Başlangıçta işaretlenen {review['prior_open']} uyuşmazlık ve {review['prior_matched']} eşleşme var. "
            f"Ek koşuldan sonra işaretli konumların {review['still_open']} tanesinde uyuşmazlık sürüyor. "
            "Ana ölçümde ilk kaynak yolları geçerli."]
    header("İşaret","Konum","Önce açık","Ek düzeltti","Ek kaybetti","Sonra açık")
    for item in review["counts"]:
        row(item["topic"],item["n"],item["prior_open"],item["fixed"],item["lost"],item["still_open"])
    lines+=["","## Kontroller","",
            "Önceki 40 konum, diğer 36 kazanım ve iki bulunma örneği ayrı 77 konumda örtüşür. "
            "Eski 14 kaynak incelemesiyle bu aşamadaki geniş işaret listesi ayrı raporlanır."]
    header("Koşul","Ayrı / 77","Önceki / 40","Diğer / 36","Bulunma / 2","Çoğul baş / 14","Eski inceleme / 14",
           "Kısa bağlam / 10","Puan dışı değişim","Dış değişim")
    for k in MODES:
        row(NAMES[k],*(m[group,k]["single_hit"] for group in
            ("ayrı","önceki kırk","diğer kazanım","bulunma","çoğul baş","kaynak izleme","eş bağlam")),
            m["eksik",k]["changed"],m["diğer",k]["changed"])
    lines+=["","## Tüm uygun konumlar",
            "",f"{fmt(totals['sentences'])} cümlede {fmt(totals['tokens'])} metin konumu, "
            f"{fmt(totals['eligible'])} uygun konum. {fmt(totals['primary'])} ana, {fmt(totals['comparison'])} dış konum.",
            f"Kaynak yolu bulunan {fmt(totals['present'])}, aday eksiği bulunan {fmt(totals['gap'])}, "
            f"diğer {fmt(totals['outside'])} konum var. Doğruluk oranının paydası yalnız puanlanabilen tek önerilerdir."]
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
            "- [937 karar](etkin_937.tsv) · [386 açık](odak_386.tsv) · [549 eşleşme](etkin_koruma_549.tsv) · [Dört grup](dort_grup.tsv)",
            "- [Koruma](koruma_6753.tsv) · [77 kontrol](ayri_77.tsv) · [Önceki 40](onceki_40.tsv) · [Diğer kazanımlar](diger_36.tsv) · [Bulunma](bulunma_2.tsv)",
            "- [Kaynak adayları](kaynak_adaylari.tsv) · [İşaretler](kaynak_ozeti.tsv) · [Kısa bağlam](sekilde_10.tsv)",
            "- [Tüm değişimler](tum_degisimler.tsv) · [Ek sonrası açıklar](acik_kalan.tsv)",
            "- [Çoğul başlar](cogul_bas_14.tsv) · [Kaynak incelemesi](kaynak_inceleme_14.tsv) · [Kök eksikleri](kok_eksigi_2.tsv)",
            "- [Eski riskler](risk_17.tsv) · [Kaynak](kaynak_9.tsv) · [Etiket farkları](etiket_8.tsv) · [Çelişkiler](celiski_100.tsv)",
            "- [Ek değişimler](degisimler.tsv) · [Ek kayıplar](kayiplar.tsv) · [Gerekçeler](gerekceler.tsv) · [Ana alan](ana_11613.tsv)",
            "- [Koşullar](kosullar.tsv) · [Dallar](dallar.tsv) · [Kontroller](kontroller.json) · [Ölçüm](result.json)",
            "- [Girdiler](girdiler.json) · [İzler](izler.jsonl.gz) · [Makbuz](receipt.json)",""]
    return "\n".join(lines)
