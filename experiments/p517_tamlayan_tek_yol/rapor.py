"""Aynı adreste sağ kişi ve sol tam yol ayrı okunur."""
from .hazirla import table,require


def report(summary,out):
    t=summary["totals"]
    m=summary["metrics"]
    g=summary["groups"]
    main=m["main"]["signal"]
    raw=m["main"]["raw_hint"]
    lines=["# P517 · Tamlayanın kökü, türü ve ilgi eki","",
           f"1.059 konumda {main['decided']} yeni kişi önerisi ve {main['deferred']} erteleme var. "
           f"Önerilerin {main['agreement']} tanesi sağdaki kaynak kişiyle, {main['both']} tanesi hem "
           f"soldaki tam kaynak yoluyla hem sağdaki kişiyle uyuştu. Ters yön sayısı {main['reverse']}.","",
           f"İkinci tekil etiketli dört konumun {main['second_lost']} tanesinde üçüncü tekil önerildi. "
           f"Önceki 1.786 uyumun {t['kept']} tanesi korundu. "
           f"169 dış kontrolde {t['new_outside']} yeni işaret var. Bunlar ana paydanın dışında.","",
           "## Aynı adreslerde karşılaştırma","",
           "| Grup | Yöntem | Öneri | Erteleme | Sağ uyum | Ters yön | Sabit 3. tekil uyumu | Sol tam yol | İkisi de |",
           "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for k,title in (("main","1.059 ana"),("clean","995 süzülmüş"),("reverse","Sekiz eski ters işaret")):
        for col,name in (("raw_hint","P516 ham"),("signal","P517"),("narrow","P517 dar hedef")):
            x=m[k][col]
            require(x["decided"]==x["agreement"]+x["reverse"] and x["decided"]+x["deferred"]==x["n"],k)
            lines.append(f"| {title} | {name} | {x['decided']} | {x['deferred']} | {x['agreement']} | "
                         f"{x['reverse']} | {x['constant_third']} | {x['owner_exact']} | {x['both']} |")
    lines.extend(["","Sabit üçüncü tekil sütunu her satırda aynı öneri adreslerini kullanır. "
        "P517’nin yeni işareti yalnız üçüncü tekil olabilir. Bu nedenle kazancı, varsa, hangi konumlarda "
        "çekimser kaldığında aranmalıdır. Sol tam yol, kaynak tamlayan anahtarının ilgi taşıyan adaylar arasında "
        "bulunduğunu gösterir. Birden çok iç kişi adayı kalabilir. Sağ uyum yalnız iyelik kişisini ölçer.","",
        f"P516’nın {raw['reverse']} ham ters işareti eski seçimlere uygulanmamıştı. P517 bunlardan "
        f"{m['reverse']['signal']['deferred']} tanesini öneri dışında bıraktı. "
        f"Kayıtlı doğru seçimlerle ana gruptaki yeni kişi çatışması {main['matched_risk']}.","",
        "## Sol adayların ayrımı","","| Tamlayandaki durum | Ana | Dış |","|---|---:|---:|"])
    for label in sorted(set(g["main"]["reasons"])|set(g["outside"]["reasons"])):
        lines.append(f"| {label} | {g['main']['reasons'].get(label,0)} | {g['outside']['reasons'].get(label,0)} |")
    lines.extend(["","## Önceki sekiz ters işaret","",
                  "| Bağlam | Tamlayan | Yol denetimi | Kaynakla karşılaştırma | P517 |","|---|---|---|---|---|"])
    for r in table(out/"eski_ters_8.tsv"):
        context=r["context"].replace("|","&#124;")
        who="3. tekil" if r["signal"] else "ertelendi"
        lines.append(f"| {context} | {r['owner']} | {r['reason']} | {r['owner_check']} | {who} |")
    last=m["paired"]["person"]
    lines.extend(["","## Koruma ve kayıtlar","",
        f"16.869 çiftte birleşik sonuç {last['agreement']} uyum, {last['reverse']} uyuşmazlık ve "
        f"{last['deferred']} erteleme. P516’nın dolu kararları tasarım gereği korundu. "
        f"Daha önce kaynakla eşleşen 1.805 seçimden {t['new_on_matches']} tanesinde yeni işaret oluştu. "
        "Hiçbir fiziksel seçim değiştirilmedi.","",
        "- [1.059 ana](ana_1059.tsv), [169 dış kontrol](dis_169.tsv) ve [sekiz ters işaret](eski_ters_8.tsv)",
        "- [1.786 koruma](koruma_1786.tsv) ve [yeni öneriler](yeni_oneriler.tsv)",
        "- [Denetimler](kontroller.json), [sayılar](result.json) ve [makbuz](receipt.json)","",
        f"{len(summary['checks'])} yapay sınama geçti. İç TRAIN incelemesi ve ajan taslağı. "
        "Kaynak etiketleri ve P21 korundu. Eğitim, kalibrasyon ve kapalı TEST kullanılmadı.",""])
    return "\n".join(lines)
