def number(value):
    return "—" if value is None else f"{value:.6f}".replace(".", ",")


def render(result, rows):
    r = result
    lines = ["# P247 · Geri vokal yapmak", "",
             f"On hedefte doğrulanan isim–fiil bağı **{r['linked']}/10**, A3’ün seçtiği doğru tam yol "
             f"**{r['selected']}/10**, A2’nin yayımladığı **217299** sayısı **{r['accepted']}/10**.",
             f"Hem doğru bağ hem fiziksel kabul aynı konumda **{r['linked_and_accepted']}/10**.",
             "", f"A2 eşiği {number(r['threshold'])}. Aynı eşikte dış tanık katkısı çıkarıldığında "
             f"doğru yol {r['accepted_without_witness_at_same_threshold']}/10 konumda açılıyor.",
             "", "### Hedefler", "",
             "| TRAIN belgesi | Sağdaki eylem | Bağ | A3 adayı | Yeni yolda tanıksız A2 | Son A2 puanı | Yayımlanan ID |",
             "|---|---|---|---|---:|---:|---|"]
    for row in rows:
        if row["group"] == "target":
            new = row["p247"]
            lines.append(f"| {row['label']} | {row['verb']} | {row['note']['reason']} | {new['ids']} | "
                         f"{number(row['base_score'])} | {number(new['score'])} | {new['route']} {new['emitted']} |")
    lines += ["", "### Kontroller", "", "| Kontrol | Aynı karar ve cümle ID’leri | Kural tetiklendi |",
              "|---|---:|---:|"]
    groups = [("gains","P246’nın üç kazanımı"), ("adverbs","Zarflar ve gerisin geri"),
              ("missing_head","Vokal için yalın isim yolu görülmeyen altı konum"),
              ("indirect","Ayrık, sıralı veya başka nesneli yapılar"), ("other_nouns","Önceki diğer isim bağları"),
              ("remaining","Geri kalanın, BPE")]
    for key, label in groups:
        c = r["controls"][key]
        lines.append(f"| {label} | {c['unchanged']}/{c['total']} | {c['triggered']} |")
    lines += ["", f"İşaretli konumların dışında değişen fiziksel karar sayısı {r['other_span_changes']}.",
              "", "### Kanıtın kapsamı", "",
              "On hedef daha önce incelenmiş TRAIN örnekleridir. Beklenen geri/ADJ yolu bağlam incelemesine dayanır. "
              "Özgün kaynak etiketleri decisions.json içinde korunur. On hedef A2 öğrenimine ve eşik seçimine katılmadı.",
              "12 dış TRAIN belgesi geri/ADJ ile vokal/NOUN bağını doğrular. Yeni yap/VERB bağının CALIB "
              "desteği aşağıda ayrıca sayılır. “Geri kalanın” eski eşik belgesinden alınan regresyon kontrolüdür.",
              "", "| CALIB | Kural etkin | Etiketle uyumlu | Uyuşmayan | Doğrulanamayan |", "|---|---:|---:|---:|---:|"]
    for key, label in (("fit","Öğrenme, 24 belge"), ("threshold","Eşik, 17 belge")):
        s = r["support"][key]
        lines.append(f"| {label} | {s['marked']} | {s['correct']} | {s['incorrect']} | {s['unverified']} |")
    return "\n".join(lines) + "\n"
