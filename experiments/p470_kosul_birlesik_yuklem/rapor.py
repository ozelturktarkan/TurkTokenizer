"""Dört dal ve iki ayrı geçmiş karşılaştırması."""


def report(result):
    totals = result["totals"]
    m = totals["main"]
    kinds = result["comparison"]["by_kind"]
    lines = [
        "# P470 · Koşul ve birleşik yüklem","",
        f"**{m['match']}/44 tam ilişki uyumu.** Görev {m['role']}/44, ilk bağ {m['linked']}/44. "
        f"{m['conflict']} uyuşmazlık, {m['deferred']} erteleme. "
        f"Altı karşı örnekte {totals['false_positives']} öneri.","",
        "## Dallar","",
        "| Dal | Görev | İlk bağ | Tam ilişki | Bağ ve kaynak yolu | Hedef desteği | Tercih | Tek hedef yolu |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for code,name in (("K09.3","Koşul"),("K10.1","Zorunluluk"),("K10.2","Birleşik fiil"),("K13.5","Kaçınılmazlık")):
        v = totals["branches"][code]
        tail = (f"{v['supported']}/{v['physical']} | {v['preferred_pair']}/{v['eligible']} | {v['unique']}"
                if v["physical"] else "— | — | —")
        lines.append(f"| {code} {name} | {v['role']}/{v['total']} | {v['linked']} | {v['match']} | "
                     f"{v['anchor_source_pair']} | {tail} |")
    lines.extend(["",
        "K10.1 yalnız ilişki bildirir. Bağın kaynak yolu ilk dayanağa aittir. Tercih sayımı için "
        "önceden belirlenmiş hedef yolunun P21’de bulunması gerekir.","",
        f"Ödünleme {kinds['ödünleme']['match']}/2. K13.5 eski kontroller {kinds['önceki kontrol']['match']}/2, "
        f"yeni ortaç {kinds['yeni ortaç']['match']}/1. Hedefler dışında {totals['extra']} öneri var. "
        f"{len(result['checks'])} yapay sınama geçti.","","## Geçmiş karşılaştırmaları",""])
    for n,desc in (("469","eylem adreslerinde kaynak desteği"),("468","iki eski gerilemede kaynak desteği")):
        pr = totals["previous"][n]
        lines.extend([f"P{n} · {pr['prior']} eski eşleşmeden {pr['kept']} korundu. {pr['fixed']} yeni eşleşme ve "
            f"{len(pr['lost'])} gerileme ile toplam {pr['matched']}/{pr['total']}. {desc.capitalize()} "
            f"{pr['source_before']}/{pr['source_total']} → {pr['source_pair']}/{pr['source_total']}. "
            f"Aynı kontroller {pr['controls_same']}/{pr['controls']}. Ek değişiklik {len(pr['extra_changed'])}.",""])
    lines.extend(["P468 karşılaştırmasının başlangıcı P469 sonundaki 79 bağdır. Sonuçlar önceden görülen TRAIN ve "
        "ajan taslaklarıyla sınırlıdır. Model eğitimi, kalibrasyon, üretim değişikliği ve kapalı TEST yok.","",
        "[Ana tablo](inceleme.tsv) · [Karşı örnekler](kontroller.tsv) · [Dallar](dallar.tsv) · "
        "[P469 ve P468](p469.tsv) · [Karşılaştırma](karsilastirma.json) · [Denetimler](kontroller.json) · "
        "[Sonuç](result.json) · [Birimler](birimler.jsonl) · [İzler](izler.jsonl) · [Makbuz](receipt.json)",""])
    return "\n".join(lines)
