"""Gönderge, yerel karşılaştırma, kontrol ve yol sayılarını ayrı yayımla."""


def report(result):
    t = result["totals"]
    m,c,p = t["main"],t["cross"],t["previous"]
    lines = [
        "# P474 · Gönderge ve parça","",
        f"**{m['match']}/36 tam ilişki uyumu.** Dal {m['role']}/36, ilk adres {m['linked']}/36. "
        f"{m['conflict']} uyuşmazlık ve {m['deferred']} erteleme. "
        f"İlişki ve tercih edilen hedef yolu birlikte {m['preferred_pair']}/{m['eligible']}.","",
        "| Dal | Görev | İlk adres | İlişki | Tek cümle | İlişki ve yol | Tercih | Tek yol |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for code,name in (("K02.1","Özel ad"),("K02.2","Tür adı"),("K06.1","Örtük bütün"),("K06.2","Nesne")):
        v = t["branches"][code]
        lines.append(f"| {code} {name} | {v['role']}/{v['total']} | {v['linked']} | {v['match']} | "
                     f"{v['local']} | {v['supported']} | {v['preferred_pair']}/{v['eligible']} | {v['unique']} |")
    lines.extend(["",
        "Tam ilişki için dal, alt tür ve beklenen adresler aranır. Tercih paydası P21’de bulunan "
        "hedef tercihleriyle sınırlıdır. Kaynak yolu ile ajan tercihi ayrı tutuldu.","",
        "## Metin içi karşılaştırma","",
        f"Önceki cümleler kapalıyken {m['local']}/36 ilişki uydu. Açılınca {m['gain']} ek uyum ve "
        f"{m['loss']} kayıp var. Başka cümlede adres beklenen yedi konumda {c['match']}/7 ilişki uydu. "
        f"Tüm dayanak adresleri aday içeren uyum sayısı {m['links_available']}.","",
        "## Açık kalan ilişkiler ve yollar",""])
    for r in result["rows"]:
        if not r["match"] or not r["preferred_pair"] or r["missing_links"]:
            desc = "ilişki uydu" if r["match"] else "önerilen dal " + (r["found"] or "yok")
            if not r["eligible"]:
                desc += ", tercih yolu eksik"
            if r["missing_links"]:
                desc += ", eksik dayanak " + ", ".join(r["missing_links"])
            lines.append(f"- {r['position']} “{r['raw']}” · {r['branch']} · {desc} ({r['reason']})")
    lines.extend(["","## Kontroller","",
        f"İki açık tamlayanda {t['direct']['match']}/2 uyum. Sekiz karşı örnekte {t['false_positives']} öneri. "
        f"Hedef dışında {t['extra']} öneri saklandı. {len(result['checks'])} yapay sınama geçti.","",
        f"P473’te {p['kept']}/30 ilişki, {p['preferred']} tercih uyumu ve {p['missing']} eksik çatı yolu korundu. "
        f"Dört açık ilişkide {p['partial']} uyumlu bağlam ipucu bulundu. Bu ipuçları eski kararı ve yol sayısını değiştirmez. "
        f"Önceki on karşı örnekte {p['negative_hints']}, hedef dışında {len(p['extra_hints'])} ek ipucu var.","",
        "Bilinen TRAIN kayıtları ve ajan taslakları kullanıldı. Bağımsız değerlendirme, eğitim, kalibrasyon, "
        "üretim değişikliği ve kapalı TEST yok.","",
        "[Ana tablo](inceleme.tsv) · [Kontroller](kontroller.tsv) · [Dallar](dallar.tsv) · [P473](p473.tsv) · "
        "[Karşılaştırma](karsilastirma.json) · [Denetimler](kontroller.json) · [Sonuç](result.json) · "
        "[Birimler](birimler.jsonl) · [İzler](izler.jsonl) · [Makbuz](receipt.json)",""])
    return "\n".join(lines)
