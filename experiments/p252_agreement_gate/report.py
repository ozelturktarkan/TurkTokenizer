def render(r):
    counts, groups, opened, a1 = r["counts"], r["cohorts"], r["opened"], r["new_wrong_a1"]
    old, now = counts["P251"], counts["P252"]
    summary, train, cache = r["selection"], r["train"], r["cache"]
    explanation = {
        "fit_missing_class":"CALIB öğrenme bölümünde iki sınıf birden yok. Kapı kapalı.",
        "no_threshold_examples":"Eşik bölümünde uygun örnek yok. Kapı kapalı.",
        "unsafe_top_group":"En yüksek puan grubunda uyuşmazlık veya belirsizlik var. Kapı kapalı.",
        "verified_prefix":"Eşik, ilk uyuşmazlık veya belirsizlik öncesindeki son tam puan grubundan alındı."
    }[summary["reason"]]
    lines = ["# P252 · Aynı yolu seçen iki model için A2 deneyi", "",
             f"P249’un eklediği 194 doğru kabulden **{groups['gained_194'].get('correct',0)}** tanesi geri geldi. "
             f"53 yeni uyuşmazlıktan **{groups['new_wrong_53'].get('wrong',0)}** tanesi yeniden açıldı.",
             f"P251’e göre doğru kabul farkı **{now['correct']-old['correct']:+d}**, "
             f"uyuşmayan kabul farkı **{now['wrong']-old['wrong']:+d}**. "
             f"Yeni belirsiz kabul sayısı {opened.get('unknown',0)}. "
             f"Fiziksel çıktısı değişen bölünmüş sözcük sayısı {opened.get('split',0)}.", "",
             "## Öğrenme ve eşik", "",
             f"P21 iç TRAIN kaydında {train['documents']} belgeden {train['rows']} öneri kullanıldı. "
             f"Örtüşme nedeniyle {train['excluded']} uygun kayıt çıkarıldı. "
             "Ortak yola özgü ikinci model yalnız CALIB öğrenme bölümündeki doğrulanabilir örneklerle eğitildi.", "",
             "| CALIB | Aday | Doğru | Uyuşmayan | Belirsiz | Açılan | Açılan belge |",
             "|---|---:|---:|---:|---:|---:|---:|"]
    for name, key in (("Öğrenme · 24 belge","fit"), ("Eşik · 17 belge","threshold")):
        s = summary["stats"][key]
        v = s["counts"]
        lines.append(f"| {name} | {s['total']} | {v.get('correct',0)} | {v.get('wrong',0)} | "
                     f"{v.get('unknown',0)} | {s['opened']} | {s['opened_documents']} |")
    lines += ["", explanation, f"Kaydedilen eşik {r['threshold'] if r['threshold'] is not None else 'yok'}. "
              "CALIB’de hatasız kalan grubun DEV’de aynı başarıyı göstermesi garanti edilemez.",
              "", "## Tekrar incelenen DEV", "",
              "| Kol | Doğru | Uyuşmayan | Belirsiz kabul | BPE | Bölünmüş | Kısmi MORPH |",
              "|---|---:|---:|---:|---:|---:|---:|"]
    for name,c in counts.items():
        lines.append(f"| {name} | {c['correct']} | {c['wrong']} | {c['unknown']} | {c['bpe']} | "
                     f"{c['split']} | {c['partial_morph']} |")
    lines += ["", "Kısmi MORPH, bölünmüş kaynak sözcüklerinin alt kümesidir.", "",
              "| P185 → P249 | Kapıya ulaşan | P252 doğru | Uyuşmayan | Belirsiz | BPE |",
              "|---|---:|---:|---:|---:|---:|"]
    for key,label in (("gained_194","194 yeni doğru"), ("new_wrong_53","53 yeni uyuşmazlık"),
                      ("lost_436","436 kayıp doğru"), ("removed_wrong_26","26 geri çekilen uyuşmazlık")):
        lines.append(f"| {label} | {r['tested'][key]} | " + " | ".join(
            str(groups[key].get(k,0)) for k in ("correct","wrong","unknown","bpe")) + " |")
    lines += ["", f"Yeni uyuşmazlıklarda doğru yol {a1.get('present',0)} kez A1’de var, "
              f"{a1.get('absent',0)} kez eksik. {a1.get('incomplete',0)} konumda arama tamamlanmadı. "
              "Eksik yol seçici hatası sayılmaz.",
              f"Toplam {cache.get('live_texts',0)} metin yeniden işlendi. "
              f"Değişemeyeceği doğrulanan {cache.get('cached_texts',0)} metin P251’den alındı.",
              "", "## 539 tarihsel kontrol", "",
              "| Panel | P251 | P252 | Kayıp | Geri dönen |",
              "|---|---:|---:|---:|---:|"]
    for key,m in sorted(r["panels"].items()):
        lines.append(f"| {key} | {m['p251_match']}/{m['total']} | {m['matched']}/{m['total']} | "
                     f"{m['regressed']} | {m['restored']} |")
    comma, p, q = (r["panels"][k] for k in ("P244","P246","P249/target"))
    lines += ["", f"P244’te hedef rota ve ID eşleşmesi {comma['physical']}/16, "
              f"bütün cümle ID eşleşmesi {comma['full_sentence']}/16.",
              f"P246’da önceki düzeltmeler hesaba katıldığında beklenmeyen değişiklik sayısı {p['unexpected']}. "
              f"P249’da 16 hedefin {q['emitted']} tanesinde isim ID’si çıktı. "
              f"Bunların {q['conflicts']} tanesi kaynak türüyle çelişiyor.",
              f"Kontrol metinlerinde P251’e göre {cache.get('checks_physical',0)} ek fiziksel kabul var. "
              "Tüm denemeler decisions.json içinde, kaynak örnekleri review.json içinde kayıtlı.",
              "", "P21, A1, A3 ve üretim seçimi korunmuştur. CALIB daha önce kullanılmıştır. "
              "DEV geliştirme ve regresyon verisidir. Taslaklar bağımsız insan incelemesi sayılmaz. Kapalı TEST açılmadı.", ""]
    return "\n".join(lines)
