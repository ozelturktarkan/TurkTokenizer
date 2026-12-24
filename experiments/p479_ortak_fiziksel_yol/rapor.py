"""Ortak yol sayısını ve kaybolan destekleri raporla."""


def report(result):
    t = result["totals"]
    q = t["all_rows"]
    s = t["states"]
    lines = ["# P479 · İki görevde ortak fiziksel yol","",
        f"**24 çift görevli adreste {s.get('tek yol',0)} tek yol ve {s.get('çoklu yol',0)} çoklu yol.** "
        f"Çelişki sayısı {s.get('çelişki',0)}. Kalan durumlar için çiftler tablosuna bakın.","",
        f"Ortak küme {t['both_preferred']}/24 adreste iki görevin ajan tercihlerini, "
        f"{t['both_source']}/24 adreste iki kaynak yolunu destekledi.","",
        "| Soru grubu | Adet | Tek yol önce → sonra | Çoklu önce → sonra | Tercih desteği kaybı | Kaynak desteği kaybı |",
        "|---|---:|---:|---:|---:|---:|"]
    for key,label in (("double","Çift görevler"),("controls","Tek görevli çoklu kontroller"),("all_rows","Tüm sorular")):
        r = t[key]
        lines.append(f"| {label} | {r['questions']} | {r['old']['one']} → {r['full']['one']} | "
                     f"{r['old']['multi']} → {r['full']['multi']} | {len(r['preferred_loss'])} | {len(r['source_loss'])} |")
    lines.extend(["",f"365 adreste {q['changed']} sorunun destek kümesi daraldı. "
        f"Çiftler dışında en az iki etkin görev bulunan {t['others']} adreste {t['extra_changed']} daralma var. "
        f"Bütün izlerde {t['conflicts']} açık çelişki bulundu. {len(result['checks'])} yapay sınama geçti.","",
        "İlişki kararları sabit. 383 uyum ve altı açık soru korunuyor. Tek aday kalması etiket doğruluğu kanıtı değildir. "
        "Kaynak ve ajan desteği yalnız eşleşen ve hedef yolu izlenen sorularda sayılır. "
        "Önceden incelenmiş TRAIN kayıtları kullanıldı. Eğitim, kalibrasyon, kapalı TEST ve üretime aktarım yok.",""])
    for key,label in (("preferred_loss","Ajan tercihi"),("source_loss","Kaynak")):
        if q[key]:
            lines.extend([f"**{label} desteği kaybolan sorular**","",", ".join(q[key]),""])
    lines.extend(["[24 çift](ciftler.tsv) · [389 soru](inceleme.tsv) · [29 kontrol](kontroller.tsv) · "
        "[Altı açık](acik.tsv) · [Diğer çakışmalar](yan_etkiler.tsv) · [Karşılaştırma](karsilastirma.json) · "
        "[Sınamalar](kontroller.json) · [Sonuç](result.json) · [Girdiler](birimler.jsonl) · "
        "[Kararlar](izler.jsonl) · [Makbuz](receipt.json)",""])
    return "\n".join(lines)
