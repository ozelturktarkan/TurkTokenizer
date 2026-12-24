def render(result, rows):
    r = result
    lines = ["# P246 · Geri vokal için belge tanıkları", "",
             f"A2 üç hedefin {r['accepted']}/3 tanesinde geri/ADJ kök ID’si 217299’u yayımladı. "
             f"Tanık özelliği {r['active']}/3 hedefte etkinleşti.", "",
             "| Hedef | P245 puanı | P246 puanı | Fark | Yol | Çıktı ID’leri |",
             "|---|---:|---:|---:|---|---|"]
    for row in (row for row in rows if row["group"] in {"target","remaining","motion"}):
        a,b = row["p245"],row["p246"]
        name = "gerisin geri masaya dönmüş" if row["group"] == "motion" else row["label"]
        lines.append(f"| {name} | {a['score']:.6f} | {b['score']:.6f} | "
                     f"{b['score']-a['score']:+.6f} | {b['route']} | {b['emitted']} |")
    status = "korundu" if r["remaining_bpe"] else "değişti"
    lines.extend(["", f"“Geri kalanın” için P245’in BPE çıktısı ve cümle ID’leri {status}. "
                  f"Zarf denetimlerinde 217302 ve bütün cümle ID’leri {r['adverb_ids_kept']}/15 kez korundu. "
                  f"Diğer isim hedeflerinin {r['other_noun_sentences_kept']}/6 tanesinde cümle aynı kaldı. "
                  f"İşaretli sözcükler dışındaki fiziksel değişim sayısı {r['other_span_changes']}.", "",
                  f"17 geçişten {r['votes']} dış TRAIN belgesi birer oy verdi. Öğrenilen logit katsayısı "
                  f"{r['weight']:.6f}. P245’in eşiği {r['threshold']:.6f}.", "",
                  "Ölçüm seçilmiş bir geliştirme paneline aittir. P185 taban sürümdür.", ""])
    return "\n".join(lines)
