from experiments.p247_vocal_yap.report import number

GROUPS = {
    "gain": "P246 kazanımları", "adverb": "Zarflar", "motion": "Gerisin geri",
    "noun": "Diğer isim bağları", "remaining": "Geri kalanın",
    "separated_clear": "Ayrık yapılar", "coordination_shared_possible": "Sıralı yapı",
    "different_object": "Farklı nesne", "other_context": "Vokalden sonra başka sözcük",
    "unresolved_source": "Kaynakta VERB veya X olan iki ek kontrol",
}


def render(r, rows):
    targets = [x for x in rows if x["target"]]
    lines = ["# P249 · “Geri vokal yapmak” ifadesinde vokalin isim olarak seçilmesi", "",
             f"A3 yalın vokal/NOUN yolunu **{r['selected']}/16** konumda seçti. "
             f"A2, **{r['accepted']}/16** konumda 68886 yayımladı. "
             f"İki komşunun çıktısı korunarak üç sözcüğün de MORPH aldığı konum sayısı {r['complete_triples']}/16.",
             "", f"Kaynakta yalın isim etiketli {r['source_noun_total']} konumun "
             f"**{r['source_noun_accepted']}** tanesinde isim kabul edildi. "
             f"Kaynakla uyuşmayan isim kabulü sayısı **{len(r['source_conflicts'])}**. "
             "Stefan Olsdal belgesinde VERB, Creeping Death belgesinde ADJ etiketi korunuyor. "
             "Bu iki cümledeki isim yorumu ajan değerlendirmesidir.",
             "", "| P248 seçimi | Konum | P249 isim seçimi | 68886 çıktı | Kaynakla uyumlu kabul |",
             "|---|---:|---:|---:|---:|"]
    for tag, title in (("prior_noun", "İsim"), ("prior_adjective", "Sıfat")):
        g = r["by_previous"][tag]
        lines.append(f"| {title} | {g['total']} | {g['selected']} | {g['accepted']} | {g['source_noun_accepted']} |")
    lines += ["", "## Kararlar", "",
              f"Eşik {number(r['threshold'])}. Yeni yolda tanık katkısı olmadan bu eşiği geçen "
              f"{r['accepted_without_witness']}/16 konum var. İki komşusu korunan konum sayısı "
              f"{r['neighbours_unchanged']}/16.", "",
              "| Belge | Eylem | Kaynak | P248 A3 | P249 A3 ID | Tanıksız A2 | Son A2 | Yayımlanan | Kaynak karşılaştırması |",
              "|---|---|---|---|---|---:|---:|---|---|"]
    for x in targets:
        new = x["p249"]
        old = "NOUN" if x["group"] == "target" else "ADJ"
        comparison = ("uyumlu" if x["source_noun"] else "**uyuşmuyor**") if x["accepted"] else new["reason"]
        lines.append(f"| {x['label']} | {x['verb']} | {x['source_head'][3]} | {old} | {new['ids']} | "
                     f"{number(x['base_score'])} | {number(new['score'])} | {new['route']} {new['emitted']} | {comparison} |")
    lines += ["", "## P248 ile karşılaştırma", "",
              f"Kararı ve cümle ID’leri korunan kontrol sayısı **{r['unchanged']}/{r['control_total']}**. "
              f"Kontrollerde {r['control_triggers']} tetikleme var. Hedef vokal konumları dışında değişen "
              f"fiziksel karar sayısı **{r['other_span_changes']}**.", "",
              "| Kontrol | Aynı kaldı | Tetiklendi |", "|---|---:|---:|"]
    for tag, g in r["controls"].items():
        lines.append(f"| {GROUPS[tag]} | {g['same']}/{g['total']} | {g['triggered']} |")
    lines += ["", "## Kapsam", "",
              "Hedefler incelenmiş TRAIN örnekleridir. Kontrollerden “geri kalanın” eski eşik belgesindendir. "
              "Bağımsız doğruluk ölçülmedi. P21 seçimi değişmedi.",
              "", f"P246 arşivindeki 20 uygun müzik kaydından belge başına bir olumlu isim tanığı seçildi. "
              f"{r['witnesses']} belgenin {r['witness_reranks']} tanesinde eğitim için adayın koşullu olarak "
              f"yeniden sıralanması gerekti. Tek katsayı {number(r['weight'])}. Bu örnekler isim kullanımını "
              "destekler. İçlerinde doğrudan geri vokal yap… üçlüsü yoktur.",
              "", f"CALIB’de {r['calibration']['sentences']} cümlede zorunlu yüzey koşulu görülmedi. "
              "P247’nin tanık katkısı öncesindeki temel puan modeli ve eşiği kullanıldı. "
              "A2 puanları bu kalıp için bağımsız doğrulanmış olasılıklar değildir. "
              "Ayrıntılar koşu dizinindeki `decisions.json` ve `witnesses.json` dosyalarındadır."]
    return "\n".join(lines) + "\n"
