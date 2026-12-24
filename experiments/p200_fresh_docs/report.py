def render(result):
    cells = result["cells"]
    primary = cells["new_new"]
    old = cells["old_old"]["relative_gain_percent"]
    gain = primary["relative_gain_percent"]
    lines = ["# P200 · P185 ve düz BPE, yeni tohumlar ve yeni belgeler", "", primary["verdict"], "",
             f"Yeni tohum ve yeni belgelerde P185'in düz BPE'ye göre göreli kayıp azalması **%{gain:+.3f}**. "
             f"P198'de bu değer %{old:+.3f} idi. Değişim {gain-old:+.3f} yüzde puan. "
             "Pozitif değer P185 lehinedir.", "",
             "| Yeni tohum | P185 bit/bayt | BPE bit/bayt | Fark (P185 − BPE) | P185 ilk bayt (bit) | BPE ilk bayt (bit) |",
             "|---:|---:|---:|---:|---:|---:|"]
    for r in primary["rows"]:
        lines.append(f"| {r['seed']} | {r['P185']:.4f} | {r['BPE']:.4f} | {r['delta']:+.4f} | "
                     f"{r['first_byte']['P185']:.4f} | {r['first_byte']['BPE']:.4f} |")
    lines += ["", "| Tohumlar | Belgeler | P185 bit/bayt | BPE bit/bayt | Fark | %95 belge aralığı | P185 lehine tohum |",
              "|---|---|---:|---:|---:|---|---:|"]
    for name,seed_label,doc_label in (("old_old","Eski","Eski DEV"),("new_old","Yeni","Eski DEV"),
                                      ("old_new","Eski","Yeni haber"),("new_new","Yeni","Yeni haber")):
        c = cells[name]
        lo,hi = c["ci"]
        wins = sum(r["delta"] < 0 for r in c["rows"])
        lines.append(f"| {seed_label} | {doc_label} | {c['means']['P185']:.4f} | {c['means']['BPE']:.4f} | "
                     f"{c['delta']:+.4f} | [{lo:+.4f}, {hi:+.4f}] | {wins}/3 |")
    lines += ["", "Birincil ölçüm yeni tohum × yeni haber satırıdır. Daha düşük bit/bayt daha iyidir. "
              "Aralıklar, üç tohum sabitken belgelerin eşlenmiş biçimde 4.000 kez yeniden örneklenmesine dayanır. "
              "Önceden belirlenen üstünlük ölçütü üç tohumda aynı yön ve sıfırı dışlayan belge aralığıdır. "
              "Diğer üç satır tohum ve belge değişimini yorumlamak içindir.",
              "", "P198 TRAIN örnekleri, mimari ve eğitim ayarları tekrar kullanıldı. Her model 5.897.552 parametreyle "
              "iki epoch, 384 adım, 80.834 eğitim hedef baytı ve 589.824 dolgulu konum işledi. "
              f"Dış panel {primary['docs']} ayrı Halk TV haberinden birer devam ve toplam {primary['bytes']} hedef baytı içerir. "
              "Kaynak ve örtüşme denetiminin kapsamı material.json içinde kayıtlıdır. Sonuç bu kaynak ve bütçe için geçerlidir."]
    return "\n".join(lines) + "\n"
