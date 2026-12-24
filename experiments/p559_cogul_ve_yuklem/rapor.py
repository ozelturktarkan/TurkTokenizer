"""Kaynakta bulunan yol, yapısal tekillik ve yazım varsayımını ayrı raporla."""
from experiments.p543_kontrollu_a3.dosya import table
from .hazirla import OUTPUTS


def n(x):
    return format(x,",").replace(",",".")


def report(out,r):
    t,g,p=r["total"],r["gaps"],r["plural"]
    x=r["history"]
    a=r["pools"]
    lines=["# P559 · Adın sayısı, iyelik ve yüklem","",
        f"41 iyelikli konumda adın sayısı {t['number_ok']}/41, iyelik {t['owner_ok']}/41 kaynakla uyumlu. "
        f"12 açık yüklemin {g['position']} tanesinde yer bulundu. Önceki yollara ek olarak aynı kök ve çatıdaki "
        f"alternatifler dahil edilince {g['available_match']}/12 kaynak yoluna ulaşıldı.","",
        "## Üç çoğul biçim","",
        "| Biçim | Adın çoğulu | İyelik | Karar dayanağı | Kaynak yolu ile aynı |",
        "|---|---|---|---|---|"]
    for w in table(out/"cogul_3.tsv"):
        number={"True":"var","False":"yok","":"ertelendi"}[w["predicted_plural"]]
        correct="evet" if w["joint_hit"]=="True" else "hayır"
        owner={"POSS_3_SING":"3. tekil","POSS_3_PLUR":"3. çoğul","":"ertelendi"}[w["predicted_owner"]]
        lines.append(f"| {w['raw']} | {number} | {owner} | {w['choice_reason']} | {correct} |")
    lines+=["",f"Tek başına dağıtım ipucuyla {p['context_hit']}/3, tek başına P543 A ile {p['model_hit']}/3, "
            f"birlikte {p['joint_hit']}/3 kaynak yoluyla eşleşti. Üçü de P543 A’nın eski öğrenme verisinde. "
            "P21 yollarının yapısal tekilliği 38/41 kalıyor. Model önerileri bu ölçüyü değiştirmez. "
            "Üç örnek de P558 taslak öğrenmesinden ayrıldı.","",
            "## P557’deki 16 boşluk","",
            "| Ölçüm | Önce | Şimdi |","|---|---:|---:|",
            f"| Açık yüklemin konumu | 11/12 | {g['position']}/12 |",
            f"| Önceki yüklem yolları arasında kaynak yolu | 10/12 | {g['primary_match']}/12 |",
            f"| Aynı kök ve çatıdaki kayıtlı alternatifler dahil | 10/12 | {g['available_match']}/12 |",
            f"| Beklenen erteleme | 4/4 | {g['kept_hold']}/4 |","",
            "“Yapılacak” için çekimli yargı ve aynı tabandaki sıfat-fiil farklı yollardır. Ek eşleşme yalnız alternatif "
            "kapsamında sayılır. “Vaadetmekte” için P21 araması tamamlanmış ve aday listesi boş. "
            f"Yazımdan çıkarılan ayrı -mAktA varsayımı {g['surface_match']} kaynak yapısıyla uyuştu. "
            f"Bu varsayım dahil tanısal kapsam {g['including_hypothesis']}/12. Gerçek aday ölçümüne eklenmedi.","",
            f"42 konumun tamamında {t['position']}/37 yüklem yeri, {t['primary_match']}/37 birincil yol havuzu "
            f"ve {t['available_match']}/37 alternatifli kapsam var. Beklenen beş ertelemenin {t['kept_hold']} tanesi korundu.","",
            "## Koruma","",
            "22 önceki örnek, bunların içindeki 17 geri kazanım, 142/146 kontrol ve 489/515 panel eşleşmesi "
            "P557 dosyalarından doğrulandı. Yeni dalın etkin adresleri bu gruplarla kesişmedi. "
            "67 ek karşılaştırma değişmedi. DEV ve web yeniden puanlanmadı.","",
            "## P558 genel görünüm","",
            f"P558 ilk taramasının dokuz çıktısı doğrulandı. {n(x['eligible'])} konumda {n(x['present'])} erişilebilir "
            f"kaynak, {n(x['gap'])} aday eksiği, {n(x['outside'])} puan dışı kayıt var. "
            f"A3 için {n(x['draft_fit'])} doğal ve ayrı {n(x['helper'])} yardımcı örnek kaldı. "
            f"A2 ön havuzları {n(a['fit'])} uyarlama, {n(a['threshold'])} eşik seçimi ve {n(a['assessment'])} iç değerlendirme konumu içeriyor.",
            "", "P21, P185, etiketler ve BPE değişmedi. Yeni eğitim, kalibrasyon veya bağımsız değerlendirme yapılmadı.",
            "", "## Dosyalar",""]
    lines.extend(f"- [{f}]({f})" for f in (*OUTPUTS,"receipt.json") if f!="SONUC.md")
    return "\n".join(lines)+"\n"
