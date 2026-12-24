"""Gerçek kararlar ve varsayımsal aday değişimleri ayrı raporlanır."""
from .hazirla import ARMS,FILES
from .kural import P3,ACC

def n(x):
    return f"{x:,}".replace(",",".")

def report(obj):
    e=obj["evaluation"]
    c=e["counts"]
    b=e["baseline"]
    d=c["all"]["dar"]
    w=c["all"]["genis"]
    third=e["third"]
    labels={"dar":"Dar","genis":"Geniş"}
    lines=["# P570 · İyelik ve belirtme","",
        f"Dar koşul 20 alternatiften **{d['wins']}** tanesini önerdi. "
        f"Önceki doğrulardan {d['losses']} tanesi bozulurdu. Net fark {d['net']:+d}.",
        f"Geniş koşulda {w['wins']} kazanım, {w['losses']} kayıp, net {w['net']:+d}.",
        "P569 kabul ve BPE kararları sabit. Aşağıdaki değişimler, önerilen adayın mevcut "
        "kabulde kullanılması durumunda ne olacağını gösteriyor.",
        "","## Kaynakla eşleşen alternatifler","",
        "| Koşul | Belirtmeye geçiş / 16 | İyeliğe geçiş / 4 | Kazanım / 20 | Kayıp / 140 | Farklı yanlış | Belirsiz değişim |",
        "|---|---:|---:|---:|---:|---:|---:|"]
    for k in ARMS:
        x=c["focus"][k]
        lines.append(f"| {labels[k]} | {c[ACC][k]['wins']} | {c[P3][k]['wins']} | {x['wins']} | "
                     f"{x['losses']} | {x['different_wrong']} | {x['unresolved_change']} |")
    lines+=["","## Koruma denetimi","",
        "| Koşul | Yerel / 140 | Genel / 22.021 | Engelleme / 27 | Panel aynı / 515 | Tarihsel konum aynı / 489 | Panelde doğru / 484 |",
        "|---|---:|---:|---:|---:|---:|---:|"]
    for k in ARMS:
        x=c["all"][k]
        p=c["panel"][k]
        lines.append(f"| {labels[k]} | {c['koruma'][k]['retained']} | {n(x['retained'])} | "
            f"{x['kept_blocks']} | {p['n']-p['changed']} | {x['historical_kept']} | {x['accepted_panel']} |")
    lines+=["","P569’da 489 tarihsel eşleşmenin 484’ü doğru kabul, beşi BPE. 27 engelleme P185’e göre "
        "17 eski ve 10 yeni BPE dönüşünden oluşuyor. Her koruma önceki adres ve kimliklerle karşılaştırıldı.",""]
    for k in ARMS:
        x=c["all"][k]
        ok=x["retained"]==22021 and x["historical_kept"]==489 and x["kept_blocks"]==27
        msg="Üç koruma hedefi de sağlanır." if ok else "En az bir koruma hedefi kaçırılır."
        lines.append(f"- {labels[k]} koşulda {c['gained'][k]['retained']}/46 eski kazanım ve "
            f"{c['restored'][k]['retained']}/42 geri alınan doğru aynı kalır. {msg}")
    lines+=["","## Üçüncü yol ve belirsizler","",
        f"“{third['raw']}” ({third['address']}) için kaynağın üçüncü çoğul iyelik yoluyla fiziksel eşleşmesi "
        +("doğrulandı." if third["plural_match"] else "doğrulanamadı."),
        f"Gerekçe “{third['evidence']}”. Dar kolda {third['dar_effect']}, geniş kolda {third['genis_effect']}.",
        "Üçüncü yol ayrı izlenir. Dört belirsiz kaynak kabulü kazanım hesabına girmez.",
        "","## 28.450 konum","",
        "| Çıkış | Doğru | Yanlış | Belirsiz | BPE | Bölünmüş |",
        "|---|---:|---:|---:|---:|---:|"]
    for name,x in (("P569 sabit",b),("Dar öneri",d),("Geniş öneri",w)):
        lines.append("| "+name+" | "+" | ".join(n(x[f]) for f in ("correct","wrong","unknown","bpe","split"))+" |")
    lines+=["","165 çiftin dışındaki 28.285 konumda aday değiştirilmedi. DEV ve P225 geliştirme verisidir. "
        "Kurallar bu örneklerin incelenmesiyle tasarlandı. Bağımsız genelleme sonucu çıkarılamaz.",
        "A3 ağırlıkları, A2 kararları, P21 yolları ve kaynaklar sabittir. Öneriler üretime uygulanmadı. "
        "Yeni bir A3 seçicisi kullanılacaksa modele özgü A2 kalibrasyonu ayrıca gerekir. Kapalı TEST açılmadı.",
        "","## Dosyalar","",
        "Kazanım ve kayıp listeleri iki koşulun birleşimini gösterir. Kalan fırsatlar dar koşula göredir. "
        "Her satırda iki koşulun etkisi ayrı yazılır.",""]
    lines.extend(f"- [{f}]({f})" for f in (*FILES,"receipt.json","run.log") if f!="SONUC.md")
    return "\n".join(lines)+"\n"
