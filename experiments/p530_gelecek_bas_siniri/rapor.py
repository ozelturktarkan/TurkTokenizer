"""TRAIN regresyonu. Başarı, önerinin tek başına kaynak yoluyla eşleşmesidir."""
from .bag import MODES
from .hazirla import table

NAMES={"ek29":"P529 ek","kapali30":"Dört kapalı","iki30":"İki kapalı","dar30":"P530 dar","ek30":"P530 ek"}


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
    lines=["# P530 · Dört kuralda sağ ad öbeği ve fiilimsi sınırı","",
           "P529 ek kararları temel alındı. Önceki yedi kayıp ile 33 kazanım aynı değerlendirmeden geçti.",""]
    for k in ("dar30","ek30"):
        c=m["ana",k]
        lines.append(f"- **{NAMES[k]}** yedi kayıptan {c['fixed']} tanesini geri aldı. "
                     f"33 kazanımın {m['etkin koruma',k]['retained']} tanesi korundu. "
                     f"Yeni kayıp {c['lost']}, net değişim {c['fixed']-c['lost']:+d}. "
                     f"Toplam {fmt(c['single_hit'])} eşleşme.")
    lines+=["","## Beş koşul","",
            "Dört kapalı ve İki kapalı satırları önceki kuralları devreden çıkarmanın etkisini gösterir. "
            "Dar ve ek koşullarda geçişe yerel kanıtla karar verilir. Kayıp sütunu P529 ek ile karşılaştırmadır."]
    header("Koşul","Geri geldi / 7","Korundu / 33","Sabit / 6.713","Korundu / 6.746",
           "Kayıp","Net","Toplam doğru","40 konumda açık")
    for k in MODES:
        c=m["ana",k]
        row(NAMES[k],m["odak",k]["fixed"],m["etkin koruma",k]["retained"],m["sabit koruma",k]["retained"],
            c["retained"],c["lost"],c["fixed"]-c["lost"],c["single_hit"],m["etkin",k]["wrong_single"])
    lines+=["","## Dört kural","",
            "Her satırda P529’un kaybettiği ve kazandığı konumlar ayrıldı. Son sütunlar geri alınan ve yeniden kaybedilen eşleşmelerdir."]
    header("P529 gerekçesi","Konum","Önceki kayıp","Önceki kazanım","Dar geri aldı","Dar kayıp","Ek geri aldı","Ek kayıp")
    for z in data["breakdown"]:
        if z["mode"]=="ek29":
            q=z["code"]
            row(z["prior_reason"],z["n"],z["previous_loss"],z["previous_correct"],
                m[q,"dar30"]["fixed"],m[q,"dar30"]["lost"],m[q,"ek30"]["fixed"],m[q,"ek30"]["lost"])
    lines+=["","## Yedi kaybın bağlamı","",
            "Kaynak yolu ile eşleşme gösterilir. Etiketlere müdahale edilmedi."]
    header("Konum","Bağlam","Sağ bağ","Dar","Ek")
    for r in table(out/"kayip_7.tsv"):
        row(r["address"],r["context"].replace("|","¦"),r["head_link"],r["dar30_state"],r["ek30_state"])
    lines+=["","## Ayrı kontroller","",
            "Önceki iki bulunma örneği “depolanacağı sürücüde” ve “olacağı projede” aynı grupta izlendi. "
            "“Olacağı medyaya yansıdı” farklı bir konumdur ve yedi kayıp içindedir. "
            "Örtüşen kontroller toplamda tekrar sayılmaz."]
    header("Koşul","Diğer kazanım / 36","Bulunma / 2","Çoğul baş / 14","Kaynak örneği / 14",
           "Önceki açık / 386","Kök eksiği / 2","Gelecek grubunda yanlış","Dış değişim")
    for k in MODES:
        row(NAMES[k],m["diğer kazanım",k]["retained"],m["bulunma",k]["single_hit"],
            m["çoğul baş",k]["single_hit"],m["kaynak izleme",k]["single_hit"],m["önceki açık",k]["wrong_single"],
            m["eksik",k]["gap"],m["gelecek",k]["wrong_single"],m["diğer",k]["changed"])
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
            "- [40 karar](etkin_40.tsv) · [7 kayıp](kayip_7.tsv) · [33 kazanım](kazanim_33.tsv) · [4 kural](dort_kural.tsv)",
            "- [Koruma](koruma_6746.tsv) · [Diğer kazanımlar](diger_36.tsv) · [Bulunma](bulunma_2.tsv) · [Önceki açıklar](onceki_386.tsv)",
            "- [Çoğul başlar](cogul_bas_14.tsv) · [Kaynak incelemesi](kaynak_inceleme_14.tsv) · [Kök eksikleri](kok_eksigi_2.tsv)",
            "- [Eski riskler](risk_17.tsv) · [Kaynak](kaynak_9.tsv) · [Etiket farkları](etiket_8.tsv) · [Çelişkiler](celiski_100.tsv)",
            "- [Ek değişimler](degisimler.tsv) · [Ek kayıplar](kayiplar.tsv) · [Gerekçeler](gerekceler.tsv) · [Ana alan](ana_11613.tsv)",
            "- [Koşullar](kosullar.tsv) · [Dallar](dallar.tsv) · [Kontroller](kontroller.json) · [Ölçüm](result.json)",
            "- [Girdiler](girdiler.json) · [İzler](izler.jsonl.gz) · [Makbuz](receipt.json)",""]
    return "\n".join(lines)
