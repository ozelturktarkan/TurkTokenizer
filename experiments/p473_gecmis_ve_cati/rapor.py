"""Adres, morfolojik yol ve zaman örtüşmesini ayrı raporla."""


def report(result):
    t = result["totals"]
    m,p,o,pr = t["main"],t["past"],t["overlap"],t["previous"]
    lines = [
        "# P473 · Geçmiş olay ve çatı","",
        f"**{m['match']}/30 tam ilişki uyumu.** Görev {m['role']}/30, ilk adres {m['linked']}/30. "
        f"{m['conflict']} uyuşmazlık, {m['deferred']} erteleme. "
        f"{m['links_available']} uyumda işaretlenen her bağ adresinin en az bir adayı var.","",
        "## Dallar","",
        "| Dal | Görev | İlk adres | İlişki | İlgili ek mevcut | İlişki ve yol | Tercih | Tek hedef yolu |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for code,name in (("K09.4","Geçmiş"),("K17.1","Ettirgen"),("K17.2","Edilgen"),("K17.3","Dönüşlü")):
        v = t["branches"][code]
        lines.append(f"| {code} {name} | {v['role']}/{v['total']} | {v['linked']} | {v['match']} | "
                     f"{v['tag_available']} | {v['supported']} | {v['preferred_pair']}/{v['eligible']} | {v['unique']} |")
    lines.extend(["",
        "İlişki için işlev, kişi ve beklenen adresler birlikte aranır. Tercihin paydasına yalnız önceden atanmış "
        "ve P21’de bulunan fiziksel yollar girer. Çatı eki bulunması tek başına görev uyumu sağlamaz.","",
        "## Örtüşme ve kontroller","",
        f"21 geçmiş olayda {p['past_found']} geçmiş önerisi, {p['past_pair']} geçmiş yol uyumu var. "
        f"Çatıyla örtüşen 15 konumda aynı tercih yolunda iki kararın ve ilişkinin birlikte uyumu {o['joint']}/15. "
        f"Diğer dokuz ana konumda {t['unexpected_past']} geçmiş önerisi. On karşı örnekte {t['false_positives']} öneri.",""])
    for v in result["rows"]:
        if v["technical"]:
            lines.extend([f"“{v['raw']}” için dönüşlü bağlam {'eşleşti' if v['match'] else 'eşleşmedi'}. "
                          f"Dönüşlü ek adayı {'var' if v['tag_available'] else 'yok'}. "
                          f"Önceki teknik yol {'mevcut' if v['technical_present'] else 'eksik'}. "
                          "Edilgen yol dönüşlü başarıya sayılmaz.",""])
    lines.extend([f"Hedefler dışında {t['extra']} öneri var. {len(result['checks'])} yapay sınama geçti.","",
        "## P472 karşılaştırması","",
        f"31 eski eşleşmenin {pr['kept']} tanesi korundu. {pr['fixed']} yeni eşleşmeyle toplam {pr['matched']}/34. "
        f"Gerileme {len(pr['lost'])}. Yalnız ilgi yüzeyinden izlenen {pr['partial']} bağ tam uyuma katılmadı. "
        f"K16.2 kontrolünde {pr['future']}/9 uyum, eski sekiz eşleşmeden {pr['future_kept']} korundu. "
        f"Altı karşı örnekte {pr['negative_proposed']} öneri. Hedef dışı öneri sayısı 28’den "
        f"{pr['extra_after']} düzeyine geldi. Değişen ek iz sayısı {len(pr['extra_changed'])}.","",
        "Önceden incelenen TRAIN ve ajan taslakları kullanıldı. Bağımsız değerlendirme, eğitim, kalibrasyon, "
        "üretim değişikliği veya kapalı TEST yok.","",
        "[Ana tablo](inceleme.tsv) · [Kontroller](kontroller.tsv) · [Dallar](dallar.tsv) · [P472](p472.tsv) · "
        "[Karşılaştırma](karsilastirma.json) · [Denetimler](kontroller.json) · [Sonuç](result.json) · "
        "[Birimler](birimler.jsonl) · [İzler](izler.jsonl) · [Makbuz](receipt.json)",""])
    return "\n".join(lines)
