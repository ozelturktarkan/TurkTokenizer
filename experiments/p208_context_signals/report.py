LABELS = {"person":"Kişi adı bağı", "coordination":"Aynı türden sıralama", "combined":"İki işaret birlikte",
          "capital":"Kontrol · soldaki büyük harf", "connector":"Kontrol · komşu bağlaç/virgül"}


def rate(count, total):
    return f"{count}/{total} (%{100*count/total:.1f})".replace(".", ",")


def render(r):
    lines = ["# P208 · Aynı yazımda özel ad ve cins isim",
             "", f"{r['forms']} yazım, {r['rows']} konum, {len(r['documents'])} TRAIN belgesi. "
             "Özel adlar kontrollü olarak küçük harfe çevrilip kesmeleri kaldırılmıştır. "
             "Cins isimler kaynakta doğal küçük harflidir. Karşılaştırma referans etiketlerine göredir.",
             "", "| İşaret | Özel adda doğru PROPN | Cins isimde sahte PROPN | Cins isimde doğru NOUN | "
             "Özel adda yanlış NOUN | Çekimser (özel / cins) | Çelişki (özel / cins) |",
             "|---|---:|---:|---:|---:|---:|---:|"]
    for arm, label in LABELS.items():
        c = r["totals"][arm]
        def v(key):
            return c.get(key, 0)
        lines.append(f"| {label} | {rate(v('PROPN/PROPN'),c['PROPN'])} | {rate(v('NOUN/PROPN'),c['NOUN'])} | "
                     f"{rate(v('NOUN/NOUN'),c['NOUN'])} | {rate(v('PROPN/NOUN'),c['PROPN'])} | "
                     f"{v('PROPN/abstain')} / {v('NOUN/abstain')} | {v('PROPN/conflict')} / {v('NOUN/conflict')} |")
    lines += ["", "Aşağıdaki fark, her yazımda özel ad desteğinin iki taraftaki oranları çıkarılıp yazımlara eşit "
              "ağırlık verilerek hesaplanır. Pozitif değer, aynı yazımda işaretin özel ad cümlelerinde daha sık "
              "özel adı desteklediğini gösterir. İki tarafı da doğru sütunu, en az bir özel adı ve en az bir cins "
              "ismi açıkça doğru desteklenen yazımları sayar.",
              "", "| İşaret | Yazım başına ortalama fark (yüzde puan) | İki tarafı da doğru (yazım) | "
              "Doğru / sahte özel ad desteği görülen belge |",
              "|---|---:|---:|---:|"]
    for arm, label in LABELS.items():
        s = r["spread"][arm]
        gap = f"{s['macro_gap_pp']:+.2f}".replace(".", ",")
        lines.append(f"| {label} | {gap} | {s['both_classes_correct_forms']}/{r['forms']} | "
                     f"{s['positive_docs']} / {s['false_positive_docs']} |")
    lines += ["", "## Kök ve tam ek yolu", "",
              "| İşaret | Tek doğru kanonik yol | Tek yanlış kanonik yol | Birden çok yol kaldı | "
              "Çoklu yolların içinde referans var | Tek doğru fiziksel PROPN yolu |", "|---|---:|---:|---:|---:|---:|"]
    for arm, label in LABELS.items():
        c = r["totals"][arm]
        keys = ["single_correct","single_wrong","multiple","multiple_with_reference","one_physical_proper_correct"]
        lines.append("| " + label + " | " + " | ".join(str(c.get(k, 0)) for k in keys) + " |")
    lines += ["", "Son sütun, kaynakta geri döndüğü doğrulanmış fiziksel kök ve ek ID dizisinin "
              "tek başına kaldığı özel ad konumlarını sayar. Bir sınıf içinde birkaç yol açık kalabilir. "
              f"{r['noun_reference_missing']} cins isim konumunda tam NOUN referansı özgün havuzda bulunmuyor."]
    if r["mechanisms"]:
        lines += ["", "## Desteği hangi bağ verdi?", "",
                  "| İşaret | Bağ | Doğru PROPN | Sahte PROPN | Doğru NOUN | Yanlış NOUN | Kararsız veya çelişkili |",
                  "|---|---|---:|---:|---:|---:|---:|"]
        for item in r["mechanisms"]:
            c = item["counts"]
            values = [c.get(k,0) for k in ("PROPN/PROPN","NOUN/PROPN","NOUN/NOUN","PROPN/NOUN")]
            values.append(sum(c.values()) - sum(values))
            lines.append(f"| {LABELS[item['arm']]} | {item['reason']} | " + " | ".join(map(str,values)) + " |")
        lines += ["", "Her işaret ve karar yönü için kayıtlardaki ilk iki farklı yazımdan kısa bağlamlar.", ""]
        for example in r["examples"]:
            for item in example["items"]:
                lines.append(f"- {LABELS[example['arm']]} · referans {example['reference']}, destek {example['stance']}"
                             f" · {item['sentence']} · {item['context']}")
    lines += ["", "Kararlar yalnız bu tanı panelinde ölçüldü. Bu oranlar doğal küçük harfli kişi adı başarısı "
              "veya üretimdeki A2 kabul artışı için tahmin vermez.",
              "", "Koşu dizinindeki `decisions.jsonl` her özgün cümleyi, hedefi, tanığı, işaretin yönünü ve "
              "açık kalan tam yolları içerir. `by-form.json` her yazımın kaynak envanterini ve iki tarafının "
              "sayımlarını, `result.json` belge dağılımını ve iki işaretin birlikte verdikleri kararları içerir."]
    return "\n".join(lines) + "\n"
