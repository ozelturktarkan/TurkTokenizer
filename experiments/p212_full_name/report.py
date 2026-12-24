def render(r):
    c = r["counts"]
    lines = ["# P212 · Başka TRAIN belgesinde tam kurum veya sokak adı", "",
             f"Beş hedefin {c.get('targets_gained', 0)}/5'inde P211'in çekimser kararından tek doğru fiziksel kök ve ek yoluna geçildi. "
             f"Koruma kontrolleri {'geçti' if r['controls_passed'] else 'geçmedi'}.", "",
             "| Kol | Doğru özel ad / 105 | Çekimser özel ad | Tek doğru fiziksel özel ad yolu | Sahte özel ad / 208 |",
             "|---|---:|---:|---:|---:|"]
    for arm, counts in r["totals"].items():
        lines.append(f"| {arm} | {counts.get('PROPN/PROPN',0)} | {counts.get('PROPN/abstain',0)} | "
                     f"{counts.get('one_physical_proper_correct',0)} | {counts.get('NOUN/PROPN',0)} |")
    lines += ["", "| Hedef veya kontrol | Konum | Uygun özel ad tanığı (belge sayısı) | Karar | Fiziksel ID dizisi | Gerekçe |",
              "|---|---|---:|---|---|---|"]
    for x in r["focus"]:
        ids = next(iter(x["physical"].values()), [])
        physical = ", ".join(map(str,ids[0])) if len(ids) == 1 else "—"
        lines.append(f"| {x['name']} | {x['sentence']} | {len(x['documents'])} | {x['stance']} | {physical} | {x['reason']} |")
    lines += ["", f"P211'in tek doğru fiziksel yollarından {c.get('prior_single_preserved',0)}/11'i korundu. "
              f"Beş hedef dışındaki {c.get('controls_preserved',0)}/308 karar ve yol korundu. "
              f"Yeni yanlış tam yol {c.get('wrong_changed',0)}.", "",
              "Karar dosyası her tanığın belge ve cümle kimliğini, tanık ifadesini ve elenme sayılarını içerir. "
              "Sonuç 92 TRAIN belgesinden önceden incelenmiş geliştirme paneline aittir. "
              "P185 tabandır. A2 kabulü ve BPE oranı bu pilotun ölçümleri dışında kalır."]
    return "\n".join(lines) + "\n"
