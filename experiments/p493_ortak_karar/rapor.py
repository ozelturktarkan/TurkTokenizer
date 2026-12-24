"""Eski sonuçların taşınmasını ve güncel kuralın desteğini karıştırmadan raporla."""
def report(result):
    t=result["totals"]
    v=t["var"]
    f=t["focus"]
    readings=t["readings"]
    forms=t["forms"]
    prior=t["former_readings"]
    lines=[
        "# P493 · Ortak karar denetimi","",
        f"**6.887 izde önceki yol kümesinden farklı {t['changes']} kayıt var.** "
        f"218 sorudaki {f['kept']} öneri yeniden üretildi. "
        f"60 varlık adresinde {v['kept']} eski öneri yeniden üretildi, {v['empty']} adres yine ertelendi.",
        "",f"{len(result['checks'])} yapay sınama geçti. Önceki öneriler yalnız karşılaştırmada kullanıldı.",
        "","## Önceki yol kümeleriyle karşılaştırma","",
        "| Kapsam | Toplam | Aynı öneri | İki erteleme | Kayıp | Farklı öneri | Yeni öneri |",
        "|---|---:|---:|---:|---:|---:|---:|"]
    for label,name in (("Tüm sorular","questions"),("Kaynak farkları","focus"),("Kaynak kontrolleri","controls"),
                       ("Soru dışı paket önerileri","outside"),("Varlık ve hareket","var"),("Eski çekim","former")):
        c=t[name]
        lines.append(f"| {label} | {c['n']} | {c['kept']} | {c['empty']} | {c['lost']} | {c['different']} | {c['added']} |")
    lines+=["","Alt gruplar kesişir. 60 adresin yedisi paketlerde de bulunur. Boş kalan iki karar destek sayılmaz.",
        "","## 218 soru ve kaynak kontrolü","",
        f"197 adresteki 218 soruda {forms.get('tek',0)} tek yol, {forms.get('yalnız son etiket',0)} son etiket çifti, "
        f"{forms.get('diğer çoklu',0)} başka çoklu öneri ve {forms.get('erteleme',0)} erteleme var. "
        f"122 kontrolde kaynakla kesişmeyen {t['source_opposed']} öneri bulundu. "
        f"24 çiftin {t['inconsistent']} tanesinde öneriler ayrılıyor.",
        "","[389 soru](inceleme.tsv) · [Kontroller](kaynak_kontrol.tsv) · [Çoklu yollar](coklu.tsv) · "
        "[Çiftler](ciftler.tsv) · [Açık ilişkiler](acik.tsv) · [Eski rakipler](rakipler.tsv)",
        "","## Varlık ve hareket","",
        f"60 adreste {readings.get('varlık',0)} varlık, {readings.get('hareket',0)} hareket ve "
        f"{readings.get('ertele',0)} erteleme var. {t['multiple']} adreste birden fazla P21 yolu kaldı. "
        f"P489’un 13 ek çekim önerisi için dağılım {prior.get('varlık',0)} varlık, {prior.get('hareket',0)} hareket "
        f"ve {prior.get('ertele',0)} erteleme.",
        "",f"{t['conflicts']} izde çözülemeyen yönelme, çelişki veya farklı genel öneri kaydedildi. "
        "Önceki seçimden sapmalar ile aynı bağlamdaki kural ayrılıkları ayrı dosyalarda gösterilir.",
        "","[Varlık kararları](varlik.tsv) · [13 eski çekim](eski_cekim.tsv) · [Değişimler](degisimler.tsv) · "
        "[Kural ayrılıkları](cakismalar.tsv) · [Soru dışı öneriler](yan_etkiler.tsv)",
        "","Ajan taslağı. Aynı TRAIN kayıtlarını yeniden üretmek bağımsız doğruluk ölçmez. "
        "İki doğal hareket örneği de “varmıştı” biçimindedir. P21, etiketler ve üretim sabittir. "
        "Eğitim, kalibrasyon ve kapalı TEST kullanımı yok.",""]
    return "\n".join(lines)
