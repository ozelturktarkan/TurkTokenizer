"""İki farklı BPE tabanının ölçülerini birbirine dönüştürme."""
def number(x,n=4):
    return f"{x:.{n}f}".replace(".",",")


def signed(x):
    return f"{x:+.4f}".replace(".",",")


def render(lm,qa=None):
    p=lm["news"]
    test=p["rc2_bpe"]
    verdict={"RC2":"RC2 daha düşük kayıp verdi.","BPE":"Düz BPE daha düşük kayıp verdi.",
             None:"Üç tohum ve belge aralığı birlikte kesin bir yön göstermedi."}
    lines=["# P609 · TürkTokenizer v0.2.0-rc.2 ve BPE",""]
    if qa is None:
        lines+=["**Ara sonuç. P129 soru karşılaştırması henüz tamamlanmadı.**",""]
    else:
        q=qa["comparisons"]["plain"]
        a=qa["scores"]
        lines += [f'**P129 soru doğruluğu** · RC2 destekli model %{number(100*a["rc2"]["ood"])} · '
                  f'sade Qwen BPE %{number(100*a["plain"]["ood"])} · fark {signed(100*q["delta"])} yüzde puan.',""]
    lines += [f'**P200 metin devamı** · Haberlerde RC2’nin düz BPE’ye göre göreli kayıp azalması '
              f'%{signed(test["gain_percent"])}. {verdict[test["winner"]]}',"",
              "## Gerçek token dizileriyle devam tahmini · P200","",
              "Daha düşük bit/bayt daha iyi. Göreli kazanç, BPE kaybından RC2 kaybı çıkarılıp BPE kaybına bölünerek hesaplandı. Pozitif değer RC2 lehine.","",
              "| Haberler | RC2 bit/bayt | Düz BPE | P185 | RC2 − BPE |",
              "|---|---:|---:|---:|---:|"]
    for r in p["rows"]+[dict(seed="Ortalama",**p["means"])]:
        lines.append(f'| {r["seed"]} | {number(r["RC2"])} | {number(r["BPE"])} | {number(r["P185"])} | {signed(r["RC2"]-r["BPE"])} |')
    lines+=["","| Panel ve fark | Bit/bayt | %95 belge aralığı | İlk kol lehine | Göreli kazanç |",
            "|---|---:|---|---:|---:|"]
    for name,r in (("Haber · RC2 − BPE",test),("Haber · P185 − BPE",p["p185_bpe"]),
                   ("Haber · RC2 − P185",p["rc2_p185"]),("DEV · RC2 − BPE",lm["dev"]["rc2_bpe"])):
        lo,hi=r["ci95"]
        lines.append(f'| {name} | {signed(r["delta"])} | [{signed(lo)}, {signed(hi)}] | {r["wins"]}/3 | %{signed(r["gain_percent"])} |')
    lines+=["",f'P185’in eski göreli kazancına göre değişim {signed(test["gain_percent"]-p["p185_bpe"]["gain_percent"])} yüzde puan. '
             '512 HTV-News belgesi, 7.868 hedef baytı ve 4.000 eşlenmiş belge örneklemesi kullanıldı. '
             'Yön kararı için üç tohumun da aynı yönde olması ve fark aralığının sıfırı dışlaması gerekiyor.',"",
             "| Girdi | Örnek | RC2 token | BPE token | P185 token | P185’ten farklı dizi | BPE’ye göre token azalması |",
             "|---|---:|---:|---:|---:|---:|---:|"]
    for k,title in (("train","TRAIN"),("dev","DEV"),("news","Haber")):
        x=lm["inputs"][k]
        t=x["tokens"]
        lines.append(f'| {title} | {x["samples"]} | {t["RC2"]} | {t["BPE"]} | {t["P185"]} | {x["changed"]} | %{signed(x["fewer_percent"])} |')
    lines+=["","Sabit P198 mimarisinde 3.072 TRAIN başlangıcı, iki epoch, 384 güncelleme ve 80.834 hedef baytı kullanıldı. "
            "Eşleşen başlangıç ve sıradaki P200 BPE ile P185 kayıtları yeniden kullanıldı. Token sayısı ve tahmin kaybı farklı ölçülerdir.",""]
    if qa is not None:
        names={"rc2":"RC2 seçimi + sabit ilişkiler","plain":"Qwen BPE","graph":"Eski graph","morph":"Eski morph","shuffled":"Eski shuffled"}
        direction={"rc2":"Üç tohum ve aralık RC2 destekli modeli işaret ediyor.",
                   "plain":"Üç tohum ve aralık sade BPE kolunu işaret ediyor.",
                   None:"Üç tohum ve aralık birlikte kesin bir yön göstermedi."}
        lines+=["## Aynı sorularda Qwen3 ve RC2 desteği · P129","",direction[q["direction"]],"",
                "| Kol | IID % | Yeni sözcük % | Sıra % | Bileşim % | OOD % | OOD hata |",
                "|---|---:|---:|---:|---:|---:|---:|"]
        for arm,name in names.items():
            lines.append("| "+name+" | "+" | ".join(number(100*a[arm][k]) for k in ("iid","lexical","order","composition","ood"))+f' | {a[arm]["errors"]} |')
        lines+=["","| Tohum | RC2 doğru | BPE doğru | Kazanım | Kayıp | Fark (puan) |",
                "|---|---:|---:|---:|---:|---:|"]
        for r in q["rows"]:
            lines.append(f'| {r["seed"]} | {r["rc2"]} | {r["reference"]} | {r["gains"]} | {r["losses"]} | {signed(100*r["delta"])} |')
        lines.append(f'| Toplam | {10800-a["rc2"]["errors"]} | {10800-a["plain"]["errors"]} | {q["gains"]} | {q["losses"]} | {signed(100*q["delta"])} |')
        lines+=["","| RC2 destekli kolun farkı | Yüzde puan | %98,33 bağlam aralığı |",
                "|---|---:|---|"]
        for arm,r in qa["comparisons"].items():
            lo,hi=r["ci"]
            lines.append(f'| {names[arm]} | {signed(100*r["delta"])} | [{signed(100*lo)}, {signed(100*hi)}] |')
        c=qa["inputs"]["eval"]
        lines+=["",f'BPE karşısında erişilebilir en yüksek artış {number(100*qa["ceiling_over_plain"])} puan. '
                'P129’un +10 puanlık eski hedefi bu tavanda erişilemez. Sayısal fark ile eski hedefin sağlanması ayrı değerlendirilir.',"",
                f'Değerlendirme bağlamlarında {c.get("MORPH",0)} morfolojik seçim, {c.get("BPE",0)} BPE sözcüğü ve '
                f'{c["changed_words"]} değişen özellik kümesi var. Şema dışı işaret sayısı {c["schema_unknown"]}.',"",
                "Qwen BPE kimlikleri ve P129 ilişki kenarları sabit. Aday birleşimi yerine RC2’nin kabul ettiği yolun tür ve ek bilgisi kullanıldı. "
                "Sade BPE ve diğer eski kollar P129 kayıtlarından geldi. Eski graph ile fark özellik değişimini incelemeye yarar. "
                "Sade BPE farkı, ilişki bilgisinin de bulunduğu sistemin toplam farkıdır.","",
                "OOD, 1.200 bağlamdaki 3.600 sorunun üç sabit tohumda tekrarından oluşur. 10.800 karar bağımsız soru sayısı değildir. "
                "Üç OOD grubu eşit ağırlıklı. 10.000 örneklemede bağlamlar eşlendi. Üç eski kontrol için P129’un Bonferroni düzeltmesi kullanıldı. Eski graph farkı tanısaldır.",""]
    lines+=["## Kapsam","",
            "P129 sentetik soruları ve P200 haberleri daha önce kullanıldı. İki sonuç farklı görev ve BPE tabanlarına aittir. "
            "Aralıklar sabit tohumlarda belge veya bağlam değişimini ölçer. Genel Türkçe başarımı ya da bağımsız test sonucu çıkarılamaz. "
            "Kapalı TEST kullanılmadı. Rust paketi, P21, A1, A2 ve A3 değiştirilmedi.",""]
    return "\n".join(lines)
