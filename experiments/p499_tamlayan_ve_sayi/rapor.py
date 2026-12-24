"""P499 kullanıcı raporu."""


def report(result):
    t=result["totals"]
    s=t["signals"]
    loss=t["losses"]
    available=t["status"].get("mevcut",0)
    notes=["# P499 · Tamlayan çoğulken adın ve sahibin sayısı","",
        f"{t['focus']} bağlantının {available} tanesinde iki kaynak yolu da mevcut. "
        f"Yalnız çoğul ilgi çiftlerini tutmak {loss.get('ilgi seçimi',0)} kaynak çiftini dışarıda bıraktı. "
        f"Ardından üçüncü çoğul iyeliği zorlamak {loss.get('çoğul iyelik zoru',0)} ek kayıp getirdi. "
        f"Rakipte ertelemenin ilgi koşuluna göre kaybı {loss.get('rakipte erteleme',0)}.","",
        "## Kayıtlı çiftlerle karşılaştırma","",
        "| Koşul | Dolu bağ | Çift | Kaynak çifti | Önceye göre kayıp | Tek ve uyumlu | Tek ve farklı |",
        "|---|---:|---:|---:|---:|---:|---:|"]
    for code,title in (("once","P498"),("ilgi","Çoğul ilgi"),("zorla","Çoğul iyeliği zorla"),
                       ("temkinli","Rakip varsa ertele")):
        v=t["modes"][code]
        notes.append(f"| {title} | {v['active']} | {v['pairs']} | {v['hit']}/{available} | "
                     f"{v['lost']} | {v['single_hit']} | {v['single_miss']} |")
    notes+=["",f"Kaynak yolu eksik bağlantı sayısı {t['status'].get('eksik',0)}, kapsam dışında kalan "
        f"{t['status'].get('kapsam dışı',0)}. Kaynakla karşılaştırma yalnız iki yol da mevcutsa yapıldı. "
        f"{t['other']} diğer bağlantı korundu. Odakta {t['documents']} belge ve {t['contents']} farklı içerik imzası var.","",
        "## K05.1–3 ve tamlayan seçenekleri","",
        "| Başın biçimi | Bağlantı | Çift | Kaynak çifti |","|---|---:|---:|---:|"]
    for name,v in zip(("Çoğul ad, tekil iyelik","Çoğul ad, çoğul iyelik","Tekil ad, çoğul iyelik"),
                      result["comparison"]["branches"]):
        notes.append(f"| {v['code']} · {name} | {v['links']} | {v['pairs']} | {v['source_pairs']} |")
    notes+=["","Bir bağlantıda birden çok biçim bulunabilir. Üç sınıfın dışındaki başlar da korunur.",
        f"Aynı taban ve dış hâlde üç sayı okuması bulunan bağlantı sayısı {s['available_triple']}. "
        f"Üçünün de çoğul ilgi çiftlerinde yer aldığı bağlantı sayısı {s['linked_triple']}.","",
        f"{s['has_second']} sol sözcükte ikinci tekil iyelik adayı var. {s['same_stem']} konumda taban ve "
        f"çoğul zinciri aynı. {s['second_source']} sol sözcükte kayıtlı kaynak ikinci kişi adayıyla örtüştü. "
        f"{s['other_genitive']} konumda başka ilgi adayı var. {s['mixed']} bağlantıda başka sol okumayla da çift var.","",
        "## Ayrı kontroller",""]
    for name,v in t["controls"].items():
        label="eski tercih" if name=="ikinci kişi" else "kaynak yolu"
        notes.append(f"- {name.capitalize()} grubunda {label} desteği {v['match']}/{v['total']}, "
                     f"aynı yol kümesi {v['same']}, çoklu öneri {v['multi']}.")
    notes+=["","Tekil kontrol “tarihin” ilgi okumasına koşulludur. İkinci kişi tercihleri kaynak etiketi yerine geçmez.","",
            "[Bağlantılar](baglantilar.tsv) · [Kayıplar](kayiplar.tsv) · [Aileler](aileler.tsv) · "
            "[Dallar](dallar.tsv) · [Kontroller](denetimler.tsv)","",
            "P441’in 423 bağlantısı varsayımdır. Kaynak yollarının birlikte bulunması bağın doğruluğunu kanıtlamaz. "
            "Bu arşiv karşılaştırmasında aday seçimi uygulanmadı. Eğitim, kalibrasyon ve kapalı TEST kullanımı yok."]
    return "\n".join(notes)+"\n"
