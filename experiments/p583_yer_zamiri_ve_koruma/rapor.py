"""Karar ve cümle sayılarını ayrı tutarak P582 dar koluyla karşılaştır."""


def verdict(r,arm):
    value = r[arm+"_effect"]
    if value!="aynı":
        return value
    return "kayıp önlendi" if r["genis_effect"]=="kayıp" else "ertelendi"


def report(summary,groups,focus):
    names = {"ertele":"Yer kararını ertele","baglam":"Yer bağlamını sına"}
    labels = {"gain_only":"Önceki kazanımlar","mixed":"Yer bildiren sözcükler","loss_only":"Diğer riskler"}
    lines = ["# P583 · Yer zamiri ve önceki doğrular","",
             "İki kol P582 dar seçimlerinden başladı. P582 geniş koluna özgü 27 değişim 21 cümlede incelendi. "
             "Önceki 15 kayıp dokuz cümledeydi. Önlenen kayıplar tabandaki 22.100 doğruya dahildir.","",
             "| Kol | Kazanım / 12 | Önlenen kayıp / 15 | Kayıp | Doğru | Yanlış | BPE |",
             "|---|---:|---:|---:|---:|---:|---:|",
             "| P582 dar | — | — | — | 22.100 | 309 | 4.634 |",
             "| P582 geniş | 12 | 0 | 15 | 22.097 | 312 | 4.634 |"]
    for k,name in names.items():
        v = summary[k]
        t = v["totals"]
        lines.append(f"| {name} | {v['gains']} | {v['spared']} | {v['losses']} | "
                     f"{t['correct']} | {t['wrong']} | {t['bpe']} |")
    lines.extend(["","## P582'deki dayanaklara göre dağılım","",
                  "| Grup | Kol | Konum | Cümle | Kazanım | Önlenen kayıp | Kayıp |",
                  "|---|---|---:|---:|---:|---:|---:|"])
    for g in groups:
        lines.append(f"| {labels[g['group']]} | {names[g['arm']]} | {g['positions']} | {g['sentences']} | "
                     f"{g['gains']} | {g['spared']} | {g['losses']} |")
    lines.extend(["","## Korumalar","",
                  "| Kol | 22.100 doğru | 27 engel | 489 tarihsel | Önceki 79 | Son 22 | Hedef dışı değişim | Koruma | Tam hedef |",
                  "|---|---:|---:|---:|---:|---:|---:|---|---|"])
    for k,name in names.items():
        v = summary[k]
        g = v["kept"]
        lines.append(f"| {name} | {g['correct']} | {g['blocks']} | {g['history']} | {g['prior79']} | "
                     f"{g['last22']} | {v['outside']} | {'geçti' if v['preservation'] else 'incele'} | "
                     f"{'evet' if v['full_target'] else 'hayır'} |")
    for k,name in names.items():
        v = summary[k]
        dev,web = v["panels"]["DEV"],v["panels"]["P225"]
        lines.extend(["",f"**{name}** kolunda DEV'de {dev['gains']} kazanım ve {dev['losses']} kayıp, "
                      f"P225'te {web['gains']} kazanım ve {web['losses']} kayıp var. "
                      f"Kazanım görülen cümle sayısı {v['gain_sentences']}, kayıp görülen cümle sayısı {v['loss_sentences']}."])
    for group in ("mixed","gain_only","loss_only"):
        lines.extend(["","## "+labels[group],"",
                      "| Bağlam | Önceki geniş | Erteleme | Yer bağlamı | Dayanak |",
                      "|---|---|---|---|---|"])
        for r in focus:
            if r["group"]!=group:
                continue
            context = r["context"].replace("|","∣").replace("\n"," ")
            lines.append(f"| {context} | {r['genis_effect']} | {verdict(r,'ertele')} | "
                         f"{verdict(r,'baglam')} | {r['p583_reason']} |")
    lines.extend(["","## Yorum sınırı","",
                  "Yedi yer kararı tek cümleye ait. Kaynakla uyum dilbilgisel yorumun bağımsız doğrulaması sayılmaz. "
                  "489 tarihsel konum 484 doğru kabul ve beş BPE içerir. Koruma grupları örtüşür.",
                  "","28.450 DEV ve P225 geliştirme konumu karşılaştırıldı. Yalnız 27 kayıtlı öneri değişime açıktı. "
                  "Hedef dışındaki 28.423 konum tasarım gereği sabit tutuldu. Eğitim, kalibrasyon, etiket değişikliği, "
                  "kapalı TEST ve yayına aktarım yoktur.",""])
    return "\n".join(lines)
