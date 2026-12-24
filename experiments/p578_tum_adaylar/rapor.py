"""Aday kapsamını, kaynak uyumunu ve korumaları ayrı raporla."""


def report(summary, groups, audit):
    lines = ["# P578 · Tüm adaylar ve dört grup", "",
             "Dar ve geniş kol P577 ana seçimlerinden ayrı ayrı başlar. İki kolun kazanımları toplanmaz.",
             "", "| Kol | 248 içinde kazanım | Tüm kazanımlar | Kayıp | Farklı yanlış | Diğer değişim | Doğru | Yanlış | BPE |",
             "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
             "| P577 | — | — | — | — | — | 22.056 | 353 | 4.634 |"]
    names = {"dar":"Dar", "genis":"Geniş"}
    for k,name in names.items():
        v = summary[k]
        t = v["totals"]
        lines.append(f"| {name} | {v['target_gains']} | {v['gains']} | {v['losses']} | {v['other_wrong']} | "
                     f"{v['other']} | {t['correct']} | {t['wrong']} | {t['bpe']} |")
    lines.extend(["", "## 248 hedefte kaynak adayı", "",
                  "| İlk fark | Konum | Aday | Tek başına ilk | İlk sırada eşit | Geride | Tabanla ortak kimlik | Dar kazanç | Geniş kazanç |",
                  "|---|---:|---:|---:|---:|---:|---:|---:|---:|"])
    for g in groups:
        lines.append(f"| {g['group']} | {g['positions']} | {g['candidates']} | {g['unique_top']} | "
                     f"{g['tied_top']} | {g['behind']} | {g['same_ids']} | {g['dar_won']} | {g['genis_won']} |")
    lines.extend(["", f"248 konumda {sum(g['candidates'] for g in groups)} kanonik aday karşılaştırıldı. "
                  f"{sum(g['physical'] for g in groups)} konumda kaynak anahtarı için uygun fiziksel dizi bulundu. "
                  "Ortak kimlik sütunu sıra gruplarıyla kesişebilir. Öne geçen adayın kabulü ayrıca denetlenir.",
                  "", "## Koruma", "",
                  "| Kol | 22.056 doğru | 27 engel | 489 tarihsel | Önceki 35 | 10 ikileme konumu | Kalan 7 | 98 eksik | Hedef dışı değişim | Denetim |",
                  "|---|---:|---:|---:|---:|---:|---:|---:|---:|---|"])
    notes = []
    for k,name in names.items():
        v = summary[k]
        g = v["kept"]
        status = "geçti" if v["preservation"] else "incele"
        lines.append(f"| {name} | {g['correct']} | {g['blocks']} | {g['history']} | {g['prior35']} | "
                     f"{g['repeats']} | {g['remaining7']} | {g['gaps']} | {v['outside']} | {status} |")
        d, w = (v["panels"][p] for p in ("DEV","P225"))
        notes.extend(["", f"{name} kolda DEV için {d['gains']} kazanım ve {d['losses']} kayıp, "
                      f"P225 için {w['gains']} kazanım ve {w['losses']} kayıp var. "
                      f"Kaynakla bire bir hizalanmayan {v['unaligned']} motor birimi değişti."])
    lines.extend(notes)
    lines.extend(["", "489 tarihsel konumun 484'ü doğru kabul, beşi BPE. Gruplar örtüşür. "
                  "İki kol için kayiplar.tsv ve degisimler.tsv dosyalarında ilgili kolun etki sütununu okuyun.",
                  "", "## Kapsam", "",
                  f"28.450 kaynak konumu ve 2.497 cümlede {audit['accepted_units']} morfolojik kabul birimi doğrulandı. "
                  f"{audit['canonical']} kanonik okuma ve {audit['native']} fiziksel yol incelendi. "
                  f"{audit['unencodable']} yol kodlanamadı. Sayımlar konum başınadır.",
                  "", "Görülen DEV ve P225 verilerinde gölge karşılaştırma yapıldı. Kaynak etiketleri seçimden sonra "
                  "açıldı. Bağımsız test, eğitim, kalibrasyon veya üretime aktarım yapılmadı.", ""])
    return "\n".join(lines)
