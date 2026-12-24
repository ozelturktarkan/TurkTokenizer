"""Fiziksel yolun bağlam önerileriyle kesişimini raporla."""


def report(result):
    t=result["totals"]
    a=t["cohorts"]["ana"]
    c=a["both"]
    m=t["transitions"]
    d=m["deferred"]["both"]
    e=t["evidence"]
    lines=["# P488 · Sağ öbek ve alıntı aktarımı","",
        f"P487’de ertelenen üç sorudan {m['single']} tanesine tek, {m['multiple']} tanesine birden çok yol önerildi. "
        f"{d['ertele']} erteleme kaldı. Önceden öneri alan 195 sorunun {m['preserved']} tanesinde öneri listesi aynı kaldı.","",
        f"Yeni ana önerilerin {e['local']} tanesi aynı kayıttaki sağ öbekten, "
        f"{e['novel']-e['local']} tanesi sonraki kayıttaki alıntı aktarımından geldi. "
        f"Önceki baş adresiyle eşleşme {e['head_match']}/{e['novel']}. "
        f"Bütün izlerde {e['total']} kanıt bulundu. Eski önerilerle kesişmeyen kanıt sayısı {e['conflict']}.","",
        f"198 soruda son aşama yalnız P484’ü {c['P484']}, yalnız kaynağı {c['kaynak']}, "
        f"her ikisini {c['ikisi']} soruda destekledi. {c['başka']} başka yol önerisi ve {c['ertele']} erteleme var.","",
        "Bir sütunda sayılmak için önerilen yollardan en az birinin ilgili anahtarla eşleşmesi yeterlidir. "
        "Bu sayılar bağımsız doğruluk ölçmez. Seçimler değiştirilmedi.","",
        "| Görünüm | Soru | Yalnız P484 | Yalnız kaynak | İkisi | Başka | Erteleme |",
        "|---|---:|---:|---:|---:|---:|---:|"]
    def add(label,scores):
        lines.append(f"| {label} | {sum(scores.values())} | "+" | ".join(str(scores[k]) for k in
                     ("P484","kaynak","ikisi","başka","ertele"))+" |")
    for mode,label in (("base","P487"),("safe","Sağ öbek"),("both","Alıntı dahil")):
        add(label,a[mode])
    add("Önceki 3 erteleme, sağ öbek",m["deferred"]["safe"])
    add("Önceki 3 erteleme, son aşama",d)
    add("Önceki 195 öneri, son aşama",m["protected"]["both"])
    if not t["address_conflicts"]:
        add("Son aşama, adres başına bir kez",t["address_counts"]["both"])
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
    lines.extend(["","## Kaynak kontrolleri","","| Sözcük | Adres | P487 | Sağ öbek | Alıntı dahil | Son gerekçe |",
                  "|---|---|---|---|---|---|"])
    for row in result["rows"]:
        if row["cohort"]=="kaynakla uyum" and (row["branch"]=="K3.2" or
                row["previous"]["paths"] or row["test"]["both"]["paths"]):
            fields=[row["raw"],row["position"]]+[row["test"][m0]["state"] for m0 in ("base","safe","both")]
            lines.append("| "+" | ".join(fields+[row["test"]["both"]["reason"]])+" |")
    lines.extend(["",f"122 kaynak kontrolünün {len(t['control_opposition'])} tanesinde öneri var ancak kaynak yolu desteklenmiyor. "
                  f"Ana 389 soru dışındaki {t['extra']} paket kaydında öneri çıktı. Bunlar puana katılmadı.","",
                  f"Önceki 42 ek önerinin {m['retained']} tanesinde yine öneri var. {m['removed']} öneri geri çekildi. "
                  f"{m['added']} ek kayıtta yeni öneri görüldü. Tüm izlerde öneri kümesi değişen kayıt sayısı {m['changed']}.",""])
    forms=t["forms"]
    lines.extend(["## Fiziksel yol ve bağlam","","198 soruda "
        f"{forms['tek']} tek yol, {forms['yalnız son etiket']} yalnız son etiketi farklı çift, "
        f"{forms['diğer çoklu']} başka çoklu öneri ve {forms['erteleme']} erteleme var. "
        f"Yalnız son etiketi farklı çiftler {t['terminal_addresses']} adreste görüldü. "
        "CONV_KEN ile COP_WHILE arasında seçim yapılmadı.","",
        "## Önceki 3 erteleme","","| Adres | Sözcük | Kesişim | Gerekçe |","|---|---|---|---|"])
    for row in result["rows"]:
        if row["cohort"]=="ana" and not row["previous"]["paths"]:
            cur=row["test"]["both"]
            lines.append(f"| {row['position']} | {row['raw']} | {cur['state']} | {cur['reason']} |")
    lines.extend(["","## Sağdaki başlar","","| Sözcük | Adres | Kayıt | Baş | Baş adresi | Önceki baş ile uyum |",
                  "|---|---|---|---|---|---|"])
    for z in result["comparison"]["witnesses"]:
        value={None:"karşılaştırma yok",True:"uyum",False:"fark"}[z["agreement"]]
        lines.append(f"| {z['raw']} | {z['position']} | {z['scope']} | {z['head_raw']} | {z['head']} | {value} |")
    lines.extend(["","## Aynı yollarla değişen gerekçeler",""])
    for row in result["comparison"]["reasons"]:
        if row["proposed"]:
            lines.append(f"- {row['position']} · {row['raw']} · {row['previous']} → {row['current']}")
    if not any(r["proposed"] for r in result["comparison"]["reasons"]):
        lines.append("Önerisi korunan kayıtlarda gerekçe değişmedi.")
    lines.extend(["","## Ek kayıtlar",""])
    for raw in ("deneyim","erken","araştırmadan","yapayım"):
        changed=[z for z in result["comparison"]["changes"] if z["cohort"]=="ek" and z["raw"]==raw]
        lines.append(f"- “{raw}” için "+(", ".join(z["position"]+" · "+z["change"]+" · "+z["reason"] for z in changed)
                                          or "öneri kümesi değişmedi."))
    lines.extend(["",
                  f"24 çiftte bağlam önerisi ayrışması {t['probe_divergent']}. "
                  f"{len(result['checks'])} yapay sınama geçti. P484’ün 351 tek yolu, altı çoklu sorusu, "
                  "383 bağ uyumu, altı açık ilişkisi ve yedi önerisi korunuyor. Önceden incelenmiş TRAIN örnekleri kullanıldı. "
                  "Eğitim, kalibrasyon, etiket veya üretim değişikliği ve kapalı TEST kullanımı yok.","",
                  "[Başlar ve dayanaklar](taniklar.tsv) · [Gösterimler](gosterimler.tsv) · [Gerekçeler](gerekceler.tsv) · [Önceki 3 erteleme](ertelenenler.tsv) · [Tüm değişimler](degisim.tsv) · [198 soru](ana.tsv) · [177 adres](adresler.tsv) · [20 diğer fark](diger_farklar.tsv) · "
                  "[122 kaynak kontrolü](kaynak_kontrol.tsv) · [389 soru](inceleme.tsv) · [351 tek yol](kontroller.tsv) · "
                  "[Altı çoklu](coklu.tsv) · [Altı açık](acik.tsv) · [Öneriler](rakipler.tsv) · [Ek işaretler](yan_etkiler.tsv) · "
                  "[Karşılaştırma](karsilastirma.json) · [Sonuç](result.json) · [Sınamalar](kontroller.json) · "
                  "[Girdiler](birimler.jsonl) · [İzler](izler.jsonl) · [Makbuz](receipt.json)",""])
    return "\n".join(lines)
