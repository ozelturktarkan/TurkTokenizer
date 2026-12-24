from experiments.p253_cok_context.report import LABELS

REASONS = {"weak_train":"TRAIN desteği yetersiz", "unstable":"Fark tutarlı değil",
           "protect_calib":"Doğru CALIB kabulü korunuyor", "weak_calib":"CALIB belge desteği yetersiz",
           "veto":"BPE’ye dön"}


def label(k):
    family,pos = k.split("/")
    return LABELS[family]+" · "+pos


def render(r):
    counts, groups, a1, cache = r["counts"],r["cohorts"],r["new_wrong_a1"],r["cache"]
    d, train, cal, extra = r["delta"],r["train"],r["calibration"],r["contrast"]
    decision = ("Etkin bir geri çekme kuralı oluşmadı. P254 kararları korunuyor."
                if not any(r["veto"].values()) else
                "BPE’ye döndüren bağlamlar — "+", ".join(label(k) for k,v in cal["decisions"].items()
                                                           if v["reason"]=="veto")+".")
    lines = ["# P255 · Sağ komşunun seçilen türü ve “çok” zarfı","",
             f"P251’e göre **{d['retained_correct']} ek doğru kabul** ve **{d['retained_wrong']} ek uyuşmazlık** var. "
             f"P254’teki 3 uyuşmazlığın **{d['prevented_wrong']}** tanesi önlendi. "
             f"41 doğru kazanımın **{d['withdrawn_correct']}** tanesi BPE’ye döndü.","",decision,
             "", "## TRAIN ve ortak CALIB desteği", "",
             f"P254’ün belge dışında üretilen puanlarından eşiği geçen {train['all']['rows']} TRAIN konumu incelendi. "
             f"Bunların {train['all']['correct']} tanesi zarf, {train['all']['wrong']} tanesi zarf dışı. "
             f"İki kolun hedef sözcükteki ortak öneri koşulunu {r['train_shared_pair']['rows']} konum karşılıyor. "
             "TRAIN sayıları güven sinyali için kullanılır. A3 modelleri bu belgeleri daha önce görmüş olabilir.",
             "", "Sağ komşu için iki A3’ün seçtiği son tür karşılaştırılır. Komşunun kabul edilmesi gerekmez. "
             "Türler farklıysa veya kanıt eksikse P254 kararı korunur.",
             "", "| Bağlam ve sağ tür | TRAIN zarf | TRAIN zarf dışı | Zarf dışı belge | Belge ağırlıklı fark | Korunan ortak CALIB | Karar |",
             "|---|---:|---:|---:|---:|---:|---|"]
    for k,v in sorted(cal["decisions"].items()):
        s = v["train"]
        effect = "—" if v["gap"] is None else f"{100*v['gap']:+.2f}".replace(".",",")
        lines.append(f"| {label(k)} | {s['correct']} | {s['wrong']} | {s['wrong_docs']} | {effect} | "
                     f"{v['protected']['rows']} | {REASONS[v['reason']]} |")
    lines += ["", "Fark, sağdaki türün zarf dışı örneklerdeki belge ortalamasından zarf örneklerindeki ortalaması "
              "çıkarılarak yüzde puan cinsinden hesaplanır. Her seferinde bir TRAIN grubu çıkarılınca da pozitif kalmalıdır.",
              "", f"Ortak 72 CALIB konumunda P254’ün açtığı {cal['summary']['all']['rows']} öneri "
              f"{cal['summary']['all']['docs']} belgeye yayılıyor. Bu grupta geri çekilen doğru sayısı "
              f"{cal['summary']['affected']['correct']}. Bu koruma geri çekme kararının seçiminde kullanıldı.",
              "", "## Ayrı 82 CALIB konumu", "",
              "Karar sabitlendikten sonra P254 puan eşiğini geçen 22 konum incelendi. "
              "Bunlar yalnız puan karşılaştırmasıdır. Gerçek kabul ve DEV toplamlarına eklenmez.",
              "", "| Referans | P254 eşiğini geçen | P255 sonrası kalan |",
              "|---|---:|---:|"]
    for role in ("ADV","DET","ADJ","PROPN"):
        lines.append(f"| {role} | {extra['p254_roles'].get(role,0)} | {extra['p255_roles'].get(role,0)} |")
    lines += ["", "## Tekrar incelenen DEV", "",
              f"64 kaynak konumu {r['distinct']['inspected']} farklı metin ve konum çiftine karşılık geliyor. "
              f"Tekilleştirmeden sonra {r['distinct']['opened']} ek kabul var.",
              "", "| Kaynak türü | Öneri | P254 zarf kabulü | P255 zarf kabulü | BPE’ye dönen |",
              "|---|---:|---:|---:|---:|"]
    for role,c in sorted(r["roles"].items()):
        lines.append(f"| {role} | {c['total']} | {c['p254']} | {c['opened']} | {c['p254']-c['opened']} |")
    lines += ["", "| Bağlam | Korunan doğru | BPE’ye dönen doğru | Kalan uyuşmazlık | Önlenen uyuşmazlık |",
              "|---|---:|---:|---:|---:|"]
    for k,c in r["families"].items():
        lines.append(f"| {LABELS[k]} | {c.get('retained_correct',0)} | {c.get('withdrawn_correct',0)} | "
                     f"{c.get('retained_wrong',0)} | {c.get('prevented_wrong',0)} |")
    lines += ["", "| P254 ek kabulünde sağdaki tür | Korunan doğru | Geri çekilen doğru | Kalan uyuşmazlık | Önlenen uyuşmazlık |",
              "|---|---:|---:|---:|---:|"]
    for pos,c in sorted(r["neighbors"].items()):
        lines.append(f"| {pos} | {c.get('retained_correct',0)} | {c.get('withdrawn_correct',0)} | "
                     f"{c.get('retained_wrong',0)} | {c.get('prevented_wrong',0)} |")
    lines += ["", "| Kol | Doğru | Uyuşmayan | Belirsiz kabul | BPE | Bölünmüş | Kısmi MORPH |",
              "|---|---:|---:|---:|---:|---:|---:|"]
    for name,c in counts.items():
        lines.append(f"| {name} | {c['correct']} | {c['wrong']} | {c['unknown']} | {c['bpe']} | "
                     f"{c['split']} | {c['partial_morph']} |")
    lines += ["", "Kısmi MORPH, bölünmüş kaynak sözcüklerinin alt kümesidir.", "",
              "| P185 → P249 | Kapıya ulaşan | P255 doğru | Uyuşmayan | Belirsiz | BPE |",
              "|---|---:|---:|---:|---:|---:|"]
    for key, cohort_label in (("gained_194","194 yeni doğru"), ("new_wrong_53","53 yeni uyuşmazlık"),
                              ("lost_436","436 kayıp doğru"), ("removed_wrong_26","26 geri çekilen uyuşmazlık")):
        lines.append(f"| {cohort_label} | {r['tested'][key]} | " + " | ".join(
            str(groups[key].get(k,0)) for k in ("correct","wrong","unknown","bpe")) + " |")
    lines += ["", f"Yeni uyuşmazlıklarda doğru yol {a1.get('present',0)} kez A1’de var, "
              f"{a1.get('absent',0)} kez eksik. {a1.get('incomplete',0)} konumda arama tamamlanmadı. "
              "Eksik yol seçici hatası sayılmaz.",
              f"Toplam {cache.get('live_texts',0)} metin yeniden işlendi. "
              f"Değişemeyeceği doğrulanan {cache.get('cached_texts',0)} metin P254 arşivinden alındı.",
              "", "## 539 tarihsel kontrol", "",
              "| Panel | P251 | P255 | Kayıp | Geri dönen |",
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
              f"P254’e göre {cache.get('panel_changed_vs_p254',0)} hedef çıktısı değişti, "
              f"{cache.get('panel_regressed_vs_p254',0)} kontrol eşleşmesi kayboldu.",
              f"Kontrol metinlerinde P251’e göre {cache.get('checks_physical',0)} ek fiziksel kabul var. "
              "Tüm denemeler decisions.json içinde, kaynak örnekleri review.json içinde kayıtlı.",
              "", "P21, A1, A3 ve üretim seçimi korunmuştur. CALIB daha önce kullanılmıştır. "
              "DEV geliştirme ve regresyon verisidir. Taslaklar bağımsız insan incelemesi sayılmaz. Kapalı TEST açılmadı.", ""]
    return "\n".join(lines)
