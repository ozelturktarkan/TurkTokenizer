def diff(n):
    return f"{n:+d}"


def render(r, decisions):
    counts, t, p = r["counts"], r["transitions"], r["replay"]
    b, n = counts["P185"], counts["P249"]
    gained = n["correct"] - t.get("correct->correct", 0)
    lost = b["correct"] - t.get("correct->correct", 0)
    removed = b["wrong"] - t.get("wrong->wrong", 0)
    lines = ["# P250 · Birikmiş değişikliklerin regresyon ölçümü", ""]
    if not r["p185_match"]:
        lines += ["**Uyarı.** Canlı P185 sayımları eski makbuzla uyuşmadı. Farkları yorumlamadan önce "
                  "result.json içindeki archived_p185 ve counts alanlarını karşılaştırın.", ""]
    else:
        lines += ["Canlı P185 sayımları önceki makbuzla eşleşti.", ""]
    lines += [f"P185’e göre doğru tam yol kabulünde **{diff(n['correct']-b['correct'])}**, "
              f"kaynakla uyuşmayan kabulde **{diff(n['wrong']-b['wrong'])}** fark var. "
              f"Yeni uyuşmazlık sayısı **{r['new_wrong']}**. Önceki uyuşmazlıkların {removed} tanesi "
              "artık uyuşmaz kabul olarak sayılmıyor.",
              "", "## Tekrar incelenmiş DEV", "",
              "| Model | Sözcük | Doğru | Uyuşmayan | Belirsiz kabul | BPE | Bölünmüş | Kısmi MORPH |",
              "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for arm, c in counts.items():
        lines.append(f"| {arm} | {c['words']} | {c['correct']} | {c['wrong']} | {c['unknown']} | "
                     f"{c['bpe']} | {c['split']} | {c['partial_morph']} |")
    lines += ["", "Kısmi MORPH, bölünmüş kaynak sözcüklerinin alt kümesidir. "
              "Aynı metin bir kez işlendi ve her kaynak konumu kendi belgesinde sayıldı.",
              "", f"Yeni doğru kabul {gained}, kaybedilen doğru kabul {lost}. "
              f"İki modelde de uyuşmayan ve seçilen yolu veya ID’si değişen {r['changed_wrong']} konum var.",
              "", "| P185 → P249 | Doğru | Uyuşmayan | Belirsiz | BPE | Bölünmüş |",
              "|---|---:|---:|---:|---:|---:|"]
    states = {"correct":"Doğru", "wrong":"Uyuşmayan", "unknown":"Belirsiz", "bpe":"BPE", "split":"Bölünmüş"}
    for old, label in states.items():
        lines.append(f"| {label} | " + " | ".join(str(t.get(old+"->"+new, 0)) for new in states) + " |")
    lines += ["", "| Uyuşmayan kabul | A1’de mevcut | A1’de yok | Arama eksik | Hizalama veya etiket belirsiz |",
              "|---|---:|---:|---:|---:|"]
    for label, row in (("P249 toplamı", r["wrong_a1"]), ("P185’e göre yeni", r["new_wrong_a1"])):
        lines.append(f"| {label} | " + " | ".join(str(row.get(k, 0)) for k in
                     ("present", "absent", "incomplete", "unresolved_or_unaligned")) + " |")
    lines += ["", "A1’de bulunmayan referans yolu seçici hatası sayılmaz. "
              "Yeni uyuşmazlıklar ve kaybedilen doğru yollar review.json dosyasında ayrı listelenir.",
              "", "## Önceki kararlar", "",
              "| Arşiv | P249 ile eşleşen kayıt |",
              "|---|---:|"]
    for key, label in (("P185","P185 · Üç tamlama ve çoğul iyelik vetosu"),
                       ("P241","P241 · İki geniş zaman yolu"), ("P243","P243 · Yönelme ve gelir gelmez"),
                       ("P244","P244 · Boşluksuz virgül ve tüm cümle ID’leri"),
                       ("P249/target","P249 · Geri vokal yap… üçlüsü"), ("P249/control","P249 · Eski kontroller")):
        c = p[key]
        lines.append(f"| {label} | {c['matched']}/{c['total']} |")
    conflicts = [x["label"]+" ("+x["source_pos"]+")" for x in decisions["replays"]
                 if x.get("noun_emitted") and x["source_pos"] != "NOUN"]
    lines += ["", "Arşiv eşleşmesi seçilen kanonik yolu, rotayı ve yayımlanan ID’leri denetler. "
              "Eski kabulün doğruluğu hakkında bağımsız kanıt sağlamaz. P241’de dört CALIB öğrenme örneği "
              "ve P249’da eski eşik belgesindeki “geri kalanın” yalnızca regresyon kontrolüdür.",
              "", f"P249 hedeflerinde 68886 yayımlanan konum sayısı {p['P249/target']['noun_emitted']}/16. "
              f"Kaynakla uyuşmayan isim kabulleri {len(conflicts)} adet. " + ", ".join(conflicts),
              "", "## P246 arşivinde geri sözcüğü", "",
              "| Belge grubu | Eski kararla aynı | Yeni 217299 | Kaybedilen 217299 | Yeni kabulde tür farkı | Eksik etiket |",
              "|---|---:|---:|---:|---:|---:|"]
    for key, label in (("training_doc","P249 tanık belgesi"), ("panel_doc","P249 panel belgesi"),
                       ("other_doc","Arşivdeki diğer belgeler")):
        c = p["P246/"+key]
        lines.append(f"| {label} | {c['matched']}/{c['total']} | {c['new_adj']} | {c['lost_adj']} | "
                     f"{c['source_conflict']} | {c['source_missing']} |")
    lines += ["", f"P247 ve P248’in bilinen 16 düzeltmesi hesaba katıldığında beklenenden farklı "
              f"geri kararı sayısı **{p['P246']['unexpected_change']}**. "
              "Buradaki tür karşılaştırması yalnızca geri içindir. Aynı konum önceki bir panelde de bulunabilir. "
              "Tabloların paydaları toplanmaz.", "", "## Son kuralın kapsamı", "",
              f"P248’den P249’a DEV’de {r['dev_triggers']} tetikleme ve {r['dev_physical']} fiziksel değişiklik var. "
              f"Tüm incelemede beklenen vokal konumları dışında **{r['outside']}** konumda tetikleme veya karar farkı var.",
              "", f"Kurmaca sekiz doğrudan kullanımda 68886 çıktısı {p['draft/positive']['matched']}/8. "
              f"On iki yakın kontrolde tetikleme ve fiziksel değişiklik görülmeyen cümle {p['draft/negative']['matched']}/12. "
              "Bu cümleler ajan taslağıdır.",
              "", f"{r['texts']} farklı metin kayıpsız geri çözüldü. DEV tekrar incelenmiş geliştirme verisidir. "
              "Arşivler ve kurmaca kontroller bağımsız başarı ölçümü sağlamaz. "
              "Kapalı TEST kullanılmadı. P21 kararlı sürümü değişmedi.",
              "", "Koşu dizininde decisions.json arşiv karşılaştırmalarını, paired.jsonl.gz tüm karar kayıtlarını, "
              "result.json belge farklarını ve model kimliklerini içerir."]
    return "\n".join(lines) + "\n"
