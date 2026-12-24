def render(r, decisions):
    totals, groups, panels = r["counts"], r["cohorts"], r["panels"]
    old, pilot, now = (totals[k] for k in ("P185", "P249", "P251"))
    cache, new_wrong = r["cache"], r["new_wrong_a1"]
    loss = groups["lost_436"].get("correct", 0)
    kept = groups["gained_194"].get("correct", 0)
    wrong = groups["new_wrong_53"].get("wrong", 0)
    returned = groups["removed_wrong_26"].get("wrong", 0)
    lines = ["# P251 · P185 tabanı ve bağlama göre model seçimi", "",
             f"P249’da kaybolan 436 doğru kabulün **{loss}** tanesi geri geldi. "
             f"P249’un eklediği 194 doğru kabulün **{kept}** tanesi korundu.",
             f"P249’un 53 yeni uyuşmazlığının **{wrong}** tanesi sürüyor. P249’un geri çektiği "
             f"26 eski uyuşmazlığın **{returned}** tanesi yeniden kabul edildi.", "",
             f"P185’e göre doğru kabul farkı **{now['correct']-old['correct']:+d}**, uyuşmayan kabul farkı "
             f"**{now['wrong']-old['wrong']:+d}**. P249’a göre aynı farklar "
             f"**{now['correct']-pilot['correct']:+d}** ve **{now['wrong']-pilot['wrong']:+d}**.",
             "", "## Tekrar incelenen DEV", "",
             "| Model | Doğru | Doğru / 23.478 | Uyuşmayan | Belirsiz kabul | BPE | Bölünmüş | Kısmi MORPH |",
             "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for name, c in totals.items():
        rate = f"{100*c['correct']/c['words']:.2f}".replace(".", ",")
        lines.append(f"| {name} | {c['correct']} | %{rate} | {c['wrong']} | {c['unknown']} | "
                     f"{c['bpe']} | {c['split']} | {c['partial_morph']} |")
    lines += ["", "Kısmi MORPH, bölünmüş kaynak sözcüklerinin alt kümesidir.", "",
              "| P250’deki değişim | P251 doğru | Uyuşmayan | Belirsiz | BPE |",
              "|---|---:|---:|---:|---:|"]
    for tag, label in (("lost_436","Kaybedilen 436 doğru"), ("gained_194","Eklenen 194 doğru"),
                       ("new_wrong_53","Yeni 53 uyuşmazlık"), ("removed_wrong_26","Geri çekilen 26 uyuşmazlık")):
        lines.append(f"| {label} | " + " | ".join(str(groups[tag].get(k, 0)) for k in
                     ("correct","wrong","unknown","bpe")) + " |")
    t = r["transitions"]["P185"]
    lines += ["", f"P185’in kabul ettiği doğru yollardan {old['correct']-t.get('correct->correct',0)} tanesi kayboldu. "
              f"P185’e göre {sum(new_wrong.values())} yeni uyuşmazlık var. "
              f"Referans yolu {new_wrong.get('present',0)} konumda A1’de mevcut, {new_wrong.get('absent',0)} konumda eksik. "
              f"{new_wrong.get('incomplete',0)} konumda arama tamamlanmadı. A1’de eksik yol seçici hatası sayılmaz.",
              "", "## Önceki paneller", "",
              "| Panel | P250 eşleşmesi | P251 eşleşmesi | Kaybedilen | Geri alınan |",
              "|---|---:|---:|---:|---:|"]
    for tag, label in (("P185","Tamlama ve iyelik vetosu"), ("P241","Geniş zaman çiftleri"),
                       ("P243","Yönelme ve gelir gelmez"), ("P244","Virgül ve bütün cümle ID’leri"),
                       ("P249/target","Geri vokal yap…"), ("P249/control","Diğer kontroller"),
                       ("draft/positive","Kurmaca doğrudan kullanım"), ("draft/negative","Kurmaca yakın kontroller")):
        c = panels[tag]
        lines.append(f"| {label} | {c['p250_match']}/{c['total']} | {c['matched']}/{c['total']} | "
                     f"{c['regressed']} | {c['restored']} |")
    targets = panels["P249/target"]
    conflicts = [x["label"] for x in decisions["replays"] if x.get("noun_emitted") and x["source_pos"] != "NOUN"]
    for x in decisions["replays"]:
        if x["family"] == "draft" and x["group"] == "negative" and not x["p250_match"]:
            for v in x["vokal_outputs"]:
                route = "özel kol" if v["special"] else "P185"
                lines += ["", f"“{x['text']}” kontrolünde vokal için {route} kullanıldı. "
                          f"Çıktı {v['after']['route']} {v['after']['ids']}. "
                          "Kontrolün ölçütü, P249’un vokal kuralının bu bağlamda devreye girmemesidir."]
    lines += ["", f"P244’te tekil hedefin rota ve ID eşleşmesi {panels['P244']['physical']}/16. "
              f"P249’un 16 hedefinde 68886 çıktısı {targets['emitted']}/16. "
              f"Kaynak türüyle uyuşmayan isim kabulü {targets['conflicts']}. " + ", ".join(conflicts),
              "", "## P246 arşivinde geri", "",
              "| Belge grubu | Konum | Bilinen 16 düzeltme dışında fark veya kayıp | Kaybedilen 217299 | Yeni 217299 | Yeni tür farkı | Eksik etiket |",
              "|---|---:|---:|---:|---:|---:|---:|"]
    for key, label in (("training_doc","Tanık belgesi"), ("panel_doc","Panel belgesi"), ("other_doc","Diğer belgeler")):
        c = panels["P246/"+key]
        lines.append(f"| {label} | {c['total']} | {c['unexpected']} | {c['lost_adj']} | {c['new_adj']} | "
                     f"{c['type_conflicts']} | {c['unknown_source']} |")
    lines += ["", "## Kapsam", "",
              f"P250’nin doğrulanmış P185 kayıtları {cache['cached_texts']} metinde "
              f"({cache['cached_words']} DEV sözcüğü) aynen kullanıldı. {cache['live_texts']} metin canlı incelendi. "
              f"Canlı DEV metinlerinde P185’e göre fiziksel değişiklik sayısı {cache['dev_physical']}.",
              "", "Her konumda A3 kararı kendi A2 kapısına gitti. P251 ek eğitim veya eşik değişikliği yapmadı. "
              "Paneller ortak örnekler içerebilir. Arşiv eşleşmesi bağımsız doğruluk ölçümü sağlamaz. "
              "Kapalı TEST kullanılmadı. P21 kararlı sürümü korundu.",
              "", "review.json yeni uyuşmazlıklar ile kayıpları, decisions.json panel karşılaştırmalarını ve "
              "yönlendirilen konumları, paired.jsonl.gz tüm kaynak kararlarını içerir."]
    return "\n".join(lines) + "\n"
