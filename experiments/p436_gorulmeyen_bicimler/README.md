# TürkTokenizer · P436

P435'in kayıtlı TRAIN konumları üzerinden P21'in iç geliştirmede ilk kez karşılaştığı yüzey, kök ve morfolojik yol sınıflarını inceler. İç öğrenme bölümünü, kullanılan ek öğretim örneklerini ve sözlüğü ayrı izler. [Yöntem](YONTEM.md) ve [hazırlık makbuzu](preparation.json) girdileri belirler.

[BASLAT.cmd](BASLAT.cmd) yerel Python ortamında salt denetim yapar. [Durum](status.json), son koşu (yerel kayıt) ve [sonuç](SONUC.md) dosyaları üzerinden izlenebilir. run.log ve receipt.json koşu dizinindedir. Aynı hazırlığın tamamlanmış kaydını yinelemez. [Çıktı denetimi](kosu_denetimi.py) kayıtları karşılaştırır.

Bu işlem model eğitmez, kalibrasyon yapmaz ve yeni puan üretmez. P21 seçimi, sözlük, adaylar ve etiketler sabit. Kapalı TEST açılmaz.
