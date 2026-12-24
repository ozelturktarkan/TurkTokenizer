LABELS = {"other_nominal":"Diğer sol · isim adayı var",
          "other_non_nominal":"Diğer sol · isim adayı yok",
          "en_nominal":"en çok · isim adayı var",
          "en_non_nominal":"en çok · isim adayı yok",
          "incomplete":"Sağ komşu yok veya analiz eksik"}
REASONS = {"train_support":"TRAIN desteği yetersiz", "no_scores":"Puan yok",
           "unsafe_top":"En üst grupta uyuşmazlık veya belirsizlik",
           "calib_support":"CALIB desteği yetersiz", "enabled":"Açık"}


def render(r):
    counts = dict(r["counts"])
    counts["P252"] = r["p252_counts"]
    counts["P253"] = counts.pop("P253")
    groups, opened, a1 = r["cohorts"],r["opened"],r["new_wrong_a1"]
    train, cache, cal = r["train"], r["cache"], r["calibration"]
    good, bad = opened.get("correct",0), opened.get("wrong",0)
    lines = ["# P253 · “çok” zarfı için bağlam kanıtı", "",
             f"Ortak zarf önerilerindeki 54 doğru konumdan **{good}** tanesi kabul edildi. "
             f"10 uyuşmazlıktan **{bad}** tanesi açıldı. P251’e göre yeni belirsiz kabul "
             f"sayısı {opened.get('unknown',0)}, fiziksel çıktısı değişen bölünmüş sözcük sayısı {opened.get('split',0)}.",
             f"64 kaynak konumu içinde aynı metindeki tekrarlı konum da sayılır. "
             f"DEV metinlerinde {cache.get('dev_trials',0)} farklı konum incelendi.",
             "", "## TRAIN ve CALIB", "",
             f"Model {train['docs']} TRAIN belgesinden {train['rows']} konumla eğitildi. "
             f"Zarf sayısı {train['counts'].get('correct',0)}, diğer yol sayısı {train['counts'].get('wrong',0)}. "
             "Her belgenin toplam ağırlığı eşit.",
             f"CALIB’de {cal['all']['docs']} belgede {cal['all']['rows']} ortak zarf önerisi var. "
             f"{cal['opened']['docs']} belgeden {cal['opened']['rows']} öneri eşikleri geçti.",
             "", "| Kaynak türü | TRAIN | CALIB |",
             "|---|---:|---:|"]
    for role in sorted(set(train["roles"]) | set(cal["all"]["roles"])):
        lines.append(f"| {role} | {train['roles'].get(role,0)} | {cal['all']['roles'].get(role,0)} |")
    lines += [
             "", "İsim adayı sağdaki sözcüğün olası isim ve özel isim yollarını kapsar. "
             "Her sütundaki ilk sayı öneri, ikinci sayı belge sayısıdır.",
             "", "| Bağlam | TRAIN zarf | CALIB öğrenme | CALIB eşik | Karar |",
             "|---|---:|---:|---:|---|"]
    for key,g in cal["groups"].items():
        rule = g["rule"]
        why = REASONS[rule["reason"]]
        if rule["threshold"] is not None:
            why += f" · {rule['threshold']:.6f}"
        support = " | ".join(f"{g[k]['rows']} / {g[k]['docs']}" for k in ("train_adv","fit","threshold"))
        lines.append(f"| {LABELS[key]} | {support} | {why} |")
    lines += ["", "### Tek belge çıkarıldığında eşik veya açılma durumu değişen gruplar", ""]
    affected = [f"- {LABELS[k]} · {', '.join(v)}" for k,v in r["influence"].items() if v]
    lines += affected or ["Tek belge çıkarıldığında değişen eşik yok."]
    lines += ["", "Belge çıkarma hesabı yalnız duyarlılık ölçümüdür. Tüm CALIB belgeleri asıl karara dahildir. "
              "Yetersiz destek durumunda P251’in BPE kararı korunur. Sağ komşusu eksik veya analizi tamamlanmamış konumlar açılmaz.",
              "", "## Tekrar incelenen DEV", "",
              "| Kaynak türü | Ortak zarf önerisi | Zarf kabulü | BPE |",
              "|---|---:|---:|---:|"]
    for role,c in sorted(r["roles"].items()):
        lines.append(f"| {role} | {c['total']} | {c['opened']} | {c['total']-c['opened']} |")
    lines += [
              "| Bağlam | Doğru aday | Uyuşmayan aday | Açılan doğru | Açılan uyuşmazlık |",
              "|---|---:|---:|---:|---:|"]
    for k,c in r["families"].items():
        lines.append(f"| {LABELS[k]} | {c.get('correct',0)} | {c.get('wrong',0)} | "
                     f"{c.get('opened_correct',0)} | {c.get('opened_wrong',0)} |")
    lines += ["", "| Kol | Doğru | Uyuşmayan | Belirsiz kabul | BPE | Bölünmüş | Kısmi MORPH |",
              "|---|---:|---:|---:|---:|---:|---:|"]
    for name,c in counts.items():
        lines.append(f"| {name} | {c['correct']} | {c['wrong']} | {c['unknown']} | {c['bpe']} | "
                     f"{c['split']} | {c['partial_morph']} |")
    lines += ["", "Kısmi MORPH, bölünmüş kaynak sözcüklerinin alt kümesidir.", "",
              "| P185 → P249 | Kapıya ulaşan | P253 doğru | Uyuşmayan | Belirsiz | BPE |",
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
              "| Panel | P251 | P253 | Kayıp | Geri dönen |",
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
