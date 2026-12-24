"""Her iki kolun hedeflerini ve bütün kayıtlar üzerindeki etkilerini ayır."""
def report(summary,groups,audit):
    names = {"dar":"Dar","genis":"Geniş"}
    lines = ["# P582 · İlk sırayı paylaşan adaylar","",
             "Taban P581 koşul ve yüklem koludur. 28.450 DEV ve P225 konumunda 13.374 eşitlik bulundu. "
             "13.318 konumda ek kanıt arandı. 33 bitişik tekrar ve 23 önceki seçim sabit tutuldu. "
             "178 hedefin içindeki iki “şimdi” tekrarı da bu korumaya dahildir.","",
             "| Kol | Hedefte kazanım / 178 | Tüm kazanımlar | Kayıp | Farklı yanlış | Diğer değişim | Doğru | Yanlış | BPE |",
             "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
             "| P581 | — | — | — | — | — | 22.078 | 331 | 4.634 |"]
    for k,name in names.items():
        v = summary[k]
        t = v["totals"]
        lines.append(f"| {name} | {v['target_gains']} | {v['gains']} | {v['losses']} | {v['other_wrong']} | "
                     f"{v['other']} | {t['correct']} | {t['wrong']} | {t['bpe']} |")
    lines.extend(["","## Hedeflerde ilk ayrım","",
                  "| Grup | Kol | Konum | Kazanım | Değişmedi | Farklı yanlış |",
                  "|---|---|---:|---:|---:|---:|"])
    for g in groups:
        lines.append(f"| {g['group']} | {names[g['arm']]} | {g['total']} | {g['gains']} | "
                     f"{g['held']} | {g['other_wrong']} |")
    lines.extend(["","Kaynak adayı 173 konumda tek ve farklı bir token dizisi veriyor. İki konumda taban dizisi ortak, "
                  "üçünde birden çok fiziksel yol var. Bu beş konumun etkisi ayrıca izlenir. Kolların kazanımları toplanmaz.",
                  "","## Koruma","",
                  "| Kol | 22.078 doğru | 27 engel | 489 tarihsel | Önceki 57 | Ortak 2 | Çok yollu 3 | Hedef dışı değişim | Denetim |",
                  "|---|---:|---:|---:|---:|---:|---:|---:|---|"])
    for k,name in names.items():
        v = summary[k]
        g = v["kept"]
        lines.append(f"| {name} | {g['correct']} | {g['blocks']} | {g['history']} | {g['prior57']} | "
                     f"{g['shared']} | {g['multiple']} | {v['outside']} | {'geçti' if v['preservation'] else 'incele'} |")
    for k,name in names.items():
        v = summary[k]
        dev,web = v["panels"]["DEV"],v["panels"]["P225"]
        lines.extend(["",f"{name} kolda DEV'de {dev['gains']} kazanım ve {dev['losses']} kayıp, "
                      f"P225'te {web['gains']} kazanım ve {web['losses']} kayıp var. "
                      f"Kaynakla bire bir hizalanmayan {v['unaligned']} motor kararı değişti."])
    lines.extend(["",f"P581 komşularıyla puanı değişen {audit.get('unstable',0)} eşitlikte seçim korunmuştur. "
                  "Hedef dışındaki tüm değişimler ve farklı yanlışlar inceleme gerektirir. "
                  "Tarihsel 489 konum 484 doğru kabul ile beş BPE içerir. Gruplar örtüşür.","",
                  "Bu çalışma geliştirme verisinde yapılmıştır. Kararlar kaydedildikten sonra kaynaklar karşılaştırılmıştır. "
                  "Bağımsız test, etiket değişikliği, eğitim, kalibrasyon ve yayına aktarım yoktur.",""])
    return "\n".join(lines)
