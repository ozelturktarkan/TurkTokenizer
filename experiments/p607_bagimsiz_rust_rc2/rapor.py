"""Kayıpsız geri dönüş, paket eşitliği ve referans doğruluğu ayrı ölçülür."""
from experiments.p606_rust_baglam.rapor import LABELS


def verdict(r):
    if not r["structural_match"]:
        return "P606 eşitliği sağlanmadı. Farklar inceleme bekliyor."
    if not r["scores_close"]:
        return "Karar ve diziler eşleşti. Puan farkı toleransı aştı."
    if not r["exact"]:
        return "Temiz kurulum geçti. Kararlar ve diziler aynı, puan farkı tolerans içinde."
    return "Temiz kurulum geçti. P606 kararları, puanları ve token dizileri birebir eşleşti."


def report(r,local=False):
    t=r["total"]
    prefix="" if local else "runs/"+r["run"]+"/"
    ar=prefix+r["archive"]
    s=r["scores"]
    lines=[f"# P607 · TürkTokenizer {r['version']} · Windows x64 Rust","",verdict(r),"",
           f"Koşu `{r['run']}` · P606 referansı `{r['reference']}`","",
           f"ZIP proje dışındaki geçici dizine açıldı. {r['payload']} dosya kontrol edildi. "
           f"Kurulu Rust programı {len(r['tests']['examples'])} ek örneği ve {t['sentences']} cümleyi geri çözdü.",
           "","| Karşılaştırma | Eşleşen | P606 |","|---|---:|---:|"]
    for name,key in [("Sıralı dizisi aynı cümle","same_sequences"),("Aynı karar","same_positions"),
                     ("Üretilen ID sayısı","tokens"),("Aralık sayısı","spans"),("Kanonik aday","candidates"),
                     ("Fiziksel yol","paths")]:
        lines.append(f"| {name} | {t[key]} | {r['targets'][key]} |")
    lines.extend(["","| Panel | Konum | Doğru kabul | Yanlış | Etiketsiz kabul | BPE | Bölünmüş | Doğru dizi / ölçülebilir |",
                  "|---|---:|---:|---:|---:|---:|---:|---:|"])
    for p,c in [*r["panels"].items(),("Toplam",t)]:
        lines.append(f"| {p} | {c['positions']} | {c['correct']} | {c['wrong']} | {c['unknown']} | {c['bpe']} | {c['split']} | {c['token_ok']} / {c['token_scored']} |")
    lines.extend(["",f"Doğru kabul kaybı {t['lost_correct']}, doğru dizi kaybı {t['lost_token']}, yeni yanlış {t['new_wrong']}.",
        "","## Adres kontrolleri","","| Grup | Eşleşen | Hedef |","|---|---:|---:|"])
    for group,want in r["expected"].items():
        lines.append(f"| {LABELS[group]} | {r['guards'][group]} | {want} |")
    lines.extend(["","## Farklar","",f"P606 ile {s['different']} puan farkı, en büyük mutlak fark {s['max_abs']:.12g}. "
                  f"1e-12 sınırını aşan {s['above']} ve eksik {s['missing']} puan."])
    for k,v in r["differences"].items():
        lines.append(f"- {k} alanında {v} fark")
    lines.extend(["","## Yerel dosyalar","",f"[Rust ZIP]({ar}) · [SHA-256]({ar}.sha256)",
                  "",f"`{r['archive_sha256']}`","",
                  f"[Paket listesi]({prefix}paket.json) · [Kurulum]({prefix}kurulum.json) · [Kararlar]({prefix}konumlar.tsv.gz) · [Farklar]({prefix}farklar.tsv.gz) · [Ölçümler]({prefix}sonuclar.json)","",
                  "Temiz kurulum aynı Windows makinesinde yeni klasör ve sınırlı ortam değişkenleriyle sınandı. "
                  "DEV ve P225 geliştirme panelleridir. Kapalı TEST, eğitim, kalibrasyon ve yayın kullanılmadı.",""])
    return "\n".join(lines)
