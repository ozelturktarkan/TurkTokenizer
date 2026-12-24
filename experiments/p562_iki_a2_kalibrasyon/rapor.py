"""İç değerlendirmeyi P21 ve P185 sonuçlarından ayrı göster."""
from .hazirla import ARMS

def number(x):
    return f"{x:,}".replace(",",".")

def decimal(x):
    return "—" if x is None else f"{x:.6f}".replace(".",",")

def pct(x):
    return "—" if x is None else "%"+f"{100*x:.3f}".replace(".",",")

def report(result):
    ev=result["evaluation"]
    a,b=[ev["metrics"][arm]["tümü"] for arm in ARMS]
    lines=["# P562 · İki A3 için ayrı A2 kalibrasyonu","",
           f"4.989 etiketli ve 6 puan dışı iç konumda A {number(a['correct_accept'])} doğru ve "
           f"{a['wrong_accept']} yanlış, B {number(b['correct_accept'])} doğru ve {b['wrong_accept']} yanlış kabul verdi. "
           f"Belirsiz kabuller A'da {a['unknown_accept']}, B'de {b['unknown_accept']}. "
           f"BPE'ye dönüş sayıları {number(a['bpe'])} ve {number(b['bpe'])}.","",
           "## Güven kapısı ve çıktı","","| Ölçüm | A | B | B eksi A | %95 fark aralığı, adet |",
           "|---|---:|---:|---:|---:|"]
    for k,title in (("n","Tüm konumlar"),("eligible","Kapının puanlayabildiği"),("blocked","Sabit koruma"),
                    ("correct_accept","Doğru kabul"),("wrong_accept","Yanlış kabul"),
                    ("unknown_accept","Belirsiz kabul"),("correct_rejected","Doğru yol seçildiği hâlde tüm retler"),
                    ("unnecessary","Bunlardan eşikle reddedilen"),("blocked_correct","Bunlardan sabit korumaya takılan"),
                    ("gap","Doğru aday yok"),("gap_accept","Eksik adayda yanlış kabul"),
                    ("a3_mismatch","Aday mevcutken A3 uyuşmazlığı"),("bpe","BPE'ye dönen konum"),
                    ("multi_bpe","Birden fazla BPE kimliği"),("split","Kaynak hizasında bölünme"),
                    ("ids","Bu konumların toplam kimlik sayısı")):
        ci=ev["paired"].get(k)
        val="—" if not ci else "[%.2f, %.2f]"%tuple(ci["count_interval"])
        lines.append(f"| {title} | {number(a[k])} | {number(b[k])} | {b[k]-a[k]:+d} | {val} |")
    lines+=["",f"Etiketi bilinen kabullerde kaynak uyumu A {pct(a['agreement'])}, B {pct(b['agreement'])}. "
            f"Etiketli tüm konumlarda doğru kabul payı A {pct(a['correct_share'])}, B {pct(b['correct_share'])}. "
            f"İlk seçim veya çıkış yolu {ev['changes']} adreste değişti.",
            "","Yanlış kabullerin içinde doğru adayın bulunmadığı hâller ayrıca sayıldı. "
            "Eşik nedeniyle gereksiz ret ve sabit koruma nedeniyle ret ayrı gösterildi. "
            "P558'in ön havuzu tam hizalı konumlar içerir. Bir kaynağın birden çok BPE kimliğine dönüşmesi ayrıca sayılır.",
            "","## Uyarlama ve sabitlenen eşikler","",
            "| Kol | Belge dışı puan | Eğim | Sabit | Eşik | Kabul | Yanlış | Belirsiz | Belge | Wilson alt sınırı |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for arm in ARMS:
        cut=result["thresholds"][arm]
        cal=result["calibrators"][arm]
        lines.append(f"| {arm} | {cal['n']} | {decimal(cal['a'])} | {decimal(cal['b'])} | "
                     f"{decimal(cut['value'])} | {cut['n']} | {cut['wrong']} | {cut['unknown']} | "
                     f"{cut['documents']} | {decimal(cut['lower'])} |")
    lines+=["","Eşik için 7.024 etiketli, 32 puan dışı ön konum ayrıldı. Uygun eşik bulunamayan kolda "
            "otomatik kabul kapalıdır. Wilson sınırı eşik seçiminde kullanıldı. Yeni verilerde başarı garantisi vermez.",
            "","## İç grupta olasılık kalitesi","",
            "| Kol | Puan | Etiketli ve uygun | Brier | Log kaybı | Ortalama kalibrasyon hatası |",
            "|---|---|---:|---:|---:|---:|"]
    for arm in ARMS:
        for k,title in (("raw","Ham"),("calibrated","Kalibre")):
            c=ev["confidence"][arm][k]
            lines.append(f"| {arm} | {title} | {c['n']} | {decimal(c['brier'])} | {decimal(c['log_loss'])} | {decimal(c['ece'])} |")
    lines+=["","Her kolda iki puan aynı etiketli ve puanlanabilir örneklerde ölçüldü. Üç ölçütte de düşük değer daha iyi.",
            "","## Ayrı kesitler","","| Kesit | Konum | Doğru A / B | Yanlış A / B | BPE A / B |",
            "|---|---:|---:|---:|---:|"]
    for k,x in ev["metrics"]["A"].items():
        y=ev["metrics"]["B"][k]
        lines.append(f"| {k} | {x.get('n',0)} | "+" | ".join(f"{x.get(m,0)} / {y.get(m,0)}" for m in
                     ("correct_accept","wrong_accept","bpe"))+" |")
    lines+=["","Kesitler örtüşebilir. P561 ile ortak adresler iki ön havuzun kesişimidir. Yeni kök ölçüsü P561 öğrenme "
            "hedefleri ve adayları ile yardımcı örnekleri dikkate alır. Sözlük dışında olma şartı yoktur.",
            "","17 belge aynı sırayla eşlenerek 2.000 kez örneklendi. Aralıklar B eksi A farkının %2,5 ve %97,5 yüzdelikleridir. "
            "Öncelik yanlış ve belirsiz kabuldedir. Benzer riskte doğru kabulleri, geri dönüşleri ve kalibrasyonu karşılaştıralım. "
            "Otomatik kazanan seçilmedi.",
            "",f"Önbellekli iç değerlendirmede öneri ve kodlama süresi A {result['seconds']['A']:.2f} sn, "
            f"B {result['seconds']['B']:.2f} sn. Süreler tüm ilgili cümleleri, kimlik sayıları yalnız ön havuzu kapsar.",
            "","Yalnız TRAIN iç geliştirme sonuçları. A3 yeniden eğitilmedi. P185, DEV, web, 515 paneli ve kapalı TEST "
            "kullanılmadı. Uçtan uca bit/bayt değerlendirmesi ve üretim seçimi yapılmadı.","","## Kayıtlar",""]
    for f in ("karsilastirma.tsv","guven.tsv","belgeler.tsv","degisimler.tsv","degerlendirme.tsv.gz",
              "A/model.json","B/model.json","sonuclar.json","receipt.json","run.log"):
        lines.append(f"- [{f}]({f})")
    return "\n".join(lines)+"\n"
