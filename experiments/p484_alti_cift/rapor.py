"""Yerel öneri senaryosu ile çekim karşılaştırmasını ayrı raporla."""


def report(result):
    t=result["totals"]
    full=t["main"]["full"]
    rows=[r for r in result["rows"] if r["group"]=="çoklu"]
    lines=["# P484 · Altı çift ve kaynak desteği","",
           f"**Altı çiftin {full['one']} tanesi tek yola indi.** {full['multi']} çoklu soru kaldı. "
           f"Önceki 351 tek yoldan {t['controls']['full']['one']} tanesi korundu.","",
           "| 389 soruda koşul | Tek yol | Çoklu | Ajan tercihi | Kaynak yolu | Kök ve tür kaybı |",
           "|---|---:|---:|---:|---:|---:|"]
    for mode,label in (("old","P483"),("local_only","İki yerel öneri zorunlu olsaydı"),("full","P484 çekim karşılaştırması")):
        c=t["all_rows"][mode]
        lines.append(f"| {label} | {c['one']} | {c['multi']} | {c['preferred']} | {c['source']} | {len(c['root_support_loss'])} |")
    lines.extend(["","Yerel öneri satırı olası kaybı göstermek içindir. P484 bu satırdan seçim devralmaz.","",
                  "| Konum | Yazım | Sol / sağ | Yalnız sol | Yalnız sağ | İkisi | Yol | Gerekçe |",
                  "|---|---|---|---:|---:|---:|---:|---|"])
    for r in rows:
        w=r["witnesses"]
        numbers="— | — | —" if r["branch"]=="K10.2" else f"{w['left']} | {w['right']} | {w['both']}"
        lines.append(f"| {r['position']} | {r['raw']} | {r['kind']} | {numbers} | {r['full']['count']} | {r['note']} |")
    lines.extend(["","Tanıklar farklı belgelerdeki yazım ve aday kayıtlarıdır. Aday bulunması o yolun kullanıldığını kanıtlamaz. "
                  "Emir için sözcük sıklığından anlam çıkarılmadı.",""])
    for label,field in (("Kaynak","source_loss"),("Ajan","preferred_loss"),("Kök ve tür","root_support_loss"),("Tek yol","one_loss")):
        lost=t["all_rows"]["full"][field]
        lines.append(f"- {label} kaybı · {len(lost)}" + (" · "+", ".join(lost) if lost else ""))
    lines.extend(["","## 357 soruda kaynak karşılaştırması","",
                  "| Durum | P483 | P484 |","|---|---:|---:|"])
    for k,c in t["source_before"].items():
        lines.append(f"| {k} | {c} | {t['source_after'].get(k,0)} |")
    lines.extend(["","## P483’te adaylarda bulunup destek dışı kalan 218 soru","",
                  "Aşağıdaki sayılar fiziksel yol farkını gösterir. Aynı soruda birden fazla fark varsa tek satırda birleştirilir.",""])
    for k,c in sorted(t["differences"].items(),key=lambda z:(-z[1],z[0])):
        lines.append(f"- {k} · {c}")
    lines.extend(["",f"24 çiftte {t['divergent']} ayrışma, hedefler dışında {t['extra_changed']} daralma. "
                  f"{len(result['checks'])} yapay sınama geçti. 383 bağ uyumu ve altı açık ilişki önceki kayıttan gelir. "
                  "Önceden incelenmiş TRAIN örnekleri bağımsız doğruluk vermez. P21, etiket ve üretim değişmedi. "
                  "Eğitim, kalibrasyon ve kapalı TEST yok.","",
                  "[Altı çift](coklu.tsv) · [Tanıklar](taniklar.tsv) · [Kaynak](kaynak.tsv) · [Öneriler](rakipler.tsv) · "
                  "[389 soru](inceleme.tsv) · [351 kontrol](kontroller.tsv) · [Altı açık](acik.tsv) · "
                  "[Diğer izler](yan_etkiler.tsv) · [Sonuç](result.json) · [Karşılaştırma](karsilastirma.json) · "
                  "[Sınamalar](kontroller.json) · [Girdiler](birimler.jsonl) · [İzler](izler.jsonl) · [Makbuz](receipt.json)",""])
    return "\n".join(lines)
