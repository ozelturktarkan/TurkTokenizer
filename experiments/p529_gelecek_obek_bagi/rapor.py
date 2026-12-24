"""TRAIN regresyonu. Başarı, önerinin tek başına kaynak yoluyla eşleşmesidir."""
from .bag import MODES

NAMES={"ek28":"P528 ek","kapali29":"Kapalı","bag29":"Bağ","dar29":"P529 dar","ek29":"P529 ek"}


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
    lines=["# P529 · Gelecek biçimlerinde öbek ve yargı bağı","",
           "P528 ek kararları temel alındı. Mevcut TRAIN üzerinde tam çözümleme yolları karşılaştırıldı.",""]
    for k in MODES[1:]:
        c=m["ana",k]
        recovery="geri geldi" if m["geri kazanım",k]["fixed"] else "geri gelmedi"
        control="korundu" if m["eş kontrol",k]["retained"] else "kaybedildi"
        lines.append(f"- **{NAMES[k]}** koşulunda 455 hedeften {c['fixed']} tanesi düzeldi. "
                     f"{fmt(c['retained'])} eşleşme korundu, {c['lost']} yeni kayıp var. Net {c['fixed']-c['lost']:+d}. "
                     f"“Depolanacağı” {recovery}, “olacağı” {control}.")
    lines+=["","## Hedef ve koruma","",
            "Eşleşme sayısı dört dalda puanlanabilir tek öneriler üzerinden verilir. "
            "Bağ koşulu yalnız bulunma kuralını daraltır. Dar ve ek koşullar diğer bağlantıları da sınar."]
    header("Koşul","Düzeldi","Aynı yanlış","Başka yanlış","Kalan / 455","Etkin / 557","Sabit / 6.127",
           "Koruma / 6.684","Kayıp","Net","Toplam doğru")
    for k in MODES:
        f=m["odak",k]
        c=m["ana",k]
        row(NAMES[k],f["fixed"],f["n"]-f["changed"],f["wrong_again"],f["wrong_single"],
            m["etkin koruma",k]["retained"],m["sabit koruma",k]["retained"],c["retained"],
            c["lost"],c["fixed"]-c["lost"],c["single_hit"])
    lines+=["","## Dört kaynak grubu","",
            "İlk sütunlar kaynak yolunun erişilebilirliğini, koşul sütunları kaynakla eşleşen seçim sayısını gösterir. "
            "Alt gruplar yalnız ölçümde kullanılır."]
    header("Kaynak","Hedef","Adaylarda","Havuzda","İzinli",*(NAMES[k] for k in MODES[1:]))
    for r in data["coverage"]:
        row(r["source_family"],r["n"],r["in_candidates"],r["in_rivals"],r["permitted"],*(r[k] for k in MODES[1:]))
    lines+=["","## İki bulunma hâli ve önceki kontroller","",
            "Kapalı koşul iki eski kararı birlikte geri alır. Bağ koşulunda edilgen gövde, "
            "iyelikli eylem adı ve sonraki sıfat-fiil birlikte aranır. İki örnek genelleme için yeterli değildir."]
    header("Koşul","Depolanacağı","Olacağı","Düzeldi / 433","Düzeldi / 15","Geri geldi / 7 çoğul",
           "Korundu / 7 çoğul","Kaynak incelemesi doğru / 14","Kök eksiği değişti / 2")
    for k in MODES:
        row(NAMES[k],*("eşleşti" if m[g,k]["single_hit"] else "uyuşmadı" for g in ("geri kazanım","eş kontrol")),
            m["sabit hedef",k]["fixed"],m["son açık",k]["fixed"],m["eski kayıp",k]["fixed"],
            m["çoğul koruma",k]["retained"],m["kaynak izleme",k]["single_hit"],m["eksik",k]["changed"])
    lines+=["","Etiketler korunmuştur. Soru kişisi ile fiil türü ve sözlük adı ile fiil arasındaki uyuşmazlıklar ayrıca incelenmelidir. "
            "İki bulunma örneği ve iki ayrı 14’lü kontrol grubu genel sayılara ikinci kez eklenmedi."]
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
            "- [Odak](odak_455.tsv) · [Çoğul başlar](cogul_bas_14.tsv) · [Koruma](koruma_6684.tsv) · [Etkin grup](etkin_1014.tsv)",
            "- [Kaynak incelemesi](kaynak_inceleme_14.tsv) · [Önceki 433](onceki_433.tsv) · [Son 15](acik_15.tsv) · [Bulunma hâli](bulunma_2.tsv)",
            "- [Rakipler](rakipler.tsv) · [Kök eksikleri](kok_eksigi_2.tsv) · [Ana grup](ana_11613.tsv)",
            "- [Koşullar](kosullar.tsv) · [Dallar](dallar.tsv) · [Gerekçeler](gerekceler.tsv)",
            "- [Ek koşuldaki değişiklikler](degisimler.tsv) · [Ek koşuldaki kayıplar](kayiplar.tsv) · [Etiket farkları](etiket_8.tsv) · [Karşılaştırmalar](kaynak_9.tsv)",
            "- [Eski riskler](risk_17.tsv) · [Çelişkiler](celiski_100.tsv) · [Kontroller](kontroller.json)",
            "- [Ölçüm](result.json) · [Girdiler](girdiler.json) · [İzler](izler.jsonl.gz) · [Makbuz](receipt.json)",""]
    return "\n".join(lines)
