"""Kaynak etiketleri ile öbek görevini ayrı gösteren koşu raporu."""
import json


def report(summary, focus, phrases):
    main = summary["ek"]
    outcome = "geçti" if main["preservation"] else "inceleme gerekiyor"
    lines = ["# P577 · Ek kararlar ve ayrı ikileme kontrolü", "",
             f"Ana kolda yedi ek konumdan {main['target_gains']} kazanıldı. "
             f"Önceki doğrulardan {main['losses']} kayıp var. Koruma denetimi {outcome}.",
             "", "İki kol P576 yapısal tabanından ayrı ayrı başlar. İkileme kontrolü ana sonuca eklenmez.",
             "", "| Kol | Kazanım | Kayıp | Doğru | Yanlış | BPE | İlk 42 içinde doğru | 11 dışı değişim |",
             "|---|---:|---:|---:|---:|---:|---:|---:|",
             "| P576 yapısal | — | — | 22.049 | 360 | 4.634 | 28 | — |"]
    names = {"ek": "Ana kol", "ikileme": "Yalnız ikileme kontrolü"}
    for k, name in names.items():
        v = summary[k]
        t = v["totals"]
        lines.append(f"| {name} | {v['gains']} | {v['losses']} | {t['correct']} | {t['wrong']} | "
                     f"{t['bpe']} | {v['solved']} | {v['outside']} |")
    lines.extend(["", "| Kol | 22.049 doğru | 27 engel | 489 tarihsel | Önceki 28 | 248 diğer | 98 eksik | "
                  "Diğer gruba taşan |", "|---|---:|---:|---:|---:|---:|---:|---:|"])
    for k, name in names.items():
        v, g = summary[k], summary[k]["kept"]
        lines.append(f"| {name} | {g['correct']} | {g['blocks']} | {g['history']} | {g['prior28']} | "
                     f"{g['other248']} | {g['gaps']} | {v['cross']} |")
    lines.extend(["", "489 tarihsel konumun 484'ü doğru kabul, beşi BPE. Koruma grupları örtüşür.",
                  "", "## Yedi ek karar", "", "| Panel | Sözcük | Ana kol | Dayanak |", "|---|---|---|---|"])
    for r in focus:
        if r["target"] == "ek":
            lines.append(f"| {r['panel']} | {r['raw']} | {r['ek_effect']} | {r['reason']} |")
    lines.extend(["", "## Sık sık", "",
                  f"Ana kol dört odak konumunun {main['repeat_kept']} tanesini, P569'daki on konumun "
                  f"{main['all_repeat_kept']} tanesini aynı seçim ve kimliklerle korudu.",
                  "Aşağıdaki sayılar her öbekteki iki sözcüğün kaynakla uyumunu gösterir. Öbek görevi P569 kaydıdır.",
                  "", "| Küme | Grup | Bağlandığı sözcük | Öbek görevi | Kaynak türü | Taban | Ana kol | Kontrol |",
                  "|---|---|---|---|---|---:|---:|---:|"])
    for p in phrases:
        pos = json.loads(p["reference"])[1]
        group = "odak" if p["target"] else "ek kontrol"
        lines.append(f"| {p['panel']} | {group} | {p['head']} | {p['role']} | {pos} | "
                     f"{p['yapisal_correct']}/2 | {p['ek_correct']}/2 | {p['ikileme_correct']}/2 |")
    for k, name in names.items():
        dev, web = (summary[k]["panels"][p] for p in ("DEV","P225"))
        lines.extend(["", f"{name} DEV'de {dev['gains']} kazanım ve {dev['losses']} kayıp, "
                      f"P225'te {web['gains']} kazanım ve {web['losses']} kayıp verdi."])
    lines.extend(["", "## Kapsam", "",
                  "28.450 DEV ve P225 konumu üzerinde geliştirme denetimi. Aynı örnekler kuralların tasarımında "
                  "incelendi. Bağımsız test yapılmadı. P21, P571, kaynak etiketleri ve yayın değişmedi.",
                  "İki kolun değişimleri degisimler.tsv ve kayiplar.tsv içinde ayrı sütunlarda yer alır. "
                  "Ana kol için ek_effect sütununu kullanın.", ""])
    return "\n".join(lines)
