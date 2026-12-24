from experiments.p253_cok_context.report import LABELS


def show(value):
    return "kapalı" if value is None else f"{value:.6f}".replace(".",",")


def render(r):
    counts, groups, a1, cache = r["counts"],r["cohorts"],r["new_wrong_a1"],r["cache"]
    delta, cal, extra = r["delta"],r["calibration"],r["contrast"]
    lines = ["# P254 · “çok” zarfı için belge bazında çapraz doğrulama", "",
             f"P251’e göre **{delta['retained_correct']} ek doğru kabul** ve "
             f"**{delta['retained_wrong']} ek uyuşmazlık** var. "
             f"P253’ün 9 yeni uyuşmazlığından **{delta['prevented_wrong']}** tanesi önlendi. "
             f"53 doğru kazanımdan **{delta['withdrawn_correct']}** tanesi BPE’ye döndü.",
             "", "## TRAIN belgeleri", "",
             f"{r['train']['docs']} belgedeki {r['train']['rows']} konum beş gruba ayrıldı. "
             "Aynı belge veya bağlam imzası iki gruba dağılmadı. Her konumun puanını diğer dört gruptan öğrenen model üretti.",
             "", "| Dışarıda tutulan grup | Belge | Zarf | Zarf dışı |",
             "|---|---:|---:|---:|"]
    for i,s in enumerate(r["folds"],1):
        lines.append(f"| {i} | {s['docs']} | {s['counts'].get('correct',0)} | {s['counts'].get('wrong',0)} |")
    lines += ["", "Tabloda doğru zarf ve zarf dışı konumlardaki ortanca puanlar gösterilir. "
              "Sağda isim adayı bulunması, sağ komşunun olası çözümlemeleri arasında isim veya özel isim bulunmasıdır.",
              "", "| Bağlam | Zarf sayısı | Ortanca | Zarf dışı sayı | Ortanca | P253 eşiği | P254 eşiği |",
              "|---|---:|---:|---:|---:|---:|---:|"]
    for k,g in cal["groups"].items():
        a,b = g["classes"]["correct"],g["classes"]["wrong"]
        lines.append(f"| {LABELS[k]} | {a['rows']} | {show(a['median'])} | {b['rows']} | {show(b['median'])} | "
                     f"{show(g['floor'])} | {show(g['threshold'])} |")
    why = {"p253_closed":"P253’te kapalıydı",
           "single_class_or_document":"iki sınıfta yeterli belge yok",
           "no_supported_gain":"belge desteğini koruyan ve sınıfları ayıran bir eşik bulunamadı"}
    for k,g in cal["groups"].items():
        if g["reason"] in why:
            lines += ["", f"{LABELS[k]} grubunun kapalı kalma gerekçesi — {why[g['reason']]}."]
    lines += ["", "### TRAIN’de dışarıda tutulan kayıtlara uygulanan eşikler", "",
              "| Bağlam | P253 zarf | P254 zarf | P253 zarf dışı | P254 zarf dışı |",
              "|---|---:|---:|---:|---:|"]
    for k,g in cal["groups"].items():
        b,a = g["before"]["counts"],g["after"]["counts"]
        lines.append(f"| {LABELS[k]} | {b.get('correct',0)} | {a.get('correct',0)} | {b.get('wrong',0)} | {a.get('wrong',0)} |")
    lines += ["", "Her sınıfta belge başına geçiş oranlarının ortalaması alındı. "
              "Zarf geçiş oranı ile zarf dışı geçiş oranı arasındaki farkı en yüksek yapan destekli eşik seçildi. "
              "Eşitlikte yüksek eşik tercih edildi. TRAIN puanları eşik seçimine katıldığı için bu tablo geliştirme amaçlıdır.",
              "", "## CALIB · 72 ortak zarf önerisi", "",
              f"P253’te {cal['before']['docs']} belgeden {cal['before']['rows']} öneri, "
              f"P254’te {cal['after']['docs']} belgeden {cal['after']['rows']} öneri kabul edildi. "
              "İki CALIB bölümünün her birinde en az iki belge ve iki ayrı bağlam desteği korunur. "
              "P253’te kapalı olan gruplar kapalı kaldı.",
              "", "## CALIB · 82 ayrı karşılaştırma konumu", "",
              "Bu konumlar ortak zarf önerilerinin dışında. Tabloda yalnızca sabit eşikleri geçen puanlar gösterilir. "
              "Bu sayılar gerçek kabul veya kapsam hesabına eklenmez.",
              "", "| Kaynak türü | Toplam | Puanlanabilir | P253 eşiğini geçen | P254 eşiğini geçen |",
              "|---|---:|---:|---:|---:|"]
    for role,c in sorted(extra["roles"].items()):
        lines.append(f"| {role} | {c['total']} | {c['scored']} | {c['p253']} | {c['p254']} |")
    lines += ["", "## Tekrar incelenen DEV", "",
              f"64 kaynak konumu {r['distinct']['inspected']} farklı metin ve konum çiftine karşılık geliyor. "
              f"Tekilleştirmeden sonra {r['distinct']['opened']} ek kabul var.",
              "", "| Kaynak türü | Öneri | P253 zarf kabulü | P254 zarf kabulü | BPE’ye dönen |",
              "|---|---:|---:|---:|---:|"]
    for role,c in sorted(r["roles"].items()):
        lines.append(f"| {role} | {c['total']} | {c['p253']} | {c['opened']} | {c['p253']-c['opened']} |")
    lines += ["", "| Bağlam | Korunan doğru | BPE’ye dönen doğru | Kalan uyuşmazlık | Önlenen uyuşmazlık |",
              "|---|---:|---:|---:|---:|"]
    for k,c in r["families"].items():
        lines.append(f"| {LABELS[k]} | {c.get('retained_correct',0)} | {c.get('withdrawn_correct',0)} | "
                     f"{c.get('retained_wrong',0)} | {c.get('prevented_wrong',0)} |")
    lines += ["", "| Kol | Doğru | Uyuşmayan | Belirsiz kabul | BPE | Bölünmüş | Kısmi MORPH |",
              "|---|---:|---:|---:|---:|---:|---:|"]
    for name,c in counts.items():
        lines.append(f"| {name} | {c['correct']} | {c['wrong']} | {c['unknown']} | {c['bpe']} | "
                     f"{c['split']} | {c['partial_morph']} |")
    lines += ["", "Kısmi MORPH, bölünmüş kaynak sözcüklerinin alt kümesidir.", "",
              "| P185 → P249 | Kapıya ulaşan | P254 doğru | Uyuşmayan | Belirsiz | BPE |",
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
              "| Panel | P251 | P254 | Kayıp | Geri dönen |",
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
              f"P253’e göre {cache.get('panel_changed_vs_p253',0)} hedef çıktısı değişti, "
              f"{cache.get('panel_regressed_vs_p253',0)} kontrol eşleşmesi kayboldu.",
              f"Kontrol metinlerinde P251’e göre {cache.get('checks_physical',0)} ek fiziksel kabul var. "
              "Tüm denemeler decisions.json içinde, kaynak örnekleri review.json içinde kayıtlı.",
              "", "P21, A1, A3 ve üretim seçimi korunmuştur. CALIB daha önce kullanılmıştır. "
              "DEV geliştirme ve regresyon verisidir. Taslaklar bağımsız insan incelemesi sayılmaz. Kapalı TEST açılmadı.", ""]
    return "\n".join(lines)
