"""Yüklem ve niteleme. Ayrı paydaları birleştirme."""


def report(result):
    totals = result["totals"]
    m,pr,control = totals["main"],totals["previous"],totals["k162"]
    lines = [
        "# P472 · Yüklem ve niteleme","",
        f"**{m['match']}/34 tam ilişki uyumu.** Görev {m['role']}/34, ilk adres {m['linked']}/34. "
        f"{m['conflict']} uyuşmazlık, {m['deferred']} erteleme.","",
        "## Dallar","",
        "| Dal | Görev | İlk adres | Tam ilişki | Dayanakların kaynak yolları | Hedef desteği | Tercih | Tek hedef yolu |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for code,name in (("K16.1","Yargı"),("K16.3","İçerik"),("K16.4","Sıfat-fiil"),("K15.1","Yoksunluk")):
        v = totals["branches"][code]
        lines.append(f"| {code} {name} | {v['role']}/{v['total']} | {v['linked']} | {v['match']} | "
                     f"{v['anchor_source_pair']} | {v['supported']} | {v['preferred_pair']}/{v['eligible']} | {v['unique']} |")
    lines.extend(["",
        "K16.3 için hem içerik adı hem ilgi öbeği gerekir. Tercihin paydası ilgili adayın mevcut olduğu konumlardır. "
        f"Ana grupta kaynak hedef yolu ile birlikte uyum {m['source_pair']}/{m['source_available']}.","",
        "## Ayrı kontroller","",
        f"K16.2 gelecek nitelemesinde {control['match']}/9 tam ilişki, "
        f"{control['preferred_pair']}/{control['eligible']} tercih. Bu dokuzun içinde P445'in dört konumunda "
        f"{totals['p445']['match']}/4 ilişki. Altı karşı örnekte {totals['false_positives']} öneri. "
        f"Hedefler dışında {totals['extra']} öneri var. {len(result['checks'])} yapay sınama geçti.","",
        f"P471'deki 26 eski bağdan {pr['kept']} tanesi korundu. Toplam {pr['matched']}/27 tam uyum, "
        f"{pr['deferred']} erteleme. İkinci baş için aday bulunmadan yalnız adresleri izlenen {pr['partial']} kayıt "
        f"tam uyumun dışında kaldı. Gerileme {len(pr['lost'])}. Aynı kalan kontrol {pr['controls_same']}/7. "
        f"Eski CALIB {pr['calib']}/2. Beş karşı örnekte {pr['negative_proposed']} öneri. "
        f"Hedefler dışında {len(pr['extra_changed'])} değişiklik var.","",
        "Önceden görülen TRAIN ve ajan taslakları. P471 kontrolleri yalnız kayıtlı izlerden denetlendi. "
        "Bağımsız değerlendirme, eğitim, kalibrasyon, üretim değişikliği ve kapalı TEST yok.","",
        "[Ana tablo](inceleme.tsv) · [Kontroller](kontroller.tsv) · [Dallar](dallar.tsv) · [P471](p471.tsv) · "
        "[Karşılaştırma](karsilastirma.json) · [Denetimler](kontroller.json) · [Sonuç](result.json) · "
        "[Birimler](birimler.jsonl) · [İzler](izler.jsonl) · [Makbuz](receipt.json)",""])
    return "\n".join(lines)
