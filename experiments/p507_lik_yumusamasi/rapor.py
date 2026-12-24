"""P506 ve P507 sonuçlarını ayrı tutan koşu özeti."""
def report(result):
    a,c,b=(result["scope"][k] for k in ("hedef","kontrol","sinir"))
    t=result["totals"]
    lines=["# P507 · -lık, -lik, -luk ve -lük yumuşaması","",
        f"**Yedi hedefin {a['after']} tanesinde kayıtlı seçimle, {a['other_after']} tanesinde yalnız başka "
        f"bir adayla yapısal eşleşme bulundu.** {7-a['after_any']} hedef açık kaldı.","",
        f"84 kontrolün {c['changed']} tanesinde eşleşen yol kümesi, {c['any_change']} tanesinde "
        "en az bir karşılaştırma görünümü değişti. "
        f"Önceki 52 ana konumda kayıtlı seçimle eşleşme {b['before']}/52 → {b['after']}/52, "
        f"diğer adaylar dahil {b['before_any']}/52 → {b['after_any']}/52.","",
        f"P21’in değişmeyen ham adaylarında tam kaynak yolu {t['raw_exact']}/91. "
        f"{t['visible']}/70 eski seçim korundu. Bu karşılaştırma yapısal uyumu ölçüyor. "
        "Yeni bir seçim yapılmadı.","","## Hedeflerin fiziksel ek kayıtları","",
        "| Adres | Sözcük | P507 | ğ kaydı → k kaydı | Kalan yüzey | Ek alternatif |",
        "|---|---|---|---|---|---:|"]
    for x in result["main"]:
        pair=x["evidence"].replace(" | ",", ") or "—"
        rest=x["rest"].replace(" | ",", ") or "—"
        lines.append(f"| {x['address']} | {x['raw']} | {x['after']} | {pair} | {rest} | {x['added_alts']} |")
    lines+=["","Kimlikler, kayıtlı seçimden hedef görünümüne ulaşan fiziksel sınırı gösterir. "
            "Ek alternatif sütunu, sonuçla uyumlu hâle gelen farklı kanonik adayların sayısıdır. "
            "Sınır bulunamayan veya yalnız başka adayla eşleşen satırların ayrıntısı fiziksel izlerdedir.","",
            "[7 hedef](hedef_7.tsv) · [Ek çiftleri](ek_ciftleri.tsv) · [Fiziksel izler](fiziksel_izler.tsv)","",
            "## Kontrol grupları","",
            "| Önceki grup | Konum | Kayıtlı seçim P506 → P507 | Yalnız başka aday P506 → P507 | Alternatif kümesi değişti | Yeni görünüm |",
            "|---|---:|---:|---:|---:|---:|"]
    for k,title in (("sinir","Kök sınırı"),("uyusmazlik","Ek uyuşmazlığı"),("tur","Tür rakibi"),("bos","Aday yok")):
        n=result["groups"][k]
        lines.append(f"| {title} | {n['n']} | {n['before']} → {n['after']} | {n['other_before']} → {n['other_after']} | {n['alt_changed']} | {n['any_change']} |")
    lines+=["","Kontrol karşılaştırmasında eski bağlantılar korunur. Yeni bir görünüm kaynakla "
            "eşleşmese de değişiklik olarak kaydedilir. Eşleşen alternatiflerin sayısı aynı kalsa bile "
            "kimlikleri karşılaştırılır.",""]
    if result["control_changes"]:
        lines+=["### Yeni görünüm oluşan kontrol adresleri",""]
        for v in result["control_changes"]:
            mark="eşleşen aday kümesi değişti" if v["match_changed"] else "eşleşen aday kümesi aynı"
            lines.append(f"- {v['address']} · {v['raw']} · {v['views_added']} yeni görünüm · {mark}")
    else:
        lines+=["84 kontrolde yeni görünüm oluşmadı."]
    lines+=["","[84 kontrol](kontrol_84.tsv) · [Değişiklikler](degisenler.tsv) · [91 konum](konumlar_91.tsv) · "
            "[Denetim](kontroller.json) · [Sayımlar](result.json) · [Makbuz](receipt.json)","",
            f"{t['pairs']} kayıt çifti, {t['forms']} yazım, {t['documents']} belge ve {len(result['checks'])} yapay sınama. "
            "Önceden seçilmiş iç geliştirme verisi. Sözlük, P21 ve etiketler sabit. Eğitim, kalibrasyon, "
            "ağ ve kapalı TEST kullanımı yok.",""]
    return "\n".join(lines)
