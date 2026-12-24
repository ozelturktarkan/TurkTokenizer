"""Koşullar arasındaki değişimi ve kayıpları göster."""


def report(result):
    t = result["totals"]
    full = t["main"]["full"]
    lines = ["# P476 · -ken ve eylem bağı","",
        f"**{full['match']}/138 zaman bağı.** P470’in 67 eşleşmesine göre {len(full['won'])} kazanım ve "
        f"{len(full['lost'])} kayıp. Açık kalan {138-full['match']} ilişki var.","",
        "| Koşul | Uyum | Farklı öneri | Erteleme | Tercih ve bağ | Tek yol ve bağ |",
        "|---|---:|---:|---:|---:|---:|"]
    for mode,label in (("old","P470"),("local","Tek kayıt"),("full","Alıntı devamıyla")):
        c = t["main"][mode]
        lines.append(f"| {label} | {c['match']} | {c['conflict']} | {c['deferred']} | {c['preferred']} | {c['unique']} |")
    lines.extend(["",f"Başka kayıtta dayanak beklenen üç örneğin {t['cross']['full']['match']} tanesi eşleşti. "
        "Üçü de 138 içinde. Alıntı işareti olan 30 kayıt için TRAIN’de 29 devam cümlesi vardı. "
        "3.316.69 bulunmadığından bu geçişe öneri eklenmedi.","",
        f"Diğer dallarda {t['other']['full']['match']}/14 bağ uyumu. Karşı örnekte "
        f"{'öneri var' if t['control_proposed'] else 'öneri yok'}. Hedef dışı {t['extra']} kayıt içinde "
        f"{t['changed']} değişiklik. {len(result['checks'])} yapay sınama geçti.",""])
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
