"""TRAIN regresyonu. Başarı, önerinin tek başına kaynak yoluyla eşleşmesidir."""
from .bag import MODES

NAMES={"ek27":"P527 ek","dar28":"P528 dar","ek28":"P528 ek"}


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
    lines=["# P528 · Değişen gelecek zamanı ve sıfat-fiil kararları","",
           "P527 ek koşuluna göre mevcut TRAIN kayıtlarındaki tam çözümleme yolları karşılaştırıldı.",""]
    for k in MODES[1:]:
        prior=m["kayıp",k]
        other=m["farklı yanlış",k]
        keep=m["koruma",k]
        c=m["ana",k]
        lines.append(f"- **{NAMES[k]}** koşulunda 20 kaybın {prior['fixed']} tanesi geri geldi. "
                     f"18 farklı yanlışın {other['fixed']} tanesi düzeldi. "
                     f"{fmt(keep['retained'])} eşleşme korundu, {keep['lost']} yeni kayıp var. "
                     f"Net değişim {c['fixed']-c['lost']:+d}, toplam {fmt(c['single_hit'])} doğru tek öneri.")
    lines+=["","## Değişen 117 karar","",
            "20 kayıp, 18 farklı yanlış ve 79 eski kazanım aynı kurallardan geçti. "
            "İlk iki grup 38 hedefi oluşturuyor. Diğer 6.582 eşleşme sabit karşılaştırmadır."]
    header("Koşul","Geri geldi / 20","Düzeldi / 18","Aynı yanlış","Başka yanlış","Kalan / 38",
           "Korundu / 79","Sabit / 6.582","Yeni kayıp","Net")
    for k in MODES:
        f=m["odak",k]
        c=m["koruma",k]
        row(NAMES[k],m["kayıp",k]["fixed"],m["farklı yanlış",k]["fixed"],f["n"]-f["changed"],
            f["wrong_again"],f["wrong_single"],m["etkin koruma",k]["retained"],
            m["sabit koruma",k]["retained"],c["lost"],f["fixed"]-c["lost"])
    lines+=["","Dağılım P527 ek koşulunun seçtiği okuma üzerinden verilir. "
            "Rakip havuzuna P526’daki sıfat-fiil yolu da dahildir. İzinli sütunu kişi kısıtı sonrasını gösterir."]
    header("Önceki karar","Hedef","Kaynak adaylarda","Havuzda","İzinli","Dar düzeltme","Ek düzeltme")
    for r in data["coverage"]:
        row(r["chosen_family"],r["n"],r["in_candidates"],r["in_rivals"],r["permitted"],r["dar28"],r["ek28"])
    lines+=["","## Ayrı kontroller","",
            "Kaynak inceleme örnekleri 117 kararla örtüşür. Çoğul başların yedisi eski doğru, yedisi eski kayıptır. "
            "Bu gruplar toplama tekrar eklenmez. Etiketler korunmuştur."]
    header("Koşul","Kaynak örneği doğru / 14","Çoğul baş doğru / 14","Aynı yanlış / 433",
           "Kök eksiği / 2","Dış değişim","Çelişki","Toplam koruma / 6.661")
    for k in MODES:
        row(NAMES[k],m["kaynak izleme",k]["single_hit"],m["çoğul",k]["single_hit"],
            m["sabit hedef",k]["wrong_single"],m["eksik",k]["gap"],m["diğer",k]["changed"],
            m["tümü",k]["conflict"],m["koruma",k]["retained"])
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
    header("Koşul","Kaynak / 9","Etiket farkı / 8","Önceki eksikte değişim / 5","Eski yanlış / 452","Önceki açık / 33","Yeni seçici riski")
    for k in MODES:
        row(NAMES[k],m["kaynak",k]["single_hit"],m["inceleme",k]["wrong_single"],m["önceki eksik",k]["changed"],
            m["diğer eski",k]["wrong_single"],m["kalan",k]["wrong_single"],m["tümü",k]["new_harm"])
    lines+=["",f"{len(data['checks'])} yapay sınama geçti. Tarama {data['scan_seconds']:.1f} saniye, "
            f"kaynak ölçümü {data['review_seconds']:.1f} saniye sürdü. Bağımsız değerlendirme yapılmadı.",
            "","## Dosyalar","",
            "- [Odak](odak_38.tsv) · [Çoğul başlar](cogul_bas_14.tsv) · [Koruma](koruma_6661.tsv) · [Etkin grup](etkin_117.tsv)",
            "- [Kaynak incelemesi](kaynak_inceleme_14.tsv) · [Değişmeyen 433 hedef](sabit_433.tsv)",
            "- [Rakipler](rakipler.tsv) · [Kök eksikleri](kok_eksigi_2.tsv) · [Ana grup](ana_11613.tsv)",
            "- [Koşullar](kosullar.tsv) · [Dallar](dallar.tsv) · [Gerekçeler](gerekceler.tsv)",
            "- [Ek koşuldaki değişiklikler](degisimler.tsv) · [Ek koşuldaki kayıplar](kayiplar.tsv) · [Etiket farkları](etiket_8.tsv) · [Karşılaştırmalar](kaynak_9.tsv)",
            "- [Eski riskler](risk_17.tsv) · [Çelişkiler](celiski_100.tsv) · [Kontroller](kontroller.json)",
            "- [Ölçüm](result.json) · [Girdiler](girdiler.json) · [İzler](izler.jsonl.gz) · [Makbuz](receipt.json)",""]
    return "\n".join(lines)
