"""Yol sayısı, bağ uyumu ve iki tür destek kaybı ayrı tutulur."""


def report(result):
    t = result["totals"]
    q = t["all_rows"]
    new = t["main"]["full"]
    lines = ["# P482 · Kök türü, çatı, emir ve ek sırası","",
        f"**11 çoklu sorunun {new['one']} tanesi tek yola indi.** "
        f"{new['multi_addresses']} adreste {new['multi']} çoklu soru kaldı. "
        f"Eski 346 tek yoldan {t['controls']['full']['one']} tanesi korundu.","",
        "| 389 soruda koşul | Tek yol | Çoklu | Ajan tercihi | Kaynak yolu | Daralan |",
        "|---|---:|---:|---:|---:|---:|"]
    for mode,label in (("old","P481"),("shape","Yerel bağlam"),("full","Dış belge tanıkları dahil")):
        r = q[mode]
        lines.append(f"| {label} | {r['one']} | {r['multi']} | {r['preferred']} | {r['source']} | {r['changed']} |")
    lines.extend(["",f"24 çiftte {t['divergent']} ayrışma, ana sorular dışındaki izlerde "
                  f"{t['extra_changed']} daralma görüldü. {len(result['checks'])} yapay sınama geçti.",""])
    for field,label in (("preferred_loss","Ajan tercihi"),("source_loss","Kaynak yolu"),("one_loss","Önceki tek yol")):
        lost = q["full"][field]
        lines.append(f"- {label} kaybı · {len(lost)}" + (" · "+", ".join(lost) if lost else ""))
    study = t["study"]
    roots = {r["position"]:r for r in study["lemmas"]}
    lines.extend(["","## İncelenen 11 soru","",
        "| Konum | Yazım | Önce | Yerel | Son | Ad / sıfat tanığı | Kaynak kök ve tür | Tam kaynak yolu | Gerekçe |",
        "|---|---|---:|---:|---:|---|---|---|---|"])
    bank = {(v["package"],v["position"]):v for v in result["comparison"]["evidence"]}
    for r in result["rows"]:
        if r["group"]!="çoklu":
            continue
        v = bank[r["package"],r["position"]]
        proof = v["proof"]
        count = f"{len(proof['NOUN'])} / {len(proof['ADJ'])}" if proof else "—"
        root = "var" if roots[r["position"]]["full"] else "yok"
        path = "var" if r["full"]["source"] else "yok"
        lines.append(f"| {r['position']} | {r['raw']} | {len(v['old'])} | {len(v['shape'])} | "
                     f"{len(v['full'])} | {count} | {root} | {path} | {v['note'] or 'ek kanıt yok'} |")
    lost = [p for p,r in roots.items() if r["old"] and not r["full"]]
    lines.extend(["",f"Kaynak kökü ve türü için destek kaybı · {len(lost)}" + (" · "+", ".join(lost) if lost else ""),
                  "Destek için kalan yollardan birinin uyuşması yeterlidir."])
    lines.extend(["",f"Beş kök sorusundan {study['aligned']} tanesinin TRAIN cümlesi hizalandı. "
                  "Tanık sayıları farklı belgelerden gelir. Çelişen kanıtta seçim yapılmaz.","",
                  "## Ayrı görev önerileri","",
                  f"P481’den {study['warnings']} uyarı korundu. {study['command']} olumsuz emir önerisi var. "
                  f"Emir seçilseydi ana grupta {len(study['conflicts'])} kaynak desteği kaybolacaktı. "
                  "Bu öneriler fiziksel yolları değiştirmedi.",""])
    for v in result["comparison"]["rivals"]:
        lines.append(f"- {v['position']} “{v['raw']}” · {v['note']}")
    lines.extend(["","383 ilişki uyumu ve altı açık soru önceki kayıttan korunuyor. "
        "Tek yol kalması seçimin doğruluğunu kanıtlamaz. Kullanılan TRAIN örnekleri daha önce incelendi. "
        "Aday, etiket, model ve üretim değişmedi. Eğitim, kalibrasyon ve kapalı TEST yok.","",
        "[11 çoklu](coklu.tsv) · [389 soru](inceleme.tsv) · [346 kontrol](kontroller.tsv) · "
        "[Altı açık](acik.tsv) · [Kanıt](kanit.tsv) · [Rakipler](rakipler.tsv) · [Diğer değişimler](yan_etkiler.tsv) · [Karşılaştırma](karsilastirma.json) · "
        "[Sınamalar](kontroller.json) · [Sonuç](result.json) · [Girdiler](birimler.jsonl) · "
        "[İzler](izler.jsonl) · [Makbuz](receipt.json)",""])
    return "\n".join(lines)
