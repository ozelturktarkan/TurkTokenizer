"""Koşullar arasındaki değişimi ve kayıpları göster."""


def report(result):
    t = result["totals"]
    full = t["main"]["full"]
    lines = ["# P477 · -ken ve yargı sınırı","",
        f"**{full['match']}/138 zaman bağı.** P476’nın 115 eşleşmesine göre {len(full['won'])} kazanım ve "
        f"{len(full['lost'])} kayıp. Açık kalan {138-full['match']} ilişki var.","",
        "| Koşul | Uyum | Farklı öneri | Erteleme | Tercih ve bağ | Tek yol ve bağ |",
        "|---|---:|---:|---:|---:|---:|"]
    for mode,label in (("old","P476"),("local","Yüklem denetimi"),("full","Öbek denetimiyle")):
        c = t["main"][mode]
        lines.append(f"| {label} | {c['match']} | {c['conflict']} | {c['deferred']} | {c['preferred']} | {c['unique']} |")
    lines.extend(["",f"P476’da kaybedilen beş bağın {t['regression']['full']['match']} tanesi geri kazanıldı. "
        f"Diğer 18 açığın {t['remaining']['full']['match']} tanesi eşleşti. "
        f"P476’nın 115 eşleşmesinden {115-len(full['lost'])} tanesi korundu.","",
        f"Üç kayıtlar arası bağdan {t['cross']['full']['match']} tanesi eşleşti. Üçü de 138 içinde. "
        f"Diğer dallarda {t['other']['full']['match']}/14 bağ uyumu. Karşı örnekte "
        f"{'öneri var' if t['control_proposed'] else 'öneri yok'}. Hedef dışı {t['extra']} kayıt içinde "
        f"{t['changed']} değişiklik. {len(result['checks'])} yapay sınama geçti.",""])
    lines.extend(["## P476’da kaybedilen beş bağ",""])
    for row in result["rows"]:
        if row["group"]=="kayıp":
            lines.append(f"- {row['position']} “{row['raw']}” · {row['old']['head']} → "
                         f"{row['full']['head'] or 'yok'} · {'uyum' if row['full']['match'] else 'açık'}")
    lines.append("")
    if full["lost"]:
        lines.extend(["## Kaybedilen eski bağlar",""])
        for r in result["rows"]:
            if r["position"] in full["lost"]:
                lines.append(f"- {r['position']} “{r['raw']}” · beklenen {r['anchor']}, yeni öneri {r['full']['head'] or 'yok'}")
    lines.extend(["","Önceden incelenmiş TRAIN cümleleri ve ajan taslakları kullanıldı. Bağımsız değerlendirme, "
        "eğitim, kalibrasyon, üretime uygulama veya kapalı TEST yok.","",
        "[Tüm zaman bağları](inceleme.tsv) · [Açık kalanlar](acik.tsv) · [Kontroller](kontroller.tsv) · "
        "[Ek öneriler](ek_oneriler.tsv) · [Karşılaştırma](karsilastirma.json) · [Sınamalar](kontroller.json) · "
        "[Sonuç](result.json) · [Birimler](birimler.jsonl) · [İzler](izler.jsonl) · [Makbuz](receipt.json)",""])
    return "\n".join(lines)
