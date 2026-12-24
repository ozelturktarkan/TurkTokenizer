"""TRAIN üzerinde öneri ve maliyet tablosu."""


def report(result):
    t=result["totals"]
    c=result["comparison"]
    e=c["effects"][-1]
    end=result["rows"][-1]
    p=c["links"]
    sec=c["seconds"]
    lines=[
        "# P502 · Ortak işaretler ve maliyet","",
        f"{t['sentences']} TRAIN cümlesindeki {t['tokens']} kaynak konumundan {t['compared']} konum karşılaştırıldı. "
        f"{t['stored']} konumda en az bir dal için biçim kanıtı kaydedildi.","",
        f"Ortak uzlaşıdan tek aday ve bağlam koşuluna geçildiğinde {e['gain']} yeni kaynak desteği, "
        f"{e['loss']} kayıp, {e['one_many']} tekten çokluya geçiş ve {e['new_conflict']} yeni çelişki var. "
        f"{e['new_wrong']} yeni yanlış tek öneri çıktı.","",
        "## Tekil konumlar","",
        "| Koşul | Öneri | Tek | Çoklu | Çelişki | Kaynak erişilir | Destek | Doğru tek | Yanlış tek | Aday eksik | Diğer |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for r in result["rows"]:
        lines.append("| {mode} | {active} | {single} | {multi} | {conflict} | {present} | {hit} | {single_hit} | "
                     "{wrong_single} | {gap} | {outside} |".format(**r))
    lines+=["",
        f"Uygun konumların {t['present']} tanesinde kaynak yolu mevcut. {t['gap']} konumda eksik, "
        f"{t['outside']} konumda bu karşılaştırma yapılamıyor. Destek, kaynak yolunun öneri kümesinde bulunmasıdır. "
        "Çelişkide öneri ertelenir. Çoklu kümede desteğin bulunması tekil seçim başarısı göstermez.","",
        "## Önceki kayıtlarla karşılaştırma","",
        f"P496 ve P498’in {t['prior_panel']} ayrı öneri adresinden {t['prior_aligned']} tanesi aynı yazımla uygun. "
        "Eski grubun dışında kalan önerilerin kaynağa aykırı olanları ayrıca sayıldı.","",
        "| Koşul | Önceki grup dışında | Dışarıda yanlış tek | Kayıtlı seçiciyle kıyaslanan tek | Olası düzeltme | Olası bozulma |",
        "|---|---:|---:|---:|---:|---:|"]
    for r in result["rows"]:
        lines.append("| {mode} | {off_panel} | {off_wrong} | {selector} | {corrected} | {harmed} |".format(**r))
    lines+=["",
        "P435’te hem seçici kararı hem de erişilir kaynak yolu bulunan konumlarda tek öneri onun yerine geçseydi "
        "oluşacak fark gösteriliyor. A2 kabulü ölçülmedi.","",
        f"P500’ün {p['total']} sol ucunda {p['consensus']} çoğul uzlaşısı var. K05.4 için {p['possible']} olası "
        f"biçim bulundu. Aynı sağ adrese uzlaşıyla {p['same_strict']}, tek aday kanıtıyla {p['same']} bağ kuruldu. "
        f"Son grupta sol kaynak yolu erişilir {p['present']} konumun {p['hit']} tanesi desteklendi. Sağ uç doğruluğu bu sayıya girmiyor.","",
        f"55 yazım ve aday kontrolü ayrıldı. İzlenen diğer 23 konumun {t['monitored_active']} tanesinde son koşul "
        "öneri veya çelişki üretti.","",
        "## Yerel maliyet ve karar","",
        f"Tarama {sec['wall']:.3f} s duvar süresi, {sec['cpu']:.3f} s işlemci süresi aldı. "
        f"Hazırlık ve önbellek {sec['cache']:.3f} s, biçim {sec['forms']:.3f} s, bağlam {sec['links']:.3f} s, "
        f"birleştirme {sec['merge']:.3f} s. İz sonrası karşılaştırma yaklaşık {sec['comparison']:.3f} s. "
        "Bu süreler yerel toplu taramaya aittir. Üretimde istek başına gecikme ölçülmedi.","",
        ("Kayıp, yeni yanlış tek öneri, çelişki veya eski doğru öneriye risk var. Belirsiz durumları açık tut."
         if e["loss"] or e["new_wrong"] or end["conflict"] or end["harmed"] else
         "Bu karşılaştırmada ek risk işareti görülmedi. Genelleme sınaması yine gerekli."),"",
        "Dallar için kısmi bağlam varsayımları kullanıldı. Bu bir ajan taslağı ve geliştirme incelemesidir. "
        "P21, adaylar ve etiketler korundu. Model puanı, eğitim, kalibrasyon, üretim değişikliği ve kapalı TEST kullanımı yok.","",
        "[Koşullar](kosullar.tsv) · [18 dal](dallar_18.tsv) · [Geçişler](etki.tsv) · [Konumlar](degisim.tsv) · "
        "[Kontroller](koruma.tsv) · [Maliyet](girdiler.json) · [Makbuz](receipt.json)",""]
    return "\n".join(lines)
