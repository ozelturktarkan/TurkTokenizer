"""Yalnız canlı koşuda doğrulanmış eşleşmeleri göster."""
from .hazirla import FILES

def n(x):
    return f"{x:,}".replace(",",".")

def report(obj):
    ev=obj["evaluation"]
    c=ev["counts"]
    ok=c["same"]
    title="Canlı motor P568 ile eşleşti." if ev["exact"] else "Canlı motor ve arşiv arasında fark bulundu."
    lines=["# P571 · P185 ve P568 ortak motoru","",f"**{title}**",
        f"{n(ok['correct'])}/22.021 doğru kabul, {ok['blocks']}/27 engelleme ve "
        f"{c['historical']}/489 tarihsel konum aynı kimliklerle korundu.",
        f"28.450 konumda {n(c['sizes']['diff'])} fark, {n(c['sizes']['loss'])} eski doğru kaybı.",
        "","## Uçtan uca karşılaştırma","",
        "| Sistem | Doğru | Yanlış | Belirsiz | BPE | Bölünmüş |",
        "|---|---:|---:|---:|---:|---:|"]
    fields=("correct","wrong","unknown","bpe","split")
    for k,title in (("P185","P185"),("p568","P568 kayıtlı"),("p571","P571 canlı")):
        lines.append("| "+title+" | "+" | ".join(n(c["states"][k].get(j,0)) for j in fields)+" |")
    lines+=["",f"P185’e göre BPE’den gelen {c['gains']} doğru kabul, BPE’ye dönen {c['blocks']} yanlış kabul, "
            f"{c['losses']} kayıp var. Karşılaştırma tam morfolojik yola göre yapıldı.",
            "","| Veri | Doğru | Yanlış | Belirsiz | BPE | Bölünmüş |","|---|---:|---:|---:|---:|"]
    for dataset,arms in ev["levels"].items():
        lines.append("| "+dataset+" | "+" | ".join(n(arms["p571"][f]) for f in fields)+" |")
    lines+=["","## Korumalar ve motor","",
        f"- {ok['gain']}/46 kazanım ve {ok['recovery']}/42 geri alınan doğru korundu.",
        f"- Panelde {ok['panel']}/515 konum aynı. 489 tarihsel öneri içinde {c['panel_correct']} doğru kabul "
        f"ve aynı kalan {c['external_bpe']} ek BPE kararı var.",
        f"- {n(c['same_sentences'])}/2.497 cümlenin tam çıkış dizisi P568 ile aynı. "
        f"{n(c['slots'])} sözcük birimi ve {n(c['tokens'])} çıktı kimliği işlendi.",
        "- P563 ile eşleşen cümle sayıları "+", ".join(f"{k} {n(v)}/2.497" for k,v in c["arms"].items())+".",
        f"- Toplam cümle işleme süresi {c['seconds']:.1f} saniye. Model yükleme, ön sınama ve sonuç denetimi hariç.",
        "","P185, A ve B metni canlı olarak işler. Yalnız P185’in seçtiği yol kabul edilebilir. A ve B kendi "
        "A2 kapılarını kullanır. Öneri ve çıkış kimlikleri, yollar, aday sırası ve tam metin geri çözümü denetlenir. "
        "P570’in önerileri uygulanmadı. Kararlı P21 ve üretim seçimi değişmedi.",
        "","DEV ve P225 geliştirme ve regresyon verisidir. Eğitim, kalibrasyon, bağımsız başarım ölçümü, "
        "kapalı TEST erişimi veya yayın yapılmadı.","","## Dosyalar",""]
    lines.extend(f"- [{f}]({f})" for f in (*FILES,"receipt.json","run.log") if f!="SONUC.md")
    return "\n".join(lines)+"\n"
