"""TRAIN regresyonu. Başarı, önerinin tek başına kaynak yoluyla eşleşmesidir."""
from .bag import MODES
from .hazirla import HERE, read
from .olcum import FOUR

NAMES={"ek25":"P525 ek","dar26":"P526 dar","ek26":"P526 ek"}
BRANCH={"K02.2":"Belirleyici ve ad","K04.2":"Tamlayan ve iyelik","K16.2":"Gelecek sıfat-fiili",
        "K15.3":"-CA nitelemesi"}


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
    lines=["# P526 · Öbek sınırı ve rakip çözümleme yolları","",
        "P525 ek koşuluna göre 41 kayıp, 15 farklı yanlış ve 6.586 koruma aynı TRAIN taramasında ölçüldü.",""]
    for k in MODES[1:]:
        m1,m2,c=m["kayıp",k],m["farklı yanlış",k],m["koruma",k]
        net=m1["fixed"]+m2["fixed"]-c["lost"]
        lines.append(f"- **{NAMES[k]}** önceki 41 kayıptan {m1['fixed']} tanesini geri kazandı, "
                     f"15 farklı yanlıştan {m2['fixed']} tanesini düzeltti. "
                     f"{fmt(c['retained'])} eşleşme korundu, {c['lost']} eşleşme kaybedildi. Net değişim {net:+d}.")
    lines+=["","Beş aday eksikliği ayrı tutuldu. Kaynak etiketi ve üretim değişmedi. Eğitim yapılmadı.",
            "","## 56 karar ve koruma"]
    header("Koşul","Geri kazanım / 41","Düzeldi / 15","Kalan / 56","Farklı yanlışa geçti","Korundu / 583","Sabit / 6.003","Kayıp","Net")
    for k in MODES:
        f,p=m["odak",k],m["koruma",k]
        row(NAMES[k],m["kayıp",k]["fixed"],m["farklı yanlış",k]["fixed"],f["wrong_single"],f["wrong_again"],
            m["etkin koruma",k]["retained"],m["sabit koruma",k]["retained"],p["lost"],f["fixed"]-p["lost"])
    lines+=["","P525’in karar değiştirdiği 644 konumda 583 önceki kazanım, 56 uyuşmazlık ve beş aday eksikliği var. "
            "6.003 eski eşleşme P525 yolunda sabit tutuldu. Farklı bir yanlışa geçiş kalan sayısına dahildir.",
            "","## Dal sonuçları"]
    parts={b["branch"]:b for b in read(HERE/"hedefler.json")["branches"]}
    header("Dal ve koşul","Odak","Koruma","Düzeldi","Kayıp","Net","Ölçülemeyen değişim")
    for code in FOUR:
        for k in MODES[1:]:
            c=m[code,k]
            row(code+" "+BRANCH[code]+" · "+NAMES[k],parts[code]["focus"],parts[code]["protected"],c["fixed"],
                c["lost"],c["fixed"]-c["lost"],c["unscored_change"])
    lines+=["","## Aday eksikleri ve kaynak incelemesi",
            "","Dört kök ve bir tür eksikliğinde değişim yalnız izlenir. Bu kararlar kazanım veya kayıp sayılmaz. "
            "P525 incelemesindeki dokuz karşılaştırma konumu etkin grubun alt kümesidir. "
            "Önceki sekiz etiket uyuşmazlığı ve değişmeyen 982 yanlış ayrı kalır."]
    header("Koşul","Eksikte değişim / 5","Kaynakla uyum / 9","Etiket farkı / 8","Eski yanlış / 982","Yeni seçici riski")
    for k in MODES:
        row(NAMES[k],m["eksik",k]["changed"],m["kaynak",k]["single_hit"],m["inceleme",k]["wrong_single"],
            m["değişmeyen",k]["wrong_single"],m["tümü",k]["new_harm"])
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
            f"kaynak ölçümü {data['review_seconds']:.1f} saniye sürdü. Bağımsız değerlendirme yapılmadı.",
            "","## Dosyalar","",
            "- [Odak](odak_56.tsv) · [Aday eksikleri](aday_eksigi_5.tsv) · [Koruma](koruma_6586.tsv) · [Etkin grup](etkin_644.tsv)",
            "- [Koşullar](kosullar.tsv) · [Dallar](dallar.tsv) · [Gerekçeler](gerekceler.tsv) · [Ana grup](ana_11613.tsv)",
            "- [Değişiklikler](degisimler.tsv) · [Kayıplar](kayiplar.tsv) · [Eski etiket farkları](etiket_8.tsv) · [Karşılaştırmalar](kaynak_9.tsv)",
            "- [Eski riskler](risk_17.tsv) · [Çelişkiler](celiski_100.tsv) · [Kontroller](kontroller.json)",
            "- [Ölçüm](result.json) · [Girdiler](girdiler.json) · [İzler](izler.jsonl.gz) · [Makbuz](receipt.json)",""]
    return "\n".join(lines)
