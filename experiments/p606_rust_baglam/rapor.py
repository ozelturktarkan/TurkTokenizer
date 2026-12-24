"""P606 kullanıcı raporu. Adres korumasını sayısal farklardan ayrı göster."""

LABELS={"original":"P571 doğru kabulleri","original_token":"P571 doğru dizileri","gains":"P571’e göre kazanım",
        "token_gains":"Yeni doğru token dizisi","same_ids":"Dizi sabit, çözümleme düzeldi",
        "prior4":"Çoklu yol kümesinde doğru","correct":"Doğru kabul","token":"Doğru token dizisi",
        "remaining":"Kalan yanlış kabul","gaps":"A1 aday eksiği","suspect":"Olası kaynak hatası",
        "pending":"Açık bağlam","multiple":"Birden fazla yol","blocks":"Yanlış kabul engeli",
        "history":"Tarihsel eşleşme","panel":"Tarihsel panel","unaligned":"Kaynakla hizasız kabul"}


def verdict(r):
    if not r["structural_match"]:
        return "Yapısal fark var. Fark kayıtlarını inceleyelim."
    if not r["scores_close"]:
        return "Kararlar ve diziler aynı. Puan farkı toleransı aştı."
    if not r["exact"]:
        return "Kararlar ve diziler aynı. Tolerans içinde puan farkı var."
    return "Kararlar, diziler ve puanlar birebir eşleşti."


def report(r, *, local=False):
    t=r["total"]
    s=r["scores"]
    prefix = "" if local else f"runs/{r['run']}/"
    lines=["# P606 · Rust ve P601 karşılaştırması","",verdict(r),"",f"Koşu `{r['run']}`",
           "",f"{t['same_positions']} / 28450 konumda aynı karar ve {t['same_sequences']} / 2497 cümlede aynı sıralı ID dizisi.",
           f"Rust {t['tokens']} ID üretti. Hedef 99675. {t['spans']} aralık, {t['candidates']} aday ve {t['paths']} fiziksel yol incelendi.",
           "", "| Panel | Konum | Doğru | Yanlış | Etiketsiz kabul | BPE | Bölünmüş | Doğru dizi / ölçülebilir |",
           "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for p,c in [*r["panels"].items(),("Toplam",t)]:
        lines.append(f"| {p} | {c['positions']} | {c['correct']} | {c['wrong']} | {c['unknown']} | {c['bpe']} | {c['split']} | {c['token_ok']} / {c['token_scored']} |")
    lines.extend(["",f"P601’e göre {t['lost_correct']} doğru kabul ve {t['lost_token']} doğru dizi kaybı var. Yeni yanlış sayısı {t['new_wrong']}.",
        f"{t['accepted']} morfolojik kabulün {t['aligned']} tanesi kaynak konumuyla hizalı.",
        "", "## Aynı adreslerde korunan kararlar", "", "| Kontrol | Eşleşen | Hedef |","|---|---:|---:|"])
    for g,count in r["expected"].items():
        lines.append(f"| {LABELS[g]} | {r['guards'][g]} | {count} |")
    lines.extend(["",f"Birden fazla referans yolu bulunan {t['multi_scored']} konumun {t['multi_hit']} tanesinde dizi geçerli yollar arasında.",
                  "", "Tarihsel panelde önceki beş BPE kararının alternatif yolu da kontrol edilir. Gruplar örtüşebilir.",
                  "", "## Bağlam adımları", "", "| Adım | Değişiklik | Son adımı bu olan kazanım | P601 hedefi |","|---|---:|---:|---:|"])
    for stage,n in r["stages"].items():
        lines.append(f"| {stage} | {n} | {r['last_gain'][stage]} | {r['expected_gain'][stage]} |")
    lines.extend(["","## Puanlar ve farklar","",
          f"{s['different']} puan farkı, {s['missing']} eksik değer ve 1e-12 sınırını aşan {s['above']} fark var. En büyük mutlak fark {s['max_abs']:.12g}.",
          ""])
    for k,n in r["differences"].items():
        lines.append(f"- {k} alanında {n} fark")
    lines.extend(["",f"Ayrıntılar [fark dosyasında]({prefix}farklar.tsv.gz) ve [ölçüm kaydında]({prefix}sonuclar.json).",
           "", "DEV ve P225 geliştirme ve regresyon verileridir. DEV için tekil referans yolu, P225 için kayıtlı tam dizi kullanılır. Çoklu DEV yolları ayrı izlenir.",
           "Kapalı TEST kullanılmadı. Model, eşik, P21 ve üretim seçimi değiştirilmedi. Bu koşu sürüm yayımlamaz.",""])
    return "\n".join(lines)
