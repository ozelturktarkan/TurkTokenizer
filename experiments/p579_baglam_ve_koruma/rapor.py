"""P579 kararları, kayıp denetimi ve seçenek sorusu karşılaştırması."""


def report(summary, stats, questions, focus):
    main = summary["baglam"]
    outcome = "geçti" if main["preservation"] else "inceleme gerekiyor"
    lines = ["# P579 · Bağlam ve koruma", "",
        f"Ana kolda 14 kazanımın {main['gains']} tanesi alındı, dokuz eski kaybın {main['spared']} tanesi önlendi. "
        f"Koruma denetimi {outcome}.", "",
        "İki kol aynı P577 ana kopyasından başlar. Soru kontrolü yalnız seçenek sorusu için ek koşulu kaldırır.",
        "", "| Kol | Kazanım | Kayıp | Önlenen kayıp | Doğru | Yanlış | BPE | Hedef dışı değişim |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
        "| P577 ana | — | — | — | 22.056 | 353 | 4.634 | — |",
        "| P578 geniş | 14 | 9 | — | 22.061 | 348 | 4.634 | 0 |"]
    names = {"baglam":"Ana kol","soru":"Soru kontrolü"}
    for k,name in names.items():
        v = summary[k]
        t = v["totals"]
        lines.append(f"| {name} | {v['gains']} | {v['losses']} | {v['spared']} | {t['correct']} | "
                     f"{t['wrong']} | {t['bpe']} | {v['outside']} |")
    lines.extend(["", "## Koruma", "",
        "| Kol | 22.056 doğru | 27 engel | 489 tarihsel | Önceki 35 | 10 tekrar | Kalan 7 | 98 eksik |",
        "|---|---:|---:|---:|---:|---:|---:|---:|"])
    for k,name in names.items():
        g = summary[k]["kept"]
        lines.append(f"| {name} | {g['correct']} | {g['blocks']} | {g['history']} | {g['prior35']} | "
                     f"{g['repeats']} | {g['remaining7']} | {g['gaps']} |")
    lines.extend(["", "489 tarihsel konumun 484'ü doğru kabul, beşi BPE. Gruplar örtüşür."])
    for k,name in names.items():
        d,w = (summary[k]["panels"][p] for p in ("DEV","P225"))
        lines.extend(["", f"{name} DEV'de {d['gains']} kazanım ve {d['losses']} kayıp, "
                      f"P225'te {w['gains']} kazanım ve {w['losses']} kayıp verdi."])
    groups = {"only_gains":"Yalnız kazanım", "mixed":"Karma", "only_losses":"Yalnız kayıp"}
    lines.extend(["", "## P578'deki kural grupları", "",
                  "| Önceki grup | Konum | Eski kazanım | Eski kayıp | Ana kazanım | Ana kayıp |",
                  "|---|---:|---:|---:|---:|---:|"])
    for r in stats:
        lines.append(f"| {groups[r['group']]} | {r['positions']} | {r['old_gains']} | {r['old_losses']} | "
                     f"{r['baglam_gains']} | {r['baglam_losses']} |")
    lines.extend(["", "## Seçenek soruları", "",
                  "Kaynak uyumu P577'ye göre ölçülür. Bağlaç işlevi ile kayıtlı koşul okuması ayrıca incelenebilir. "
                  "Hiçbir uyuşmazlık ölçümden çıkarılmadı.", "",
                  "| Örnek | Kaynak okuması | Ortak öbek | Ana kol | Soru kontrolü |", "|---|---|---|---|---|"])
    for r in questions:
        reading = "bağlaç" if r["reference"] == r["genis_choice"] else "koşul"
        context = r["context"].replace("|","∣").replace("\n"," ")
        lines.append(f"| {context} | {reading} | {' '.join(r['shared']) or '—'} | "
                     f"{r['baglam_effect']} | {r['soru_effect']} |")
    lines.extend(["", "## 23 karar", "",
                  "| Panel | Sözcük | P578 geniş | Ana kol | Soru kontrolü | Dayanak |", "|---|---|---|---|---|---|"])
    for r in focus:
        why = r["prior_reason"] if r["family"]=="diğer" else r["reason"]
        lines.append(f"| {r['panel']} | {r['raw']} | {r['genis_effect']} | {r['baglam_effect']} | "
                     f"{r['soru_effect']} | {why} |")
    lines.extend(["", "2.497 cümlenin 28.450 kaynak konumu değerlendirildi. Karar değişikliği P578 geniş kolunun "
                  "önerileriyle sınırlıydı. 23 konumun dışı tasarım gereği sabit tutuldu. "
                  "DEV ve P225 örnekleri kurallar hazırlanırken görüldü. Bağımsız test yapılmadı. "
                  "Etiketler, kararlı P21 ve yayın değişmedi.", ""])
    return "\n".join(lines)
