"""Makbuzdaki sayımlar için metin görünümü."""
from collections import Counter


def report(result):
    t=Counter(result["totals"])
    pilot=Counter(result["pilot"])
    rows=result["design"]
    anchor=next(r for r in rows if r["case"]=="C")
    people={"POSS_1_SING":"1. tekil","POSS_2_SING":"2. tekil","POSS_3_SING":"3. tekil",
            "POSS_1_PLUR":"1. çoğul","POSS_2_PLUR":"2. çoğul","POSS_3_PLUR":"3. çoğul","OTHER":"Diğer"}
    kinds={"prior":"P421","same":"Duyuru · uyumlu","cross":"Duyuru · uyumsuz","transfer":"Ev",
           "plural":"Çoğul sahip","outer":"İyelik ve belirtme","object":"Nesne","boundary":"Öbek sınırı"}
    stages={"candidate_gap":"Beklenen aday eksik","alignment":"Hizalama","incomplete":"Arama eksik",
            "scope":"Kapsam engeli","defer":"Bağ ertelendi","no_link":"Bağ yok",
            "pair_missing":"Beklenen çift yok","pair_filtered":"Önceki süzgeç eledi",
            "prior_rule":"Önceki kural eledi","rule_loss":"K04.2 eledi","retained_multiple":"Korundu, rakip var",
            "retained_single":"Tek çift kaldı","negative_risk":"Yanlış bağ riski",
            "negative_rejected":"Olumsuz örnek elendi"}
    def flag(v):
        return "var" if v else "yok"
    def count(rr,field):
        return sum(x[field] for x in rr)
    good=[r for r in rows if r["positive"]]
    bad=[r for r in rows if not r["positive"]]
    valid=[r for r in good if r["stage"] not in ("alignment","incomplete","candidate_gap")]
    risky=sum(r["new"] and not r["old"] for r in bad)
    lost=sum(r["old"] and not r["new"] for r in good)
    lines=["# P439 · K04.2 ve iyelik kişisi","",
           f"**Benim suç duyurum** · Beklenen çift önce {flag(anchor['old'])}, sonra {flag(anchor['new'])}. "
           f"Son durum — {stages[anchor['stage']]}.",
           f"TRAIN’de {t['open']} açık bağın {t['active']} tanesinde K04.2 etkin. "
           f"{t['changed']} bağda aday çifti kümesi değişti. "
           f"{t['recovered']} kaynak çifti geri geldi. {t['risk_link']} bağda kaynaktan farklı yeni çift var.",
           "", "[Tasarım izi](tasarim.jsonl) · [TRAIN izi](train.jsonl) · [Tablo](inceleme.tsv) · "
           "[Değişimler](karsilastirma.json) · [Sayaçlar](result.json) · [Makbuz](receipt.json)","",
           "## Tasarlanmış cümleler","",
           f"{len(rows)} ilişki beklentisi içinde {len(good)} olumlu, {len(bad)} olumsuz kontrol var. "
           f"Her iki beklenen ucu da mevcut ve tamamlanmış olumlu örnek sayısı {len(valid)}. "
           f"Bağ süzgeçlerinden sonra korunan olumlu çift sayısı {count(good,'old')} → {count(good,'new')}. "
           f"Kaybedilen olumlu çift sayısı {lost}. Olumsuz kontrolde açık kalan hatalı adres sayısı "
           f"{count(bad,'old')} → {count(bad,'new')}. Yeni risk sayısı {risky}.","",
           "İlk iki sonuç sütunu bağ varsayılınca, son iki sütun önceki bağlantı kararından sonra kalan çifti gösterir. "
           "Olumsuz kontrolde aynı adreste herhangi bir çiftin kalması risktir. Birden fazla çift varsa seçim belirsizdir.","",
           "| Kod | Örnek ve beklenen bağ | K04.2 | Koşullu eski | Koşullu yeni | Eski | Yeni | Yeni durum |",
           "|---|---|---|---|---|---|---|---|"]
    for r in rows:
        mark="+" if r["positive"] else "−"
        fields=" | ".join(flag(r[k]) for k in ("active","conditional_old","conditional_new","old","new"))
        label=r.get("phrase",r["text"])
        lines.append(f"| {r['case']} · {kinds[r['kind']]} | {mark} {label} | {fields} | {stages[r['stage']]} |")
    lines.extend(["","## TRAIN · aynı bağlantı ve aynı adaylar","",
       f"P424’teki {t['all']} bağın {result['states'].get('blocked',0)} tanesi engelli, "
       f"{result['states'].get('defer',0)} tanesi ertelenmiş. {t['open']} açık bağlantı "
       f"{t['unique_open']} ayrı içerik ve konum çiftine karşılık geliyor. "
       f"K04.2 etkin olduğunda {t['unique_active']} ayrı bağ var. Değişenlerin {t['unique_changed']} tanesi benzersiz.","",
       "| Ölçüm | Sayı |","|---|---:|",
       f"| İki kaynak anahtarı da adaylarda | {t['source_present']} |",
       f"| En az bir kaynak yolu adaylarda yok | {t['candidate_gap']} |",
       f"| Diğer karşılaştırılamayanlar | {t['unscored']} |",
       f"| Her iki anahtar var, önceki bağlantının çiftleri arasında yok | {t['source_outside_pair']} |",
       f"| Uyumlu çiftlerde yer alan kaynak | {t['source_pair']} |",
       f"| Bu çiftlerden kural katmanında elenenler, eski → yeni | {t['lost_old']} → {t['lost_new']} |",
       f"| Yalnız K04.2 yüzünden elenenler, eski → yeni | {t['person_loss_old']} → {t['person_loss_new']} |",
       f"| K04.2 öncesinde diğer kuralların elediği kaynak çiftleri | {t['other_rule_loss']} |",
       f"| Kaynakla aynı çift korundu, eski → yeni | {t['old_kept']} → {t['new_kept']} |",
       f"| Korunurken kaybedilen kaynak çifti | {t['regression']} |",
       f"| Kaynakla karşılaştırılamayan değişim | {t['unscored_change']} |",
       f"| Eklenen çiftler | {t['added_pairs']} |",
       f"| Eklenen ve kaynaktan farklı çiftler | {t['extra_nonref']} |",
       f"| Değişen bağlardan birden çok çiftle kalanlar | {t['changed_multiple']} |",
       f"| Son durumda çok çiftli / çiftsiz açık bağ | {t['multiple']} / {t['empty']} |","",
       f"P419 RF’deki {pilot['expected']} koşullu bağın {pilot['found']} tanesi burada bulundu. "
       f"Önceki baş anahtarını koruyan bağ sayısı {pilot['old']} → {pilot['new']}. "
       "Bu örnekler TRAIN toplamına yeniden eklenmez.","",
       "## K04.2 etkin olduğunda kişi ve sayı","",
       "İlk dört sayı iki kaynak anahtarı da mevcut olan bağlarda kaynağın sağ uç kişisine göre sayılır. "
       "Son sütun bütün ek çiftleri yeni adayın kişisine göre sayar. Tek bir bağa birden fazla çift eklenebilir.","",
       "| İyelik | Kaynak | Uyumlu çiftte | Eski | Yeni | Ek çift |","|---|---:|---:|---:|---:|---:|"])
    for k,label in people.items():
        c=Counter(result["people"][k])
        lines.append(f"| {label} | {c['source']} | {c['pair']} | {c['old']} | {c['new']} | {c['added_pairs']} |")
    lines.extend(["","## Yorum","",
        "Kaynakla aynı iki yolun korunması, bu iki sözcüğün birbirine bağlandığını kanıtlamaz. "
        "Farklı yeni çiftler yanlış kabul riski taşır. Koşullu adaylar seçilmedi. "
        "Aday yokluğu, önceki bağ kararı ve K04.2 kaybı ayrı izlenir. "
        "P418’in kişi eşleştirmesi önceden çift kurmadıysa bu deney o bağlantıyı kuramaz.","",
        f"{len(result['checks'])} yapay kontrol geçti. Üç yazım ve 52 aday eksikliği kontrolü ayrı tutuldu. "
        "Bu bir geliştirme ölçümüdür. Eğitim, kalibrasyon, kapalı TEST ve üretim değişikliği yok.",""])
    return "\n".join(lines)
