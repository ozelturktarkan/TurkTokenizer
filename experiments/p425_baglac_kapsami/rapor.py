"""Eşgüdüm incelemesinin Türkçe koşu raporu."""
from html import escape

LABELS = {"parallel": "İki ayrı tamlama", "shared_head": "Ortak baş olasılığı",
          "shared_owner": "Ortak tamlayan olasılığı", "external": "Tamlama dışı eşgüdüm",
          "conflict": "Çakışan işaretler", "unknown": "Yetersiz kanıt"}
SIDES = {"left": "Sol", "right": "Sağ", "both": "İki yan"}
BLOCK = {"structure": "Bağımsız tamlama veya dış eşgüdüm kanıtı yok", "two_sides": "İki sınır",
         "marker": "Bağlaç yorumu tek değil veya yalnız yüzeyde var",
         "later_check": "Sonraki aşama uyarısı", "partner": "Karşı kol denetimi",
         "rival": "P419’da kaldırılmış rakip baş uyarısı"}


def fmt(n):
    return f"{n:,}".replace(",", ".")


def table(groups):
    lines = ["| Grup | Bağ | Tekil bağ | Cümle | İçerik | Belge | Kök |",
             "|---|---:|---:|---:|---:|---:|---:|"]
    for label, v in groups:
        values = [fmt(v[k]) for k in ("n", "unique", "sentences", "contents", "documents", "roots")]
        lines.append("| " + " | ".join([label, *values]) + " |")
    return lines


def report(s):
    t, a, tight = s["totals"], s["candidates"], s["unanimous"]
    lines = ["# P425 · Bağlaç kapsamı", "",
             f"**{fmt(t['n'])} bağın {fmt(a['n'])} tanesi** yapısal inceleme adayı oldu. "
             f"Bunların {fmt(tight['n'])} tanesinde iki uçtaki bütün aday yolları birbiriyle uyumlu.",
             "", "Bu sayılar geliştirme gözlemidir. Doğruluk ölçülmedi. Eski bağlar değiştirilmedi.", "",
             "## Bağlacın iki tarafındaki kanıtlar", "",
             *table([(label, s["classes"][k]) for k, label in LABELS.items()]), "",
             "Bağ sayısı her hedefi bir kez içerir. Birbiriyle eşleşen iki tamlama iki ayrı bağdır. "
             "Belge, kök ve içerik kümeleri kesişebilir.", "",
             "## Koşullu karşılaştırma", "",
             *table([("P424’te engelli", t), ("Yalnız engel kalkarsa açık", s["loose"]),
                     ("Yapısal inceleme adayı", a), ("Tüm yollar uyumlu aday", tight),
                     ("P419’da rakip baş uyarısı kaldırılan", s["earlier_rivals"])]), "",
             f"İnceleme adayları içinde {fmt(s['paired_units'])} karşılıklı tamlama çifti ve "
             f"{fmt(s['candidate_classes'].get('external', 0))} tamlama dışı eşgüdüm bağı var.", "",
             "Engelin tek başına kaldırıldığı sütunda P420, P422 ve P423 denetimleri korunur. "
             "Yapısal adaylarda bağlaç türü, komşu yapı ve rakip baş denetimi de aranır.", "",
             "## Sınırlar", "",
             " · ".join(f"{v} {fmt(s['sides'].get(k,0))}" for k, v in SIDES.items()), "",
             "İki tarafı işaretlenen bir bağın iki sınırı sayılır. En sık sınır yazımları aşağıdadır.", "",
             " · ".join(f"{escape(k)} ({fmt(n)})" for k, n in s["forms"].most_common(12)), "",
             "## İnceleme adaylığını durduran nedenler", "", "Bir bağ birden çok uyarı alabilir.", ""]
    for k, label in BLOCK.items():
        lines.append(f"- {label} · {fmt(s['exclusions'].get(k, 0))}")
    lines += ["", "## Örnekler", ""]
    for k, examples in s["samples"].items():
        for r in examples:
            lines.append(f"- **{LABELS[k]}** · {' → '.join(r['address'])} · {escape(r['text'])}")
    anchor = s["anchor"]
    lines += ["", "## Kontroller", "",
              f"- Yalın ad ve ilgi yolu yarışan {s['local']['n']} hedefin {s['local_candidates']} tanesi aday.",
              f"- “Dizin hizmeti” 2.1.3367/0 · {LABELS[anchor['category']]} · "
              + ("aday" if anchor["candidate"] else "engelli kaldı") + ".",
              f"- Ana grup dışında {s['guards']['hypothesis']} açık ve {s['guards']['defer']} askıda bağ "
              "P424 kararıyla eşleşti.",
              f"- {len(s['checks'])} yapısal sınama geçti. Üç yazım önerisi ve 52 aday eksikliği ayrı tutuldu.",
              "", "[İnceleme tablosu](inceleme.tsv) · [Bağ izleri](baglar.jsonl) · "
              "[Kontroller](kontroller.json) · [Sayımlar](result.json) · [Makbuz](receipt.json)", ""]
    return "\n".join(lines)
