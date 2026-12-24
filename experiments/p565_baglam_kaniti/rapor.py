"""Kapalı sayaçlardan okuyucu raporu."""
from .hazirla import ARMS,FILES
LABELS={"P185":"P185","dar":"P564 dar","baglam":"P564 bağlam","p565":"P565"}

def n(x):
    return f"{x:,}".replace(",",".")

def report(obj):
    ev=obj["evaluation"]
    c=ev["counts"]
    s=c["all"]["p565"]
    lines=["# P565 · P185 ve P564 kararlarının karşılaştırması","",
        f"**{s['recovered']}/42 eski doğru geri alındı.** 46 kazanımın {s['kept_gain']} tanesi ve "
        f"17 yanlış engellemenin {s['kept_block']} tanesi korundu.",
        f"P564’ün eklediği dört yanlışın {s['removed_wrong']} tanesi BPE’ye döndü. "
        f"Önceden engellenen {17-s['kept_block']} yanlış yeniden kabul edildi.",
        f"P185’in 21.975 doğrusundan {n(s['retained'])} tanesi aynı kimliklerle kaldı. "
        f"P185’e göre net doğru farkı {s['correct']-21975:+d}, net yanlış farkı {s['wrong']-415:+d}.",
        "","## 63 hedef ve 49 karşılaştırma konumu","",
        "| Grup | Konum | Geri alınan doğru | Korunan kazanım | Korunan engel | Giderilen ek yanlış | P564 bağlam ile aynı |",
        "|---|---:|---:|---:|---:|---:|---:|"]
    for group,title in (("ortak_rakip","Ortak rakip"),("P546_ve_secici","P546 ve seçici"),
            ("gelecek_ve_sifat_fiil","Gelecek zaman ve sıfat-fiil"),("kabul_riski","Kabul riski"),
            ("focus","Dört grup toplamı"),("diger","Diğer değişiklikler"),("outside","112 dışında")):
        t=c[group]["p565"]
        lines.append(f"| {title} | {n(t['n'])} | {t['recovered']} | {t['kept_gain']} | {t['kept_block']} | "
                     f"{t['removed_wrong']} | {n(t['unchanged'])} |")
    lines+=["","**Engelleme**, referansla uyuşmayan eski kabulün BPE’ye dönmesidir. Bu işlem yeni bir doğru üretmez. "
        "Ortak rakip grubundaki üç belirsiz tam yol ayrıca izlenir. "
        f"P565 bunların {c['unknown_to_bpe']['p565']['unknown']} tanesini yeniden kabul etti.",
        "","## DEV ve P225 tam yol toplamları","",
        "| Sistem | Doğru | Yanlış | Belirsiz kabul | BPE | P185’ten korunan | 4.218 içinde korunan |",
        "|---|---:|---:|---:|---:|---:|---:|"]
    for k in ARMS:
        x=c["all"][k]
        lines.append(f"| {LABELS[k]} | {n(x['correct'])} | {x['wrong']} | {n(x['unknown'])} | {n(x['bpe'])} | "
                     f"{n(x['retained'])} | {n(c['shared'][k]['retained'])} |")
    lines+=["","## Kaynak ve düzey","",
        "| Küme | Sistem | Doğru | Yanlış | Belirsiz | BPE | Bölünmüş | Doğru öneride ret | Bilinen kabullerde uyum |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for g,label in (("DEV_full","DEV tam"),("P225_full","Web tam"),("P225_root","Web kök")):
        for k in ARMS:
            x=ev["levels"][g][k]
            values=[n(x[f]) if x[f] is not None else "—" for f in
                    ("correct","wrong","unknown","bpe","split","correct_rejected")]
            pct=("%"+format(100*x["agreement"],".3f")).replace(".",",") if x["agreement"] is not None else "—"
            lines.append(f"| {label} | {LABELS[k]} | "+" | ".join(values+[pct])+" |")
    lines+=["","23.478 DEV ve 4.972 P225 konumu. P225’te 3.148 tam yol ve 3.788 kök puanlanabilir. "
        "Kök ve tam yol sayıları örtüşür. Belirsiz kabullerin doğruluğu bilinmiyor.",
        "","## Tarihsel panel","",
        "| Sistem | 484 eski kabul | 5 ek öneride kabul | 489 hedefte aynı kimlik | 489 hedefte BPE | 489 hedefte yanlış | 26 açıktan doğru |",
        "|---|---:|---:|---:|---:|---:|---:|"]
    for k in ARMS:
        a,b=c["original"][k],c["additional"][k]
        lines.append(f"| {LABELS[k]} | {a['same']} | {b['same']} | {a['same']+b['same']} | "
                     f"{a['bpe']+b['bpe']} | {a['wrong']+b['wrong']} | {c['open'][k]['correct']} |")
    lines+=["",f"P564’ten okunan ayrı P546 öneri denetiminde {s['proposal']}/489 tarihsel eşleşme var. "
        "P185’in seçtiği yol değişmedi. Ek beş öneri doğru kabule otomatik taşınmadı.",
        "","Bunlar P564 sonuçları incelendikten sonra aynı geliştirme verisinde yapılan regresyon ölçümleridir. "
        "Kapsamlar kesişir ve genel toplama tekrar eklenmez. Eğitim, eşik araması, kapalı TEST veya otomatik seçim yok.",
        "","## Kayıtlar",""]
    for f in (*FILES,"receipt.json","run.log"):
        if f!="SONUC.md":
            lines.append(f"- [{f}]({f})")
    return "\n".join(lines)+"\n"
