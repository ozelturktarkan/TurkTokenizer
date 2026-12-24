import json


def render(r):
    c = r["checks"]
    verdict = "karşılandı" if r["success"] else "tam karşılanmadı"
    lines = ["# P211 · Gün sayısı ile çekimli ay adı", "",
             f"Pilot hedefi {verdict}. P210'un çekimser kaldığı yedi tarihte tek doğru fiziksel kök ve ek yolu "
             f"kazanan konum sayısı {c.get('days_gained',0)}/7. "
             f"Kazanım görülen TRAIN belgesi sayısı {len(r['gained_documents'])}.",
             "", "| Kol | Doğru özel ad / 105 | Çekimser özel ad / 105 | Sahte özel ad / 208 cins isim | Tek doğru fiziksel özel ad yolu |",
             "|---|---:|---:|---:|---:|"]
    for arm,label in (("P210","P210"),("number_only","Yalnız 1–31 komşuluğu"),("calendar","Takvim ve sayı bağlamı")):
        m = r["totals"][arm]
        lines.append(f"| {label} | {m.get('PROPN/PROPN',0)} | {m.get('PROPN/abstain',0)} | "
                     f"{m.get('NOUN/PROPN',0)} | {m.get('one_physical_proper_correct',0)} |")
    lines += ["",f"Takvim kolunda 208 cins isimde yeni sahte destek {c.get('new_false_proper',0)}. "
              f"P210'un dört kişi adı yolu {c.get('people_preserved',0)}/4 korundu. "
              f"Yedi hedef dışındaki kararlar ve yollar {c.get('controls_preserved',0)}/306 korundu. "
              f"Yeni yanlış tek yol {c.get('new_wrong_path',0)}, kaybedilen referans {c.get('prior_reference_lost',0)}.",
              "", "## Günler ve yüzde karşı örneği", "",
              f"‘Yüzde 2,6 Aralık’ta’ kontrolü {'geçti' if c.get('percent_blocked') else 'geçmedi'}. "
              "Burada referans da özel ad olduğu için gerekçeyi sözcük türünden ayrı ölçüyoruz. "
              "Kontrolün geçmesi için yalın sayı kolunun destek vermesi, takvim kolunun oranı tanıyıp P210 kararını koruması gerekir.",
              "", "| Cümle | Özgün hedef | Okunan sayı | Sayı kolu | Takvim kolu | Sayının yorumu | Takvim kolunda kalan yol |",
              "|---|---|---|---|---|---|---|"]
    for x in r["focus"]:
        paths = []
        for k in x["canonical"]:
            lemma, pos, events, _ = json.loads(k)
            paths.append(" + ".join([lemma + "/" + pos] + [e for e,_ in events]))
        label = x["reason"]
        if x["detected"] and not x["changed"]:
            label += " (yeni tek fiziksel yol açılmadı)"
        lines.append(f"| {x['sentence']} | {x['source']} | {x['expression'] or '—'} | {x['naive']} "
                     f"| {x['calendar']} | {label} | {' / '.join(paths) or '—'} |")
    lines += ["", "Kaynak, P210'un önceden incelenmiş 56 yazımlık TRAIN panelidir. Pozitif örneklerde "
              "hedefin özgün büyük harfi ve kesmesi yalnız denetim ve raporlama için kullanılır. "
              "Koşu dizinindeki `decisions.jsonl` her konumun üç kararını, takvim kolunun seçtiği özel adların fiziksel ID dizilerini ve gerekçeleri içerir. "
              "‘Yemeği 3 ocakta aynı anda pişirdik’ gibi sayıların miktar bildirdiği kullanımlar, bu panelden genelleme yapmayı sınırlar."]
    return "\n".join(lines)+"\n"
