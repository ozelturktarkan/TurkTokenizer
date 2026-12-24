def report(result):
    def fmt(v):
        return f"{v:,}".replace(",",".")
    groups=result["groups"]
    def rate(v,n):
        return f"%{100*v/n:.3f}".replace(".",",") if n else "—"
    def loss(v):
        return "—" if v is None else f"{v:.6f}".replace(".",",")
    p=groups["assessment"]
    lines=["# P543 · İki A3 kolunun iç değerlendirmesi","",
        f"İç değerlendirmede {fmt(p['n'])} örnekte A kolu {fmt(p['a'])}, B kolu {fmt(p['b'])} eşleşme verdi. "
        f"B kolunda {p['gain']} kazanım, {p['lost']} kayıp ve {p['net']:+d} net değişim var.",
        f"Belge bazında {p['doc_gain']} belgede net artış, {p['doc_loss']} belgede net düşüş var. "
        f"Üç rolde A ile eski P21 iç ağırlıkları arasında {result['totals']['differences_vs_inner']} seçim farkı ölçüldü.",
        "A2 eğitilmedi. Üretim ayarları ve P21 sabit kaldı. Otomatik seçim yapılmadı.","",
        "## Tam yol eşleşmeleri","",
        "| Grup | Konum | A | B | B kazancı | B kaybı | A ortalama log kaybı | B ortalama log kaybı |",
        "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for code,label in (("assessment","İç değerlendirme"),("assessment/iki işaret","İki işaret"),
                       ("assessment/madan_bicimi","-madan / -meden"),("assessment/ca_bicimi","-CA"),
                       ("assessment/işaretsiz","İşaretsiz"),("assessment/yeni yazım","Yeni yazım"),
                       ("assessment/yeni kök","Sözlükteki yeni kök"),("fit","A2 öğrenme rolü"),
                       ("threshold","Eşik rolü"),("panel/lost","83 eski kayıp"),
                       ("panel/gain","17 eski kazanım"),("panel/işaretli","100 kontrol içinde işaretli"),
                       ("panel/işaretsiz","100 kontrol içinde işaretsiz"),("panel/çok aday","Ortak çok adaylı kontrol")):
        row=groups[code]
        n=row["n"]
        lines.append(f"| {label} | {fmt(n)} | {rate(row['a'],n)} | {rate(row['b'],n)} | {row['gain']} | "
                    f"{row['lost']} | {loss(row['nll_A'])} | {loss(row['nll_B'])} |")
    lines.extend(["","Kazanım, A kaynakla uyuşmazken B’nin kaynakla eşleşmesidir. Kayıp bunun tersidir. "
        "83 ve 17 sayıları önceki seçici ile P541 kuralının ayrıştığı iki kontrol grubunu ifade eder. "
        "Bu gruplar mevcut rollerde yer alır. Toplama ikinci kez eklenmez. 209 tek aday ayrı tutuldu.","",
        "Adayı erişilebilir çoklu örneklerde A3 seçimi ölçüldü. Kapalı TEST açılmadı. "
        "Aday eksiği, kabul doğruluğu, BPE ve dil modeli başarımı hakkında bu sonuçlardan çıkarım yapılamaz. "
        "Karşılaştırma daha önce kullanılmış iç verilerle sınırlıdır.","",
        "## Model kayıtları",""])
    for k,m in result["arms"].items():
        metric=m["metrics"]
        lines.append(f"- {k} kolunda {m['extra_columns']} ek sütun ve {metric['iterations']} yineleme var. "
            f"Optimizasyon {metric['seconds']:.1f} saniye sürdü. [Model kaydı]({k}/manifest.json)")
    lines.extend(["","Aynı kabul riski karşılaştırması için her seçiciye bağlı ayrı bir A2 gerekir. "
        "Eski kapı bu modellere aktarılmadı.","","## Ayrıntılar",""])
    for f in ("kontrol_100.tsv","panel_908.tsv","karsilastirma.tsv","belgeler.tsv","kararlar.tsv.gz",
              "a2_plani.json","result.json","receipt.json"):
        lines.append(f"- [{f}]({f})")
    return "\n".join(lines)+"\n"
