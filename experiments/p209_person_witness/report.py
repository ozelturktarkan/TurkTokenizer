ARMS = {"P208":"P208 kişi adı bağı", "same_sentence":"Yalnız aynı cümle",
        "other_document":"Yalnız başka TRAIN belgesi", "P209":"Aynı cümle veya başka belge",
        "including_unassigned":"Belge kimliği eksik TRAIN tanıkları da dahil",
        "combined_before":"P208 kişi bağı ve sıralama", "combined_after":"P209 kişi bağı ve P208 sıralaması"}


def sample(witnesses):
    if not witnesses:
        return "—"
    w = witnesses[0]
    if "corpus" in w:
        return f"{w['phrase']} ({w['group']}, cümle {w['sentence']})"
    return w["phrase"]


def render(result):
    c = result["checks"]
    verdict = "hedef karşılandı" if result["passed"] else "hedef tam karşılanmadı"
    lines = ["# P209 · Unvan veya meslek tanığı", "",
             f"Ana ölçümde {verdict}. Dört doğru desteğin **{c.get('correct_retained',0)}/4** kadarı "
             f"aynı yollarla korundu. Üç yanlış desteğin **{c.get('false_abstained',0)}/3** kadarı "
             f"çekimsere döndü. Diğer konumlarda kişi kararı ve sıralamayla birleşen sonuç "
             f"**{c.get('controls_preserved',0)}/306** kez P208 ile aynı kaldı.",
             "", "| Ölçüm | Doğru PROPN / 105 | Sahte PROPN / 208 | Çekimser (özel / cins) | Tek doğru fiziksel özel ad yolu |",
             "|---|---:|---:|---:|---:|"]
    for key, name in ARMS.items():
        m = result["metrics"][key]
        lines.append(f"| {name} | {m.get('PROPN/PROPN',0)} | {m.get('NOUN/PROPN',0)} | "
                     f"{m.get('PROPN/abstain',0)} / {m.get('NOUN/abstain',0)} | {m.get('one_physical_proper_correct',0)} |")
    lines += ["", "## Yedi eski destek", "",
              "| Hedef ve kaynak cümle | Referans | Aynı cümle | Başka TRAIN belgesi | Belge kimliği eksik | Ana karar | Kalan yol |",
              "|---|---|---|---|---|---|---:|"]
    for row in result["focus"]:
        ev = row["evidence"]
        cells = [f"{row['anchor']} [{row['target']}] · {row['sentence']}", row["tag"],
                 sample(ev["local"]), sample(ev["other_document"]), sample(ev["no_document_id"]),
                 "özel ad" if row["stance"] == "PROPN" else "çekimser", str(row["paths"])]
        lines.append("| " + " | ".join(cell.replace("|","\\|") for cell in cells) + " |")
    lines += ["", "Her tanık sütunu ilk uygun örneği gösterir. Bütün tanıklar, belge ve cümle kimlikleri, "
              "kanonik yollar ve her karşılaştırmanın kararı koşudaki `decisions.jsonl` dosyasındadır.",
              "", "BOUN TRAIN özgün belge kimliğini sağlamıyor. Bu kaynağın etkisi ek satırda gösterilmiştir. "
              "Ana ölçümde yerel tanık veya kimliği bilinen, hedef belgeden ayrı TRAIN belgesi gerekir.",
              "", "Panel 56 yazım, 313 konum ve 92 TRAIN belgesini içerir. Özel adlar kontrollü olarak küçültülmüş "
              "ve kesmeleri kaldırılmıştır. Bulgular P208’de incelenmiş geliştirme örnekleri içindir. "
              "P185 üretim kapısı bu ölçümde karar yayımlamaz."]
    return "\n".join(lines) + "\n"
