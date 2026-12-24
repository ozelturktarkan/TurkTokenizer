"""Aday eşitliği, kayıtlı yol ve varsayımsal sınır ayrı raporlanır."""
def report(result):
    t=result["totals"]
    g=result["groups"]
    a=g["sinir"]
    b=g["bos"]
    lines=["# P506 · Kök ile türetme sınırı","",
        f"**{a['n']} ana konumda {a['narrow']} dar ve {a['aligned']-a['narrow']} ek geniş eşleşme** bulundu. "
        f"Kayıtlı öneriden farklı bir yolun tek başına eşleşme sağladığı ana konum sayısı {a['other_only']}. "
        f"39 kontrolde kayıtlı öneri üzerinden oluşan eşleşme sayısı {t['guards']}.","",
        f"P21’in ham adayları {t['exact']}/91 konumda kaynak anahtarını içeriyor. "
        f"{t['before']} eski seçimin {t['preserved']} tanesi yeniden göründü. "
        "Türetme sınırını değiştirerek kurulan karşılaştırmalar, P21 tam yol sayısına eklenmedi.",""]
    if t["valid"]!=91:
        lines+=[f"**Uyarı.** {91-t['valid']} konumda mevcut adaylar ile kayıtlı P21 sayısı, önceki seçim, "
                "arama bütünlüğü veya kaynak yokluğu uyuşmadı. Bu konumlar sınır eşleşmelerinin dışında tutuldu.",""]
    if t["guards"]:
        lines+=["**Kontrol uyarısı.** Eşleşen kontrolleri gözden geçir. Aynı ek dizisi anlamı tek başına belirleyemez.",""]
    lines+=["## Dört grubun karşılaştırması","",
        "| Grup | Konum | Kıyaslanabilir | Dar | Dar + geniş | Yalnız başka aday |",
        "|---|---:|---:|---:|---:|---:|"]
    for k,title in (("sinir","Kök sınırı"),("uyusmazlik","Ek uyuşmazlığı"),("tur","Tür rakibi"),("bos","Aday yok")):
        n=g[k]
        lines.append(f"| {title} | {n['n']} | {n['valid']} | {n['narrow']} | {n['aligned']} | {n['other_only']} |")
    lines+=["","Dar sütunu ad ve sıfat türetmelerini kapsıyor. Geniş inceleme fiilimsileri ve sıfır dönüşümü de içeriyor. "
        "Her ikisinde de kalan eklerin tamamı ve son tür korunuyor. Yalnız başka aday sütunu önceki seçimin "
        "eşleşmediği konumları sayıyor. Bunların hiçbiri otomatik eşdeğerlik veya doğruluk kararı değildir.","",
        f"Ana grupta kayıtlı öneriden birden çok karşılaştırma yolu çıkan konum sayısı {a['competing']}. "
        "Özel ad işareti taşıyan maddeler dar ve geniş sayımlara eklenmedi.","",
        "[52 sınır](sinir_52.tsv) · [Tüm sınır denemeleri](adaylar.tsv) · [91 konum](konumlar_91.tsv)","",
        "### Ana grupta eski öneriyle eşleşmeyenler",""]
    if not result["boundary"]:
        lines.append("Bu grupta açık konum kalmadı. Anlam eşdeğerliği ayrıca incelenmeli.")
    for row in result["boundary"]:
        lines.append(f"- {row['address']} · {row['raw']} · {row['reason']} · {row['difference']}")
    lines+=["","## Altı uyuşmazlık ve 12 tür rakibi","",
        "| Konum | Yazım | İlk fark | Kayıtlı yol | Yalnız başka aday | Bağlam işareti |",
        "|---|---|---|---|---|---|"]
    for r in result["focus"]:
        alt=("evet" if r["other_only"] else "hayır") if r["valid"] else "belirsiz"
        cues=r["cues"].replace(" | ",", ") or "—"
        lines.append(f"| {r['address']} | {r['raw']} | {r['difference']} | {r['reason']} | {alt} | {cues} |")
    lines+=["",f"Tür grubunda sınırlı isim taslağı {g['tur']['nominal']}/12 kaynak dizisini içerdi. "
        "Bu düzeyde örtüşme, örneğin emir okumasını veya özel adı elemek için yeterli değildir.","",
        "Aynı yazım ve sağ komşuya rağmen kaynak anahtarları farklı olan konumlar ayrıca izlendi. "
        +(", ".join(r["address"]+" ("+r["raw"]+")" for r in result["conflicts"]) or "Bu grupta kayıt yok.") ,
        "","[6 uyuşmazlık](uyusmazlik_6.tsv) · [12 tür rakibi](tur_12.tsv) · [Kontroller](kontroller.json)","",
        "## Adayı bulunmayan 21 konum","",
        "| Kök | Konum | Kaynak taslakta | Tek ve uyumlu | Birden çok taslak | Yazımla aynı kök | Yazımla tam yol |",
        "|---|---:|---:|---:|---:|---:|---:|"]
    for word,v in result["empty"].items():
        lines.append(f"| {word} | {v['n']} | {v['nominal']} | {v['sole']} | {v['ambiguous']} | {v['spelling_root']} | {v['spelling_exact']} |")
    lines+=["",f"İsim taslağında {b['nominal']}/21 kaynak yolu yer aldı. "
        f"Yazım denemelerinde aynı kök, aynı ekler ve aynı son tür {b['spelling_events']}/21, "
        f"kök türü dahil tam yol {b['spelling_exact']}/21. Eksik yazım araması olan konum sayısı {b['spelling_incomplete']}. "
        "Bunlar yapay karşılaştırmalardır. Metne veya sözlüğe aktarılmadı.","",
        "[21 boş konum](bos_21.tsv) · [Sayımlar](result.json) · [Makbuz](receipt.json)","",
        f"{len(result['checks'])} yapay sınama, {t['forms']} ham yazım ve {t['docs']} belge. "
        "Seçilmiş iç geliştirme verisinde ajan taslağı. Ağ, eğitim, kalibrasyon, üretim değişikliği ve kapalı TEST kullanımı yok.",""]
    return "\n".join(lines)
