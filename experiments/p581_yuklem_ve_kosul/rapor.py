"""Her kolu P579 tabanında puanla. Kaynak ve bağlam yorumunu ayır."""
import json


def cell(text):
    return text.replace("|","∣").replace("\n"," ")


def verdict(row,arm):
    effect = row[arm+"_effect"]
    if effect=="aynı":
        return {"kayıp":"kayıp önlendi","kazanım":"ertelendi","kontrol":"korundu"}[row["group"]]
    return effect


def report(summary,focus,control):
    names = {"ertele":"Erteleme","kosul":"Koşul ve yüklem"}
    lines = ["# P581 · Koşul ve son yüklem","",
             "P579 bağlam seçimleri üzerinde iki ayrı kol karşılaştırıldı. P580 dar kolunun 10 değişimi ana grup, "
             "yalnız geniş kolda değişen “insan” ayrı kontroldür.","",
             "| Kol | Kazanım / 8 | Önlenen kayıp / 2 | Kayıp | Doğru | Yanlış | BPE |",
             "|---|---:|---:|---:|---:|---:|---:|",
             "| P579 bağlam | — | — | — | 22.070 | 339 | 4.634 |",
             "| P580 dar | 8 | 0 | 2 | 22.076 | 333 | 4.634 |"]
    for arm,label in names.items():
        v = summary[arm]
        t = v["totals"]
        lines.append(f"| {label} | {v['gains']} | {v['spared']} | {v['losses']} | "
                     f"{t['correct']} | {t['wrong']} | {t['bpe']} |")
    lines.extend(["","## Üç durum değişimi örneği","",
                  "| Bağlam | Kaynak | Koşul | Ayrı son yüklem | Erteleme | Koşul ve yüklem |",
                  "|---|---|---|---|---|---|"])
    for r in focus:
        if r["mixed"]:
            source = "sıfat-fiil" if json.loads(r["reference"])[3]=="ADJ" else "çekimli fiil"
            cond = "var" if r["p581_conditional"] else "yok"
            lines.append(f"| {cell(r['context'])} | {source} | {cond} | {r['p581_predicate'] or '—'} | "
                         f"{verdict(r,'ertele')} | {verdict(r,'kosul')} |")
    lines.extend(["","Erteleme kolu üçünde de P579 seçimini saklar. Diğer kol, yönelme öbeğini izleyen "
                  "koşullu fiilden sonra ayrı bir son yüklem arar. Uyum ölçütü kayıtlı kaynak çözümlemesidir. "
                  "Bu küçük grupta sözdizimsel yorum ve kaynak etiketi ayrıca incelenmelidir.","",
                  "## Diğer yedi öneri","",
                  "| Bağlam | Erteleme | Koşul ve yüklem |","|---|---|---|"])
    for r in focus:
        if not r["mixed"]:
            lines.append(f"| {cell(r['context'])} | {verdict(r,'ertele')} | {verdict(r,'kosul')} |")
    lines.extend(["","## Ayrı kontrol","",cell(control["context"]),"",
                  "P580 geniş kolu bu sözcüğü sıfat olarak seçmişti. P579 ve P580 dar kolunda ad okuması vardı. "
                  "Bu konum ana grubun ve önlenen iki kaybın dışında tutuldu."])
    for arm,label in names.items():
        pos = json.loads(control[arm+"_choice"])[3]
        lines.append(f"- {label} kolunda {pos} · {verdict(control,arm)}")
    lines.extend(["","## Koruma","",
                  "| Kol | 22.070 doğru | 27 engel | 489 tarihsel | Önceki 49 | 224 karşılaştırma | Hedef dışı değişim | Koruma | Tam hedef |",
                  "|---|---:|---:|---:|---:|---:|---:|---|---|"])
    for arm,label in names.items():
        v = summary[arm]
        g = v["kept"]
        lines.append(f"| {label} | {g['correct']} | {g['blocks']} | {g['history']} | {g['prior49']} | "
                     f"{g['comparison']} | {v['outside']} | {'geçti' if v['preservation'] else 'incele'} | "
                     f"{'evet' if v['full_target'] else 'hayır'} |")
    for arm,label in names.items():
        v = summary[arm]
        dev,web = v["panels"]["DEV"],v["panels"]["P225"]
        lines.extend(["",f"{label} kolunda DEV'de {dev['gains']} kazanım, {dev['losses']} kayıp. "
                      f"P225'te {web['gains']} kazanım, {web['losses']} kayıp."])
    lines.extend(["","Gruplar örtüşür. 489 tarihsel konumda 484 doğru ve beş BPE vardır. "
                  "Önlenen kayıplar 22.070 eski doğruya dahildir. Tam hedef sekiz kazanım ve tüm korumaların birlikte sağlanmasıdır.",
                  "","28.450 DEV ve P225 geliştirme konumu incelendi. Kararlar P580 önerileriyle sınırlıdır. "
                  "Bu örnekler tasarımda kullanıldı. Bağımsız test, eğitim, kalibrasyon, etiket değişikliği ve yayına aktarım yoktur.",""])
    return "\n".join(lines)
