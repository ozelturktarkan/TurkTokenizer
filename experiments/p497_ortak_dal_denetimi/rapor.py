"""P497 raporunda bağlantı, adres ve yol paydalarını ayrı tut."""


def report(result):
    t=result["totals"]
    states=t["states"]
    links=t["link_status"]
    s=["# P497 · 26 eski dalın ortak denetimi","",
       f"26 dalın {t['observed']} tanesi için kayıt bulundu. TRAIN bölümünde {t['train']} hedefin "
       f"{t['single']} tanesinde tek, {t['multiple']} tanesinde birden çok ortak yol var. "
       f"Ayrı kayıtlardaki dolu öneriler {states.get('çelişki',0)} hedefte ayrıştı.",
       "",
       "Bu sayım eski denemelerin aday uyumunu gösterir. Aynı sözcük için farklı görevler ölçülmüş olabilir. "
       "Yeni model doğruluğu veya doğrulanmış kural sayısı olarak kullanılamaz.",
       "",
       "## Kayıt birimleri","",
       "P475’in 539 satırındaki 310 ana adres için 349 eski kayıt alındı. 44 ikilemede ikinci sözcükler de "
       "ayrıldığında 393 iz var. Dört CALIB çiftinin sekiz sözcüğü ana TRAIN sonuçlarından ayrı tutuldu.",
       "",
       "| TRAIN hedeflerinin durumu | Adet |","|---|---:|"]
    for name,n in sorted(states.items()):
        s.append(f"| {name} | {n} |")
    s.extend(["",
        f"P496 ile adresi ve yazımı ortak {t['compared']} hedef var. Her iki tarafta öneri bulunanlardan "
        f"{t['overlap'].get('aynı',0)} tanesi aynı, {t['overlap'].get('ortak',0)} tanesi kısmen örtüşüyor, "
        f"{t['overlap'].get('ayrık',0)} tanesinde ortak yol yok. Önerisiz taraf uyum olarak sayılmadı.",
        "",
        "## Bağlantı denetimi","",
        f"3.532 P441 bağlantısının {t['with_pairs']} tanesinde iki uç birlikte P416 biçimlerini destekliyor. "
        f"{t['pair_count']} eski aday çiftinin {t['rejected_pairs']} tanesi iki koşulu birlikte geçemedi. "
        f"{t['with_plural']} bağlantıda K05.4 çoğul ve ilgi biçimi görüldü. Sahip sayısı kanıtlanmış sayılmadı.",
        "",
        "| Ek önerilerle bağ karşılaştırması | Bağ |","|---|---:|"])
    for name,n in sorted(links.items()):
        s.append(f"| {name} | {n} |")
    s.extend(["","## Dal dökümü","",
        "| Dal | Birim | TRAIN | Yol desteği | Çoklu | Bağ | Eksik veya uyumsuz yol | CALIB |",
        "|---|---|---:|---:|---:|---:|---:|---:|"])
    for row in result["comparison"]["branches"]:
        s.append("| "+" | ".join(str(row[f]) for f in ("code","unit","train","nonempty","multi","relation","invalid","calib"))+" |")
    s.extend(["",
        "K18.1 ve K18.2 için yalnız ilişki ölçülür. K03.1, K03.2 ve K05.4 aynı bağlantıları farklı açılardan sayar. "
        "K05.1–3 ve K19.2–3 seçenekleri birbirine eklenmez.",
        "",
        f"{len(result['checks'])} yapay sınama geçti. P496’daki 10 çoklu adres, altı açık ilişki ve 60 varlık kontrolü "
        "korundu. Üç yazım ve 52 eski aday eksiği ayrı. Model, P21 ve etiketler sabit. Eğitim, kalibrasyon ve kapalı TEST yok.",
        "",
        "[26 dal](dallar.tsv) · [Adresler](adresler.tsv) · [Uyarılar](uyarilar.tsv) · [Kesişimler](kesisimler.tsv) · "
        "[Bağlantılar](bag_kontrol.tsv) · [Koruma](koruma.tsv) · [Ölçümler](result.json) · [Makbuz](receipt.json)"])
    return "\n".join(s)+"\n"
