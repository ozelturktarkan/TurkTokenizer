"""P585 geniş koluna göre sonuçlar. Gerçek geri kazanım için P584 kimliği gerekir."""
from .hazirla import PROTECT
from .kural import ARMS

LABELS = dict(correct="P585 doğru kabulleri",blocks="Önlenen yanlış kabuller",history="Tarihsel panel",
              last19="P585 kazanımları",extra10="P585 geniş kolunun ek kazanımları",
              prior140="P571 yanlışlarından P585'te doğru olanlar",conjunction="İkinci ne bağlacı",
              ne_correct="Önceki doğru ne seçimleri",unknown="Etiketi belirsiz ne konumları",
              contrasts="Ay, sorun ve marka",source_review="Kaynak incelemesi",gaps="A1 aday eksikleri")
NAMES = {"kalip":"Kalıp","baglam":"Bağlam"}


def number(n):
    return f"{n:,}".replace(",",".")


def report(summary,groups,audit):
    lines = ["# P586 · Ne, her ne kadar ve bağlaçlar","",
             "P585 geniş kolunda 22.159 doğru ve 250 yanlış kabul vardı. 82 hedefin 71'i doğru, altısı yanlış, "
             "beşi etiketi belirsizdi. Tüm karşılaştırmalar aynı 28.450 DEV ve P225 konumuna aittir.",
             "", "| Kol | Geri kazanım | Diğer dört yanlışta kazanım | Yeni kayıp | Doğru kabul | Yanlış kabul | Eski 19 kazanım |",
             "|---|---:|---:|---:|---:|---:|---:|"]
    for k in ARMS:
        v = summary[k]
        t = v["totals"]
        lines.append(f"| {NAMES[k]} | {v['recovered']}/2 | {v['extra']}/4 | {v['losses']} | "
                     f"{number(t['correct'])} | {number(t['wrong'])} | {v['kept']['last19']}/19 |")
    lines += ["", "Geri kazanım, iki eski kayıpta P584'ün durum, çözümleme ve kimlik dizisinin aynen geri gelmesini gerektirir. "
              "İki kol da 4.634 BPE dönüşü, 1.297 etiketi belirsiz ve 110 bölünmüş konum içerir.",
              "", "## 82 hedefteki dağılım ve kapsam","",
              "| Kol | Doğru | Yanlış | Belirsiz | DEV kazanım / kayıp | P225 kazanım / kayıp | Farklı yanlış | Diğer değişim | Hedef dışı | Korumalar |",
              "|---|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
    for k in ARMS:
        v = summary[k]
        c = v["focus"]
        dev,web = (v["panels"][p] for p in ("DEV","P225"))
        status = "Korundu" if v["preservation"] else "İncele"
        lines.append(f"| {NAMES[k]} | {c.get('correct',0)} | {c.get('wrong',0)} | {c.get('unknown',0)} | "
                     f"{dev['gains']} / {dev['losses']} | {web['gains']} / {web['losses']} | "
                     f"{v['other_wrong']} | {v['other']} | {v['outside']} | {status} |")
    for field,title in (("raw","Yazım"),("family","Bağlam")):
        lines += ["","## "+title,"","| Grup | Kol | Toplam | Kazanım | Kayıp | Değişmedi | Diğer |",
                  "|---|---|---:|---:|---:|---:|---:|"]
        for g in groups:
            if g["field"]==field:
                lines.append(f"| {g['group']} | {NAMES[g['arm']]} | {g['total']} | {g['gains']} | "
                             f"{g['losses']} | {g['held']} | {g['other']} |")
    lines += ["","## Seçimi ve kimlik dizisi korunanlar","",
              "| Grup | Başlangıç | Kalıp | Bağlam |","|---|---:|---:|---:|"]
    for key,n in PROTECT.items():
        a,b = (summary[k]["kept"][key] for k in ARMS)
        lines.append(f"| {LABELS[key]} | {number(n)} | {number(a)} | {number(b)} |")
    lines += ["","Gruplar kesişir. 489 tarihsel eşleşme 484 doğru kabul ve beş BPE dönüşünü içerir. "
              "21 eski değişimin üçü 82 ne konumuna dahildir. Belirsiz kayıtların değişmesi kazanım sayılmaz.",
              "", "## Yöntem","",
              f"{audit['focus_sentences']} cümledeki 507 aday yolu incelendi. Kalıp kolu yalnız “her ne kadar” içindeki "
              "eksiz ad önerisini koşul ve bağlaç desteğiyle geri alabilir. Bağlam kolu ayrıca paralel yargıları ve derece "
              "zarfı olasılığını değerlendirir. Bitişik yazım ve BPE komşularının seçimi değişmez.",
              "", "Karar gerekçeleri inceleme_82.tsv dosyasındadır. İki eski kayıp geri_alma_2.tsv, "
              "P585 değişimleri p585_degisiklik_21.tsv dosyasında izlenir. Geliştirmede görülen veriler kullanıldı. "
              "Bağımsız değerlendirme, eğitim, kalibrasyon ve yayın değişikliği yok."]
    return "\n".join(lines)+"\n"
