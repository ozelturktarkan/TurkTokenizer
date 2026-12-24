"""TRAIN regresyonu. Başarı, önerinin tek başına kaynak yoluyla eşleşmesidir."""
from .bag import MODES

NAMES={"dar26":"P526 dar","dar27":"P527 dar","ek27":"P527 ek"}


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
    lines=["# P527 · Gelecek zaman, sıfat-fiil ve adlaşma","",
           "Karşılaştırma temeli P526 dar. Ölçüm mevcut TRAIN konumlarında yapıldı.",""]
    for k in MODES[1:]:
        focus=m["odak",k]
        prior=m["eski kayıp",k]
        c=m["koruma",k]
        net=focus["fixed"]+prior["fixed"]-c["lost"]
        lines.append(f"- **{NAMES[k]}** koşulunda 530 hedeften {focus['fixed']} tanesi kaynakla eşleşti. "
                     f"Yedi eski kayıptan {prior['fixed']} tanesi geri geldi. "
                     f"{fmt(c['retained'])} eşleşme korundu, {c['lost']} eşleşme kaybedildi. Net değişim {net:+d}.")
    lines+=["","14 çoğul başın yedisi koruma grubunda, yedisi eski kayıplarda. Bu konumlar ikinci kez sayılmadı.",
            "Üretim kararları ve etiketler değişmedi. Eğitim yapılmadı.",
            "","## 530 hedef ve kaynak yoluna erişim",
            "","Kaynak yolu önce özgün adaylarda, sonra kuralların ayırdığı rakiplerde ve varsa kişi kısıtından sonra aranır. "
            "Son iki sütun kaynakla eşleşen seçimleri gösterir."]
    header("Kaynak çözümlemesi","Hedef","Adaylarda","Rakiplerde","İzinli","Dar doğru","Ek doğru")
    for r in data["coverage"]:
        row(r["source_group"],r["n"],r["in_candidates"],r["in_rivals"],r["permitted"],r["dar27"],r["ek27"])
    row("Toplam",*(sum(r[f] for r in data["coverage"]) for f in ("n","in_candidates","in_rivals","permitted","dar27","ek27")))
    header("Koşul","Düzeldi","Aynı yanlış","Başka yanlış","Kalan / 530","Yeni kayıp / 475","Sabit / 6.127","Net")
    for k in MODES:
        f=m["odak",k]
        c=m["ana",k]
        row(NAMES[k],f["fixed"],f["n"]-f["changed"],f["wrong_again"],f["wrong_single"],
            m["etkin koruma",k]["lost"],m["sabit koruma",k]["retained"],c["fixed"]-c["lost"])
    lines+=["","Net değişim 530 hedefteki düzeltmeler ve yedi eski kayıptan geri gelenlerin toplamından yeni kayıpların çıkarılmasıyla hesaplandı.",
            "","## Çoğul başlar ve koruma",
            "","1.014 etkin konumda 530 odak, 475 eski doğru, yedi eski kayıp ve puanlanamayan iki kök eksikliği var. "
            "6.127 doğru öneri P526 yolunda sabit kaldı."]
    header("Koşul","Çoğul korundu / 7","Geri geldi / 7","Doğru / 14","Etkin koruma / 475","Toplam koruma / 6.602","Kök eksiğinde değişim / 2")
    for k in MODES:
        row(NAMES[k],m["çoğul koruma",k]["retained"],m["eski kayıp",k]["fixed"],m["çoğul",k]["single_hit"],
            m["etkin koruma",k]["retained"],m["koruma",k]["retained"],m["eksik",k]["changed"])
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
            "- [Odak](odak_530.tsv) · [Çoğul başlar](cogul_bas_14.tsv) · [Koruma](koruma_6602.tsv) · [Etkin grup](etkin_1014.tsv)",
            "- [Rakipler](rakipler.tsv) · [Kök eksikleri](kok_eksigi_2.tsv) · [Ana grup](ana_11613.tsv)",
            "- [Koşullar](kosullar.tsv) · [Dallar](dallar.tsv) · [Gerekçeler](gerekceler.tsv)",
            "- [Değişiklikler](degisimler.tsv) · [Kayıplar](kayiplar.tsv) · [Etiket farkları](etiket_8.tsv) · [Karşılaştırmalar](kaynak_9.tsv)",
            "- [Eski riskler](risk_17.tsv) · [Çelişkiler](celiski_100.tsv) · [Kontroller](kontroller.json)",
            "- [Ölçüm](result.json) · [Girdiler](girdiler.json) · [İzler](izler.jsonl.gz) · [Makbuz](receipt.json)",""]
    return "\n".join(lines)
