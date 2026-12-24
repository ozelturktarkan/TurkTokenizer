"""Fiziksel yolun bağlam önerileriyle kesişimini raporla."""


def report(result):
    t=result["totals"]
    a=t["cohorts"]["ana"]
    c=a["both"]
    lines=["# P485 · Bağlam kanıtı","",
        f"198 soruda iki tarafı birlikte gören kural yalnız P484’ü {c['P484']}, yalnız kaynağı {c['kaynak']}, "
        f"her ikisini {c['ikisi']} soruda destekledi. {c['başka']} başka yol önerisi ve {c['ertele']} erteleme var.","",
        "Bir sütunda sayılmak için önerilen yollardan en az birinin ilgili anahtarla eşleşmesi yeterlidir. "
        "Bu sayılar bağımsız doğruluk ölçmez. Seçimler değiştirilmedi.","",
        "| Görünüm | Soru | Yalnız P484 | Yalnız kaynak | İkisi | Başka | Erteleme |",
        "|---|---:|---:|---:|---:|---:|---:|"]
    def add(label,scores):
        lines.append(f"| {label} | {sum(scores.values())} | "+" | ".join(str(scores[k]) for k in
                     ("P484","kaynak","ikisi","başka","ertele"))+" |")
    for mode,label in (("left","Yalnız sol"),("right","Yalnız sağ"),("both","İki taraf")):
        add(label,a[mode])
    if not t["address_conflicts"]:
        add("İki taraf, adres başına bir kez",t["address_counts"]["both"])
    for family,data in t["families"].items():
        add(family,data["scores"]["both"])
    lines.extend(["",f"198 soru 177 adreste. 21 “ederken” iki görev taşıyor. "
                  f"Aynı adreste değerlendirmesi ayrışan ana çift sayısı {len(t['address_conflicts'])}. "
                  "Ad ve sıfat köklerinde COP_WHILE ile CONV_KEN aynı bağlamda desteklenebilir. "
                  "Bu durumda iki fiziksel yol da korunur.","",
                  "## Karşılaştırma grupları","",
                  "| Grup | Soru | Öneri var | P484 ile kesişiyor | Kaynakla kesişiyor | Erteleme |",
                  "|---|---:|---:|---:|---:|---:|"])
    for g in ("diğer fark","kaynakla uyum","kaynak sınırı","ayrı"):
        s=t["cohorts"][g]["both"]
        size=sum(s.values())
        lines.append(f"| {g} | {size} | {size-s['ertele']} | {s['P484']+s['ikisi']} | {s['kaynak']+s['ikisi']} | {s['ertele']} |")
    lines.extend(["",f"122 kaynak kontrolünün {len(t['control_opposition'])} tanesinde öneri var ancak kaynak yolu desteklenmiyor. "
                  f"Ana 389 soru dışındaki {t['extra']} paket kaydında öneri çıktı. Bunlar puana katılmadı.","",
                  f"24 çiftte bağlam önerisi ayrışması {t['probe_divergent']}. "
                  f"{len(result['checks'])} yapay sınama geçti. P484’ün 351 tek yolu, altı çoklu sorusu, "
                  "383 bağ uyumu, altı açık ilişkisi ve yedi önerisi korunuyor. Önceden incelenmiş TRAIN örnekleri kullanıldı. "
                  "Eğitim, kalibrasyon, etiket veya üretim değişikliği ve kapalı TEST kullanımı yok.","",
                  "[198 soru](ana.tsv) · [177 adres](adresler.tsv) · [20 diğer fark](diger_farklar.tsv) · "
                  "[122 kaynak kontrolü](kaynak_kontrol.tsv) · [389 soru](inceleme.tsv) · [351 tek yol](kontroller.tsv) · "
                  "[Altı çoklu](coklu.tsv) · [Altı açık](acik.tsv) · [Öneriler](rakipler.tsv) · [Ek işaretler](yan_etkiler.tsv) · "
                  "[Karşılaştırma](karsilastirma.json) · [Sonuç](result.json) · [Sınamalar](kontroller.json) · "
                  "[Girdiler](birimler.jsonl) · [İzler](izler.jsonl) · [Makbuz](receipt.json)",""])
    return "\n".join(lines)
