"""İşaret erişimi, gözlenen sıklık ve çözümlenmemiş koşullar."""
def report(result):
    t=result["totals"]
    rows=result["rows"]
    s=["# P501 · TRAIN ve A3 işaret erişimi","",
       f"{t['sentences']:,} cümlede {t['tokens']:,} kaynak konumunun {t['compared']:,} tanesi karşılaştırıldı.".replace(",","."),
       f"12 gözlem tanımının {t['observed']} tanesi görüldü. Konum bazında uyuşmazlık sayısı {t['mismatches']}.","",
       "## Dört girdi görünümü","",
       "| İşaret | TRAIN | Ön geçiş | Teklif sonrası | A3 | Fark | Belge |",
       "|---|---:|---:|---:|---:|---:|---:|"]
    for r in rows:
        if r["train"] is None:
            continue
        value=r["a3"] if r["a3"] is not None else "—"
        s.append(f"| {r['label']} | {r['train']} | {r['pre']} | {r['post']} | {value} | {r['diff']} | {r['documents']} |")
    s+=["","Çizgi, A3 sözleşmesinde gerekli alanın bulunmadığını gösterir. Sıfır, ölçülebilen fakat görülmeyen bir işarettir.",
        f"En az bir gözlem bulunan konum sayısı {t['any_signal']}. Yüzeyin ötesinde gözlem bulunan konum sayısı {t['beyond_a3']}. "
        f"Girdi {t['documents']} belge ve {t['contents']} farklı içerik imzası taşıyor.","",
        "## Kural kapsamı","",
        f"{t['features']} işaretin {t['unresolved_features']} tanesi sözdizimsel veya anlamsal kanıt istiyor. "
        f"Bunlardan {t['referenced']} tanesinin adı incelenen eski kodda geçiyor. Bu sayı otomatik üretim kanıtı sağlamıyor.",
        f"{t['branches']} dalın {t['with_observable']} tanesinde en az bir dar gözlem tanımı var. "
        f"Bütün koşulları yalnız bu tanımlarla karşılanan dal sayısı {t['all_observable']}.","",
        f"P500’ün 423 bağlantısında solda ölçülebilen {t['left_available']} konumun {t['left_plural']} tanesinde "
        "tüm yollar dar ad çoğulu koşulunu destekledi. Bir çoğul yolun varlığı bu koşul için yeterli değildir.","",
        "## Karşılaştırma alanı",""]
    for name,n in sorted(t["counts"].items()):
        s.append(f"- {name} · {n}")
    s+=["","[98 işaret](isaretler_98.tsv) · [62 dal](dallar_62.tsv) · [Farklar](uyusmazlik.tsv) · "
        "[P500 bağlantıları](p500_423.tsv) · [Bit sırası](girdiler.json)","",
        "Aynı TRAIN metni ve donmuş aday önbelleği ile sözleşme denetimi yapıldı. "
        "Üretim modeli puanlanmadı. Eğitim, kalibrasyon, kapalı TEST veya bağımsız doğruluk ölçümü yok."]
    return "\n".join(s)+"\n"
