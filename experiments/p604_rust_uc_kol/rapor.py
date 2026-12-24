"""Her çift kendi arşiviyle karşılaştırılır."""


def n(v):
    return format(v, ",").replace(",", ".")


def report(result):
    if result["exact"]:
        title = "Üç kolda tüm kararlar, sıralı kimlikler ve kayıtlı puanlar eşleşti."
    elif result["structural_match"] and result["scores_close"]:
        title = "Üç kolda kararlar ve kimlikler eşleşti. Puanlarda küçük sayısal farklar var."
    else:
        title = "P563 ile fark var. İlgili kol ve alanları incelemek gerekiyor."
    lines = ["# P604 · Üç Rust kolunun P563 karşılaştırması", "", "**" + title + "**", "",
             "Her satır aynı kolun arşivine göre ölçüldü. A ve B, P561 ağırlıklarını ve kendi P562 kapılarını kullandı.",
             "", "| Kol | Aynı konum kararı | Aynı ID dizili cümle | ID sayısı Rust / P563 | Farklı birim | Kaybedilen doğru | Yeni doğru |",
             "|---|---:|---:|---:|---:|---:|---:|"]
    labels = {"A": "P561-A", "B": "P561-B", "P185": "P185"}
    for a, t in result["arms"].items():
        lines.append(f"| {labels[a]} | {n(t['positions']-t['position_diff'])} / {n(t['positions'])} | "
                     f"{n(t['token_sentences'])} / {n(t['sentences'])} | {n(t['tokens'])} / {n(t['reference_tokens'])} | "
                     f"{n(t['struct_diff'])} | {n(t['lost'])} | {n(t['gained'])} |")
    lines += ["", "Konum kararı, seçilen aday ile fiziksel kimlikleri, kabul yolu ve gerekçesini, yayılan ID dizisini ve değerlendirme sonucunu kapsar. Birim denetimi ayrıca tüm sınırları, aday kümelerini, fiziksel sırayı ve arama durumunu karşılaştırır. Puanlar ayrı ölçülür.",
              "", "## Kaynak etiketiyle tam yol uyumu", "", "Her hücre Rust / P563 sırasındadır.",
              "", "| Panel | Kol | Doğru kabul | Yanlış kabul | Belirsiz kabul | BPE | Bölünmüş |",
              "|---|---|---:|---:|---:|---:|---:|"]
    for panel, group in result["panels"].items():
        for a, c in group.items():
            cells = [f"{n(c[k])} / {n(c['ref_'+k])}" for k in ("correct", "wrong", "unknown", "bpe", "split")]
            lines.append(f"| {panel} | {labels[a]} | " + " | ".join(cells) + " |")
    lines += ["", "## A2 puanları", "",
              "| Kol | Alan | Karşılaştırılan | Fark | Tek yanda eksik | En büyük mutlak fark | 1e−12 üstü |",
              "|---|---|---:|---:|---:|---:|---:|"]
    for a, t in result["arms"].items():
        for k in ("risk", "prob"):
            if t[k+"_n"]:
                lines.append(f"| {labels[a]} | {k} | {n(t[k+'_n'])} | {n(t[k+'_diff'])} | "
                             f"{n(t[k+'_missing'])} | {t[k+'_max']:.8g} | {n(t[k+'_over'])} |")
    lines += ["", "P185 risk puanı verir. A ve B için kalibre edilmiş olasılık ve risk birlikte izlenir. "
              "1e−12 yalnızca farkı sınıflandırır. Kabul kararı her kolun özgün eşiğini kullanır. Tam eşleşme için sayısal fark da sıfır olmalıdır.",
              "", "## Alanlara göre fark sayıları", ""]
    for a, t in result["arms"].items():
        fields = [f"{k[5:]} {n(v)}" for k, v in sorted(t.items()) if k.startswith("diff_") and v]
        lines.append(f"- {labels[a]} · " + (", ".join(fields) or "Yapısal fark yok."))
    lines += ["", "DEV ve P225 daha önce incelenmiş geliştirme verileridir. P563 arşivinde ham A3 puan vektörleri bulunmadığından seçilen aday, A2 puanı ve çıktılar karşılaştırıldı.",
              "", "P571 birleştirmesi, P601 bağlam adımları ve bağımsız Rust kurulum sınaması sonraki aşamalardır. v0.2.0-rc.2 yayını beklemede.",
              "", f"Koşu `runs/{result['run']}` içinde `sonuclar.json`, `farklar.tsv.gz`, `motor.json` ve `receipt.json` bulunur.", ""]
    return "\n".join(lines)
