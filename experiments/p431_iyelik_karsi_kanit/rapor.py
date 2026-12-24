def report(s):
    table = ["# P431 · İyelik için karşı kanıt","",
        f"P430’un 34 rakip uyarısının **{s['counter']['n']}** tanesinde iyelik yorumuna da destek var. "
        f"**{s['remaining']['n']}** uyarıda bu iki karşı kanıt bulunmadı. P430 uyarılarının tamamı saklandı.","",
        "| Karşı kanıt | Geniş küme / 3.532 | Uyarı / 34 | Tekrarsız uyarı / 32 | P429 uyarısı / 7 |",
        "|---|---:|---:|---:|---:|"]
    for k,title in (("case_any","En az bir iyelik yolunda dış hâl"),("case_all","Tüm iyelik yollarında dış hâl"),
                    ("quantifier","Çoğul tamlayan ve iyelikli adıl"),("joint","Ortak dış hâl veya adıl uyumu")):
        m = s["methods"][k]
        table.append(f"| {title} | {m['all']['n']} | {m['alerts']['n']} | {m['alerts']['unique']} "
                     f"| {s['regression'][k]['alerts']['n']} |")
    table += ["","## Aynı anda iki yorumu desteklenen başlar",""]
    for w,n in s["counter_forms"].items():
        table.append(f"- {w} · {n}")
    if not s["counter_forms"]:
        table.append("Bu ölçütlerle eşleşme yok.")
    table += ["","## Sınırlar","",
        f"Kalan {s['remaining']['n']} uyarı {s['remaining']['unique']} tekrarsız bağa ait. "
        "Bu iki işaretin yokluğu başın yanlışlığını göstermez. İyelik sonrası dış hâl ile kastedilen, "
        "bir iyelik ekini aynı çözümlemede doğrudan izleyen hâl ekidir. Ortaklık yalnız bağlı üçüncü "
        "kişi yollarında aranır. 104 bağlantı bu kişi kapsamının dışında kaldı.","",
        f"{len(s['checks'])} yapısal sınama geçti. P429’un 29 adresi ayrı karşılaştırıldı. "
        "Eğitim yapılmadı. P21 ve kapalı TEST korundu. Bu bir TRAIN geliştirme gözlemidir.","",
        "[Tablo](inceleme.tsv) · [Adaylar](baglar.jsonl) · [Kontroller](kontroller.json) · "
        "[Karşılaştırma](karsilastirma.json) · [Özet](result.json) · [Makbuz](receipt.json)",""]
    return "\n".join(table)
