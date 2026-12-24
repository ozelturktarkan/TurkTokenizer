"""P435 · Aday eksikliği ile iç öneri uyuşmazlığını karıştırma."""


def fmt(n):
    return f"{n:,}".replace(",",".")


def report(s):
    c = s["totals"]
    w = s["stats"]["words"]
    p = s["stats"]["proposals"]
    lines = ["# P435 · TRAIN referansı ve P21 adayları","",
        f"{fmt(c['sentences'])} cümlede {fmt(c['tokens'])} konum ve {fmt(c['words'])} harf veya rakam içeren sözcük var. "
        f"Tam sözcük olarak eşlenen, sınırdan geçen, temsil edilebilen ve araması tamamlanan "
        f"**{fmt(s['present']+s['absent'])}** konumun **{fmt(s['present'])}** tanesinde referans anahtarı adaylar arasında. "
        f"**{fmt(s['absent'])}** tanesinde yok. Bu ikinci grubu seçici hatası saymadım.","",
        "## Kaynak sözcükler","","| Birbirini dışlayan durum | Konum |","|---|---:|"]
    for k,title in [("unique","Tek aday ve referansla aynı"),("multiple","Birden çok aday içinde referans var"),
                    ("empty","Aday yok"),("root_gap","Başka kökler var"),("pos_gap","Kök var, kök türü farklı"),
                    ("path_gap","Kök ve tür var, yol farklı"),("split","Tek birimle örtüşmüyor"),
                    ("non_morph","Morfolojik birim dışında"),("boundary","Sınır veya veri ayrımı engeli"),
                    ("no_label","Kaynak hedefi yok"),("unsupported","Temsil dışı kaynak etiketi"),
                    ("no_cache","Önbellekte yok"),("incomplete","Arama tamamlanmamış")]:
        lines.append(f"| {title} | {fmt(w.get(k,0))} |")
    lines.extend(["",f"P21’in kayıtlı eğitim örnekleri {fmt(c['metadata'])} konum içeriyor. "
        f"Bunların {fmt(s['stats']['metadata'].get('PROJECTED_WORD',0))} tanesi eski izdüşüm kayıtları. "
        f"P20’nin fiziksel tanıkla kaydettiği tek çekirdekli {fmt(sum(s['stats']['projected'].values()))} konum "
        "kaynak sözcük tablosunda bölünmüş grubunda kaldı. İkinci kez eklenmedi.","",
        "## Kayıtlı iç öneriler","",
        f"İç geliştirmede daha önce puanlanan {fmt(c['proposals'])} kaydın {fmt(p.get('match',0))} tanesinde "
        f"öneri referansla eşleşti. **{fmt(p.get('different',0))}** tanesinde geçerli aday listesinde "
        f"referans varken başka yol önerildi. {fmt(p.get('no_choice',0))} tanesinde mevcut referans için öneri yok. "
        f"{fmt(p.get('absent',0))} tanesinde referans yolu bulunmuyor. {fmt(p.get('outside',0))} konum "
        "karşılaştırma kapsamı dışında. Bunlar kayıtlı iç seçici önerileri. A2 kabulü ölçülmedi.","",
        "## Bağlar","","| Küme | Bağ | Çift uyumlu | Yalnız sol | Yalnız sağ | İkisi de ayrı | Başka birleşim | Karşılaştırılamıyor |",
        "|---|---:|---:|---:|---:|---:|---:|---:|"])
    for key,title in [("main","P434"),("alerts","34 uyarı"),("overlap","Sol rakip ve dış hâl"),("regression","P429")]:
        d = s["cohorts"][key]
        nums = [d["n"]]+[d["pair"].get(k,0) for k in ("pair","left_only","right_only","neither","other_pair","unavailable")]
        lines.append(f"| {title} | "+" | ".join(map(fmt,nums))+" |")
    lines.extend(["","İkinci ve üçüncü satır ilk satırın alt kümeleridir. İki uçtaki anahtarın aynı aday çiftinde "
        "bulunması, sözdizimsel bağın doğruluğunu kanıtlamaz. P417 kontrolleri aşağıda ayrı tutuldu.",""])
    for k,title in [("spelling","Yazım önerileri"),("no_native_path","Eski aday eksiklikleri")]:
        stat=s["reserved"][k]
        lines.append(f"- {title} ({sum(stat.values())}) · "+", ".join(f"{v} {name}" for name,v in stat.items()))
    lines.extend(["",f"{len(s['checks'])} sınama geçti. Eski TRAIN kayıtları ile sınırlı bir ajan incelemesidir. "
        "Bağımsız değerlendirme yapılmadı. Eğitim, kalibrasyon ve kapalı TEST kullanılmadı.","",
        "[Sayımlar](result.json) · [Konumlar](konumlar.jsonl.gz) · [Bağ tablosu](inceleme.tsv) · "
        "[Ana bağlar](baglar.jsonl) · [Kontroller](kontroller.json) · [Denetim verisi](karsilastirma.json) · "
        "[Makbuz](receipt.json)",""])
    return "\n".join(lines)
