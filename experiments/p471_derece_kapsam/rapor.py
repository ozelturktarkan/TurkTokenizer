"""Ana grup, karşı örnekler ve geçmiş kayıtlar."""


def report(result):
    totals = result["totals"]
    m,pr = totals["main"],totals["previous"]
    lines = [
        "# P471 · Derece, karşılaştırma ve kapsam","",
        f"**{m['match']}/27 tam ilişki uyumu.** Görev {m['role']}/27, adresler {m['linked']}/27. "
        f"{m['conflict']} uyuşmazlık, {m['deferred']} erteleme.","",
        "## Dallar","",
        "| Dal | Görev | Adresler | Tam ilişki | Dayanakların kaynak yolları | Hedef desteği | Tercih | Tek hedef yolu |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for code,name in (("K01.2","Derece"),("K01.3","Karşılaştırma"),("K15.4","Ölçü"),("K18.3","Yerel kapsam")):
        v = totals["branches"][code]
        tail = (f"{v['supported']}/{v['physical']} | {v['preferred_pair']}/{v['eligible']} | {v['unique']}"
                if v["physical"] else "— | — | —")
        lines.append(f"| {code} {name} | {v['role']}/{v['total']} | {v['linked']} | {v['match']} | "
                     f"{v['anchor_source_pair']} | {tail} |")
    lines.extend(["",
        "K01.3 ve K18.3 yalnız ilişkidir. Fiziksel tercihin paydası ilgili hedef adayının mevcut olduğu konumlardır.","",
        "## Ayrı denetimler","",
        f"Beş TRAIN karşı örneğinde {totals['false_positives']} öneri. Eski CALIB kontrollerinde "
        f"{totals['calib']['match']}/2 tam ilişki. Hedef dışında {totals['extra']} öneri. "
        f"{len(result['checks'])} yapay sınama geçti.","",
        f"P470’teki 40 eşleşmenin {pr['kept']} tanesi korundu. Dört ertelemeden {pr['fixed']} tanesi eşleşti. "
        f"Toplam {pr['matched']}/44. Gerileme {len(pr['lost'])}. Altı kontrolde {pr['controls_proposed']} öneri. "
        f"Hedefler dışında {len(pr['extra_changed'])} değişiklik var.","",
        "Önceden görülen TRAIN, iki CALIB örneği ve ajan taslakları kullanıldı. Bağımsız değerlendirme, "
        "eğitim, eşik değişimi, üretim değişikliği ve kapalı TEST yok.","",
        "[Ana tablo](inceleme.tsv) · [Kontroller](kontroller.tsv) · [Dallar](dallar.tsv) · [P470](p470.tsv) · "
        "[Karşılaştırma](karsilastirma.json) · [Denetimler](kontroller.json) · [Sonuç](result.json) · "
        "[Birimler](birimler.jsonl) · [İzler](izler.jsonl) · [Makbuz](receipt.json)",""])
    return "\n".join(lines)
