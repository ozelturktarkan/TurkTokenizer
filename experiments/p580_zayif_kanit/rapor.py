"""İki aynı kimlikli çözümlemeyi fiziksel kazanımdan ayrı raporla."""
import json


def report(summary, focus, audit):
    names = {"dar":"Dar", "genis":"Geniş"}
    lines = ["# P580 · Zayıf kanıt ve ek bağlam","",
             f"P578'de tek başına öne çıkıp düşük puan alan {audit['aligned_leaders']} kaynak konumu "
             "P579 ana seçimleriyle karşılaştırıldı. Sekiz hedefin farklı, iki hedefin ortak kimlik dizisi var.",
             "", "| Kol | Hedef / 8 | Tüm kazanımlar | Kayıp | Farklı yanlış | Diğer değişim | Doğru | Yanlış | BPE |",
             "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
             "| P579 | — | — | — | — | — | 22.070 | 339 | 4.634 |"]
    for k,name in names.items():
        v = summary[k]
        t = v["totals"]
        lines.append(f"| {name} | {v['target_gains']} | {v['gains']} | {v['losses']} | {v['other_wrong']} | "
                     f"{v['other']} | {t['correct']} | {t['wrong']} | {t['bpe']} |")
    lines.extend(["", "## Sekiz farklı kimlikli hedef", "",
                  "| Bağlam | Kaynak farkı | Dar | Geniş | Dayanak |", "|---|---|---|---|---|"])
    for r in focus:
        if r["group"]=="farklı":
            text = r["context"].replace("|","∣").replace("\n"," ")
            reason = r["reason"] if r["mode"]=="öneri" else r["mode"]+" · "+r["reason"]
            lines.append(f"| {text} | {r['p578_group']} | {r['dar_effect']} | {r['genis_effect']} | {reason} |")
    lines.extend(["", "## Aynı kimlikli iki okuma", "",
                  "Destek sütunu yalnız bağlam ipucunu gösterir. Çözümleme ve token dizisi değiştirilmedi. "
                  "Bu iki konum kazanıma eklenmedi.", "",
                  "| Sözcük | Taban → kaynak | Ortak dizi | Destek | Dayanak |", "|---|---|---|---|---|"])
    for r in focus:
        if r["group"]=="ortak":
            support = ", ".join(names[k] for k in r["support"]) or "yok"
            change = json.loads(r["baglam_choice"])[3]+" → "+json.loads(r["reference"])[3]
            lines.append(f"| {r['raw']} | {change} | {r['baglam_ids']} | {support} | {r['reason']} |")
    lines.extend(["", "## Koruma", "",
                  "| Kol | 22.070 doğru | 27 engel | 489 tarihsel | Önceki 49 | 224 karşılaştırma | 2 ortak | Hedef dışı değişim | Denetim |",
                  "|---|---:|---:|---:|---:|---:|---:|---:|---|"])
    notes = []
    for k,name in names.items():
        v = summary[k]
        g = v["kept"]
        status = "geçti" if v["preservation"] else "incele"
        lines.append(f"| {name} | {g['correct']} | {g['blocks']} | {g['history']} | {g['prior49']} | "
                     f"{g['comparison']} | {g['same2']} | {v['outside']} | {status} |")
        dev,web = v["panels"]["DEV"],v["panels"]["P225"]
        notes.extend(["",f"{name} kolda DEV'de {dev['gains']} kazanım ve {dev['losses']} kayıp, "
                      f"P225'te {web['gains']} kazanım ve {web['losses']} kayıp var. "
                      f"Bire bir hizalanmayan {v['unaligned']} motor kararı değişti."])
    lines.extend(notes)
    lines.extend(["", "489 tarihsel konum 484 doğru kabul ve beş BPE içerir. Gruplar örtüşür. "
                  "İki kolun sonuçları toplanmaz. Tüm değişimler degisimler.tsv dosyasındadır.", "",
                  "28.450 DEV ve P225 kaydı üzerinde geliştirme denetimi yapıldı. On hedefin tamamı P225 içindedir. "
                  "Kural tasarımında bu örnekler görüldü. Bağımsız test, eğitim, etiket değişikliği ve yayıma aktarım yoktur.",""])
    return "\n".join(lines)
