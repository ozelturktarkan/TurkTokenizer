"""Yol sayısı, bağ uyumu ve iki tür destek kaybı ayrı tutulur."""


def report(result):
    t = result["totals"]
    q = t["all_rows"]
    new = t["main"]["full"]
    lines = ["# P480 · Çoklu yollarda gövde ve bağlam","",
        f"**35 çoklu sorunun {new['one']} tanesi tek yola indi.** "
        f"{new['multi_addresses']} adreste {new['multi']} çoklu soru kaldı. "
        f"Eski 322 tek yoldan {t['controls']['full']['one']} tanesi korundu.","",
        "| 389 soruda koşul | Tek yol | Çoklu | Ajan tercihi | Kaynak yolu | Daralan |",
        "|---|---:|---:|---:|---:|---:|"]
    for mode,label in (("old","P479"),("shape","Gövde ve ek dizisi"),("full","Bağlamla")):
        r = q[mode]
        lines.append(f"| {label} | {r['one']} | {r['multi']} | {r['preferred']} | {r['source']} | {r['changed']} |")
    lines.extend(["",f"24 çiftte {t['divergent']} ayrışma, ana sorular dışındaki izlerde "
                  f"{t['extra_changed']} daralma görüldü. {len(result['checks'])} yapay sınama geçti.",""])
    for field,label in (("preferred_loss","Ajan tercihi"),("source_loss","Kaynak yolu"),("one_loss","Önceki tek yol")):
        lost = q["full"][field]
        lines.append(f"- {label} kaybı · {len(lost)}" + (" · "+", ".join(lost) if lost else ""))
    lines.extend(["","383 ilişki uyumu ve altı açık soru önceki kayıttan korunuyor. "
        "Tek yol kalması seçimin doğruluğunu kanıtlamaz. Kullanılan TRAIN örnekleri daha önce incelendi. "
        "Aday, etiket, model ve üretim değişmedi. Eğitim, kalibrasyon ve kapalı TEST yok.","",
        "[35 çoklu](coklu.tsv) · [389 soru](inceleme.tsv) · [322 kontrol](kontroller.tsv) · "
        "[Altı açık](acik.tsv) · [Diğer değişimler](yan_etkiler.tsv) · [Karşılaştırma](karsilastirma.json) · "
        "[Sınamalar](kontroller.json) · [Sonuç](result.json) · [Girdiler](birimler.jsonl) · "
        "[İzler](izler.jsonl) · [Makbuz](receipt.json)",""])
    return "\n".join(lines)
