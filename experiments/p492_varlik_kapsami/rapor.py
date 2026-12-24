"""Öneri kapsamını, çelişkileri ve doğrudan kaynakları ayrı raporla."""
def report(result):
    t=result["totals"]
    f,g,h,c=t["focus"],t["preserved"],t["former"],t["combined"]
    lines=[
        "# P492 · Yönelmenin kapsamı ve uzak bağlar","",
        f"**13 ertelemenin {f['additions']} tanesine öneri geldi, {f['pending']} konum açık kaldı.** "
        f"Yeni önerilerin {f['exist']} tanesi varlık, {f['arrive']} tanesi hareket yönünde. "
        f"Yönelme ile yarışan {f['blocked']} konum ertelendi.",
        "",f"{len(result['checks'])} yapay sınama geçti. Bu sayılar TRAIN üzerinde öneri kapsamını gösterir.",
        "","## Ertelenen konumlar","",
        "| İnceleme grubu | Adres | Varlık | Hareket | Erteleme | Yönelme engeli |",
        "|---|---:|---:|---:|---:|---:|"]
    for name,d in t["groups"].items():
        lines.append(f"| {name} | {d['n']} | {d['exist']} | {d['arrive']} | {d['pending']} | {d['blocked']} |")
    lines+=["","## Dört kuralın katkısı","",
            "| Kural | Dayanak | Yeni öneri | Tek dayanak | Engellenen |","|---|---:|---:|---:|---:|"]
    for name,d in t["rules"].items():
        lines.append(f"| {name} | {d['hits']} | {d['added']} | {d['only']} | {d['blocked']} |")
    lines+=["","Bir adreste birden fazla kural destek verebilir. Kural satırları toplanmaz.",
        "",f"[Önceki 47 önerinin](korunan_47.tsv) tamamı birleşik listede korundu. "
        f"Yeni kurallar tek başına {g['agree']} aynı yol kümesi, {g['different']} farklı yol kümesi üretti. "
        f"{g['n']-g['agree']-g['different']} adreste yeni öneri yoktu.",
        "",f"Ek grupta P489’un [13 çekim önerisi](eski_cekim.tsv) için birleşik listede "
        f"{h['exist']} varlık, {h['arrive']} hareket ve {h['pending']} erteleme var. "
        f"P491’de açık kalan dördüne {h['additions']} yeni öneri geldi.",
        "",f"60 ayrı adreste {c['exist']} varlık, {c['arrive']} hareket ve {c['pending']} erteleme var. "
        f"{c['multiple']} konumda tek fiziksel yol seçilmedi. Varlık önerisinde ad ve sıfat yolları birlikte kalabilir.",
        "","[Tüm adresler](adresler.tsv) · [Yeni öneriler](oneriler.tsv) · [Ertelemeler](ertelemeler.tsv) · "
        "[Farklı öneriler ve yönelme engelleri](cakismalar.tsv) · [Gruplar](gruplar.tsv)",
        "","## Bağlam işaretleri","",
        f"P491’de yönelme nedeniyle ertelenen dört konumdan {t['released']} tanesine öneri geldi. "
        f"60 adresin {t['warnings']} tanesinde dayanağa ilişkin uyarı, {t['diagnostics']} tanesinde "
        "tek başına karar üretmeyen bir ipucu kaydedildi. [Ayrıntılar](dayanaklar.tsv)",
        "","## Taşınan kontroller","",
        "389 soru, 122 kaynak kontrolü, 24 çift, yedi rakip ve 66 ek paket izi birebir taşındı. "
        "Üç yazım ve 52 eski aday eksikliği ayrı kalır. İki doğal hareket örneği de “varmıştı” biçiminde. "
        "“Vardı” ve “varsa” ile varış sınamaları yapaydır.",
        "","[389 soru](inceleme.tsv) · [Kaynak kontrolleri](kaynak_kontrol.tsv) · [Açık ilişkiler](acik.tsv) · "
        "[Çoklu sorular](coklu.tsv) · [Rakipler](rakipler.tsv) · [Ek izler](yan_etkiler.tsv)",
        "","Ajan taslağı. Bağımsız doğruluk ölçülmedi. P21, etiketler ve üretim değişmedi. "
        "Eğitim, kalibrasyon ve kapalı TEST kullanımı yok.",""]
    return "\n".join(lines)
