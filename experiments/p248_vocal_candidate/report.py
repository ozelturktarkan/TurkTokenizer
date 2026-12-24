import json

from experiments.p247_vocal_yap.report import number

LABELS = {
    "p247_gains": "P247’nin on kazanımı",
    "p246_gains": "P246’nın üç kazanımı",
    "adverbs": "Zarflar ve gerisin geri",
    "indirect": "Ayrık, sıralı veya başka nesneli yapılar",
    "other_nouns": "Diğer isim bağları",
    "remaining": "Geri kalanın, BPE",
}


def render(r, rows):
    targets = [x for x in rows if x["group"] == "no_head"]
    c = r["calibration"]
    lines = ["# P248 · Geri vokal yapmak ve seçilmeyen isim adayı", "",
             f"Altı hedefin **{r['head_candidate']}/6** tanesinde A1 yalın vokal/NOUN adayını içeriyor. "
             f"Bağ koşulları **{r['linked']}/6** konumda sağlandı. A3 geri/ADJ yolunu **{r['selected']}/6** "
             f"konumda seçti. A2 bu yolun 217299 ID’sini **{r['accepted']}/6** konumda yayımladı.",
             f"Bağ ve fiziksel kabul aynı konumda **{r['linked_and_accepted']}/6**. "
             f"Tanık katkısı çıkarılırsa aynı {number(r['threshold'])} eşiğinde "
             f"{r['accepted_without_witness']}/6 kabul kalıyor.",
             "", "### Geri kararları", "",
             "| Belge | Eylem | Bağ denetimi | A3 ID | Tanıksız A2 | Son A2 | Çıktı |",
             "|---|---|---|---|---:|---:|---|"]
    for row in targets:
        new = row["p248"]
        lines.append(f"| {row['label']} | {row['verb']} | {row['note']['reason']} | {new['ids']} | "
                     f"{number(row['base_score'])} | {number(new['score'])} | {new['route']} {new['emitted']} |")
    lines += ["", "### Vokal kararları", "",
              "İsim adayı yalnızca geri için bağlam bilgisi sağlar. Vokal ve sağdaki eylem P247 kararını korur. "
              f"Vokal için yayımlanan yalın isim yolu sayısı {r['head_emitted_as_noun']}/6.",
              "", "| Belge | Kaynak türü | P247’nin seçtiği yol | Alternatif isim ID | Vokal çıktısı |",
              "|---|---|---|---|---|"]
    for row in targets:
        head = row["head"]
        link = row["note"]["link"] or {}
        key = json.loads(head["selected"]) if head["selected"] else None
        selected = f"{key[0]}/{key[1]} → {key[3]}" if key else "—"
        lines.append(f"| {row['label']} | {row['source_head'][3]} | {selected} | "
                     f"{link.get('alternative_ids', '—')} | {head['route']} {head['emitted']} |")
    lines += ["", "### P247 ile karşılaştırma", "",
              "| Kontrol | Aynı karar ve cümle ID’leri | Yeni kural tetiklendi |", "|---|---:|---:|"]
    for name, label in LABELS.items():
        item = r["controls"][name]
        lines.append(f"| {label} | {item['unchanged']}/{item['total']} | {item['triggered']} |")
    lines += ["", f"İncelenen konum dışında değişen fiziksel karar sayısı {r['other_span_changes']}.",
              "", "### Kanıtın kapsamı", "",
              "Altı örnek daha önce incelenmiş TRAIN belgelerinden gelir. Kaynak altısında geri için ADJ, "
              "vokal için beşinde NOUN ve birinde VERB etiketi verir. "
              f"Yeni geri/ADJ kabulleri arasında kaynak türüyle uyuşmayanların sayısı {r['source_geri_disagreements']}. "
              "Bu karşılaştırma bağımsız insan değerlendirmesi değildir.",
              "", f"CALIB’de {c['sentences']} cümle tarandı. 24 öğrenme belgesinde {c['fit_windows']}, "
              f"17 eşik belgesinde {c['threshold_windows']} olası üçlü bulundu. "
              "P247’nin tanık öncesi modeli ve eşiği korundu. P248’in tek katsayısı ayrı 12 TRAIN belgesinde "
              f"öğrenildi ({number(r['weight'])}). Bu tanıklar genel geri ile vokal bağını destekler. "
              "Alternatif isim adayının kullanımı için ayrı kalibrasyon örneği yoktur.",
              "", "Geri kalanın eski eşik belgesindeki regresyon kontrolüdür. Özgün kaynak etiketleri, "
              "komşu adayları ve iki modelin kararları `decisions.json` içindedir."]
    return "\n".join(lines) + "\n"
