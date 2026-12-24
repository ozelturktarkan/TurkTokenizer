# P533 · Kök, tür ve hâl

[BASLAT.cmd](BASLAT.cmd) dosyasını bir kez çalıştır. Yerel CPU’da 78 yapay sınama ve 295.907 uygun TRAIN konumunda tek karar taraması yapılır. P532 seçimleri aynı cümlelerde yeniden hesaplanır. Önce kararlar kaydedilir, ardından kaynak etiketleriyle karşılaştırılır.

| P532 ile kaynak arasındaki fark | K02.2 | K04.2 | Toplam |
|---|---:|---:|---:|
| Farklı kök, eksiz kaynak yolu | 94 | 41 | 135 |
| Farklı kök, ekli kaynak yolu | 130 | 55 | 185 |
| Aynı kökte tür | 26 | 13 | 39 |
| Aynı kök ve türde ek zinciri | 0 | 122 | 122 |
| **Toplam** | **250** | **231** | **481** |

Bunlar koşu öncesi sayılardır. 6.766 eşleşmenin 5.329’u yeni kurallara açık, 1.437’si sabit. Aynı iki dalda doğru adayı eksik olan 18 tek öneri de işlenir. Bunlardaki değişim puan dışında sayılır. 373 açık gelecek zamanı ve sıfat-fiil konumu ayrı kontroldedir.

- [Durum](status.json) hazırlıkta READY, koşuda RUNNING ve son denetim geçince COMPLETE olur. Günlük `runs/<koşu>/run.log` içinde tutulur. `LATEST_RUN.txt` koşu dizinini belirtir.
- Bittiğinde `SONUC.md` ve `LATEST_COMPLETE.txt` yayımlanır. `dort_grup.tsv`, `odak_481.tsv`, `koruma_6766.tsv` ve `gelecek_373.tsv` yedi koşulun karşılaştırmasını içerir.
- Ortak koşulun kazandığı, kaybettiği, farklı bir yanlış seçtiği ve eşit kanıtla önceki yolu koruduğu adresler ayrı dosyalara yazılır. `acik_kalan.tsv` iki daldaki yeni kayıpları da içerir.
- FAILED durumunda hata günlükte kalır. Aynı hazırlıkla yeniden açıldığında doğrulanmış tarama kaydı varsa ölçümden devam eder. Makbuz varsa kayıtları doğrular.

[Yöntem](YONTEM.md) · [Hazırlık](preparation.json) · [P532 incelemesi](../p532_gelecek_karar_denetimi/KOSU-INCELEMESI.md)

Yalnız TRAIN üzerinde geliştirme ve regresyon denetimi. Ağ, eğitim, kalibrasyon, DEV ve kapalı TEST kullanılmaz. P21 sözlüğü, adayları, etiketler ve üretim davranışı korunur.
