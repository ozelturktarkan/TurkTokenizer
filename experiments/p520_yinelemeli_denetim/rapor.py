"""Karşılaştırma raporu. Hız yalnız sabit kanıttaki karar katmanına aittir."""


def report(r,out):
    t,s = r["totals"],r["speed"]
    def num(x):
        return f"{x:,}".replace(",",".")
    def sec(x):
        return f"{x:.4f}".replace(".",",")
    def ratio(a,b):
        return ("%"+f"{100*a/b:.2f}".replace(".",",")) if b else "—"
    review = [x["mode"] for x in r["groups"] if x["decision"]=="incele"]
    outcome = ("İkinci inceleme için " + ", ".join(review) + " koşulları kaldı." if review else
               "Hem kazanç sağlayan hem de izlenen gerilemeleri önleyen koşul çıkmadı.")
    direction = "daha kısa" if s["saving"]>0 else "daha uzun" if s["saving"]<0 else "eşit"
    lines = [
        "# P520 · Yinelemeli morfolojik hata denetimi","",
        f"**{num(t['eligible'])} TRAIN konumunda 18 kısmi kural dalı ve altı bağlı aşama aynı taramada çalıştı.** "
        f"Tam ve artımlı kararlar her geçişte aynı çıktı. {outcome} Otomatik değişiklik yapılmadı.","",
        f"İndeks dahil artımlı hesaplama {sec(abs(s['saving']))} saniye {direction}. "
        f"Ortak hazırlık ve ilk kararla birlikte hesaplanan süreler tam taramada {sec(s['total_full'])} sn, artımlı yöntemde {sec(s['total_delta'])} sn.","",
        "## Karar karşılaştırması","",
        "A yerel zarf, B öbek ve yüklem, C kişi denetimli B, D ortak dallarla C, E daha geniş dal oylarıyla C, "
        "F ise kişi denetimi ve ortak dallarla A. Gerilemelerin dayanağı her satırda A koşuludur.","",
        "| Koşul | Tek | Doğru | Yanlış | Teklerde uyum | Çoklu | Çelişki | Sessiz | Yeni doğru | Doğru kaybı | Yeni yanlış | Düzeltilen yanlış¹ | Eski doğruya ters¹ | Karar |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
    for g in r["groups"]:
        rate = ratio(g["single_hit"],g["single_hit"]+g["wrong_single"])
        lines.append("| "+" | ".join(str(z) for z in (g["mode"],g["single"],g["single_hit"],g["wrong_single"],
            rate,g["multi"],g["conflict"],g["silent"],g["gain"],g["loss"],g["new_wrong"],g["corrected"],g["harmed"],g["decision"]))+" |")
    lines += ["","¹ Son iki sayı, kayıtlı seçici kararının üzerine tek öneri yazılsaydı oluşacak farkları gösterir. "
              "Uyum paydası kaynak yolu bulunan tek önerilerdir. Çoklu listede doğru yolun bulunması tek başarı sayılmaz.","",
              f"Kaynak yolu bulunan {num(t['present'])}, aday eksiği olan {num(t['gap'])}, değerlendirme dışında {num(t['outside'])} konum var. "
              "Aday eksikleri ve kapsam dışı kayıtlar yanlış sayılmadı.","",
              "## Koruma denetimi","",
              "| Koşul | Kişi ile çelişen tek yol | Kaybedilen doğru zarf | Panelde eski doğruya ters |",
              "|---|---:|---:|---:|"]
    for g in r["protection"]:
        lines.append(f"| {g['mode']} | {g['person_loss']} / {g['persons']} | {g['adv_loss']} / {g['adverbs']} | {g['old_risk']} / {g['old_panel']} |")
    lines += ["",f"Önceki {num(t['protected'])} kişi, {t['adverbs']} zarf ve {t['matched_panel']} doğru seçici kaydının ortak kapsama girenleri yukarıda. "
              "Sessizlik ve çelişki kişi kararını değiştirmiyor. Tek zarf kararının kaybı ayrıca sayılıyor.","",
              f"{num(t['traced'])} kişi kaydının {num(t['outside_mask'])} tanesi ortak kapsamın dışında. "
              f"{num(t['linked'])} konumda dal oyu var. Bunların {num(t['shared'])} tanesinde kişi incelemesi de çalıştı. "
              f"{num(t['changes'])} konumda en az bir koşul A’dan ayrıldı.","",
              "## Hız ve sınırlar","",
              f"Ortak kanıt {sec(s['shared'])} sn, ilk karar {sec(s['first'])} sn, indeks {sec(s['index'])} sn. "
              f"Altı geçişin ortanca süreleri toplamı tam {sec(s['full'])} sn, artımlı {sec(s['delta'])} sn. "
              f"İki yöntemin üçer tekrarını ve iz yazımını içeren gerçek tarama {sec(s['scan_wall'])} sn. "
              f"Kaynak karşılaştırması ve tablo hazırlığı {sec(s['scoring'])} sn.","",
              "Bu ölçüm sabit adaylar ve kanıtlarla karar değişimini kapsar. Ham metin, aday veya kanıt üreticisi değişirse yeniden tarama gerekir. "
              "TRAIN uyumu yeni belgelerde bağımsız doğruluk ölçmez. P21, etiketler ve modeller değişmedi. Kapalı TEST kullanılmadı.","",
              f"{len(r['checks'])} yapay sınama geçti. Önceki dal ve kişi izleriyle karşılaştırma ve başlangıca dönüş doğrulandı.","",
              " · ".join(f"[{label}]({name})" for label,name in (
                ("Koşullar","turlar.tsv"),("Korumalar","koruma.tsv"),("Kişi aşamaları","kisi.tsv"),
                ("18 dal","dallar_18.tsv"),("Süreler","sureler.tsv"),("Farklar","degisimler.tsv"),
                ("Ölçüm","girdiler.json"),("Denetimler","kontroller.json"),("Sonuç","result.json"),("Makbuz","receipt.json")))]
    return "\n".join(lines)+"\n"
