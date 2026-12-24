def render(result):
    yes, no = result["focus"]
    witness = result["witness"]
    counts = result["counts"]
    def passed(flag):
        return "geçti" if flag else "karşılanmadı"
    lines = [
        "# P215 · Ali’nin aktarılan sözü ve konuşmanın muhatabı", "",
        f"Eylem bağı ve koruma ölçütü **{passed(result['role_success'])}**. "
        f"Fiziksel kök/ek yolu dahil ölçüt **{passed(result['full_success'])}**.", "",
        f"Ön ad tanığı **{witness['phrase']}**, TRAIN belgesi `{witness['document']}`, "
        f"cümle `{witness['sentence']}`. İki hedefte de aynı tanık kullanılıp tanıksız kolun "
        f"çekimser kalması **{passed(result['same_witness_control'])}**.", "",
        "| Özgün TRAIN cümlesi | Bağlanan eylem | Seçilen yol / fiziksel ID | Gerekçe |",
        "|---|---|---|---|",
    ]
    for row in (yes, no):
        d = row["decision"]
        paths = ", ".join(f"{k} → {v}" for k,v in row["selected_ids"].items()) or "çekimser"
        lines.append(f"| {row['text']} (`{row['sentence']}`) | {d['predicate'] or '—'} | {paths} | {d['reason']} |")
    lines.extend(["", f"Babaoğlu’nun özgün yazımındaki referans ID dizileri `{yes['reference_ids']}`. "
                  f"Küçük harfli, kesmesiz yazımdan oluşturulan adaylarda referans "
                  f"{'var' if yes['reference_in_pool'] else 'yok'}. "
                  f"İki yazımda da aynı tek fiziksel yolu seçme ölçütü **{passed(yes['exact_physical'])}**.", "",
                  f"P214 panelinde {counts['unchanged']}/313 karar ve ID dizisi, {counts['exact_preserved']}/13 "
                  f"tek doğru yol ve {counts['common_preserved']}/208 cins isim kararı korundu. "
                  f"Yeni yanlış özel ad sayısı {counts['new_false_proper']}. "
                  f"Panelde yeni özne bağı sayısı {counts['new_actor_links']}.", "",
                  f"Şenol Güneş’in çalıştırdığı bağlamda [98996, 223534] denetimi "
                  f"**{passed(counts['senol'])}**, “hatalarıyla oynadık” çekimserlik denetimi "
                  f"**{passed(counts['senol_negative'])}**.", "",
                  "İki yeni konum önceden incelenmiş TRAIN örnekleridir. "
                  "Eylem bağı metinden çıkarılır. IMST özne bağı ve özgün yazımdaki fiziksel yol değerlendirmede kullanılır. "
                  "P185 üretim kabulü bu ölçümün kapsamı dışındadır.", ""])
    return "\n".join(lines)
