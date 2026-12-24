"""P496 kullanıcı raporu."""
from .bag import MODES


def report(result):
    t=result["totals"]
    c=t["context"]["main"]
    lines=["# P496 · Kalan 12 adreste bağlam ve biçim","",
        f"Bağlamla {c['changed']} adres daraldı. {c['one']} tek ve {c['multi']} çoklu öneri kaldı. "
        f"Kaybedilen tam kaynak desteği {c['source_lost']}, kaybedilen P484 desteği {c['prior_lost']}.",
        "",
        f"P495’in sıfat karşılaştırması başlangıç alındığında 293 öneri adresinin {t['context']['addresses']['one']} tanesi "
        f"tek yollu. Önceki 60 kontrolün {t['unchanged']} tanesi korundu. Hiçbir seçim uygulanmadı.",
        "",
        "## Beş görünüm","",
        "| Görünüm | Tek | Çoklu | Kaynak yolu | Kök ve ilk türetim | P484 kesişimi | Kaynak kaybı | P484 kaybı |",
        "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for m,title in zip(MODES,("P495 sıfat","Bağlam","Durumda CONV_KEN","Doğrudan gövde","Türetim")):
        a=t[m]["main"]
        lines.append(f"| {title} | {a['one']} | {a['multi']} | {a['source']} | {a['stem']} | "
                     f"{a['prior']} | {a['source_lost']} | {a['prior_lost']} |")
    lines.extend(["",
        "12 adres 13 izde geçiyor. “Kayıplarımız” iki pakette aynı adres. P484 için yalnız 11 adresin "
        "eski sorusu var. Ek “kapatırken” için kaynak P15 TRAIN kaydından okundu. "
        f"Eski kaynakla P15 arasında {t['p15_differences']} fark var. Kök ve ilk türetimin eşleşmesi tam yol uyumu sayılmadı.",
        "",
        "## Adresler","",
        "| Adres | Sözcük | Önce | Bağlamla | Gerekçe |",
        "|---|---|---:|---:|---|"])
    for r in result["rows"]:
        lines.append(f"| {r['position']} | {r['raw']} | {len(r['modes']['base'])} | "
                     f"{len(r['modes']['context'])} | {r['reason']} |")
    lines.extend(["",
        "Son üç görünüm yalnız tercihlerin maliyetini gösterir. Tekilleşme doğruluk kanıtı değildir. "
        f"6.887 iz ve 389 soruda {t['context']['questions_changed']} eski soru daraldı. "
        f"{len(result['checks'])} yapay sınama geçti. P21, etiketler ve üretim sabit. "
        "TRAIN üzerinde ajan incelemesi. Kapalı TEST, eğitim ve kalibrasyon kullanılmadı.",
        "",
        "[İnceleme](inceleme.tsv) · [Çoklu](coklu.tsv) · [Kayıplar](kayiplar.tsv) · [Tanıklar](taniklar.json) · "
        "[Koruma](koruma.tsv) · [Eski sorular](sorular.tsv) · [Ölçümler](result.json) · [Makbuz](receipt.json)"])
    return "\n".join(lines)+"\n"
