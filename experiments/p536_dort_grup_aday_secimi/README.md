# P536 · Dört grupta aday seçimi

[P535 incelemesi](../p535_aday_yolu_ve_baglam/KOSU-INCELEMESI.md) iki dalda 363 açık konum saptadı. Bu yerel deneyde dört grubun her biri ayrı, ardından iki ortak eşikle aynı taramada karşılaştırılır. [Yöntem](YONTEM.md) hangi kanıtların arandığını açıklar.

## Kullanım

1. Windows’ta [BASLAT.cmd](BASLAT.cmd) dosyasını çalıştır. Projenin mevcut yerel Python ortamını kullanır.
2. [status.json](status.json) durumunu ve `runs/<kimlik>/run.log` günlüğünü izle. Tamamlanmış, özeti doğrulanmış bir tarama varsa aynı hazırlıkla devam edildiğinde izler yeniden kullanılır.
3. `COMPLETE` durumunda bu dizindeki `SONUC.md` raporunu aç. `FAILED` durumunda koşu kimliği ve günlükteki son hata inceleme için yeterlidir.

## Sonuçları okuma

- `aday_denetimi_363.tsv` her konumun kaynak yolunu, hangi kanıtla önerildiğini, seçilip seçilmediğini ve son kararın gerekçesini verir. `yol_ozeti.tsv` dört grubun özetidir.
- `hedefler.tsv` sekiz koşulda kazanımı, kaybı ve toplam eşleşmeyi gösterir. `koruma_6884.tsv` koruma grubunun adreslerini ve seçimlerini içerir.
- `kazanimlar.tsv`, `kayiplar.tsv`, `farkli_yanlis.tsv` ve `odak_disi_degisimler.tsv` ortak koşulun etkilerini ayırır. `tum_degisimler.tsv` bütün karşılaştırmaları kapsar.
- `odak_acik.tsv` ilk 363 konumdan çözülemeyenleri verir. `acik_kalan.tsv` bunlara ortak koşulun varsa yeni kayıplarını ekler.
- `kontroller.json`, `result.json`, `receipt.json` ile tarama ve çıktılar denetlenir.

Yalnız yerel TRAIN kayıtları kullanılır. P21, etiketler, modeller ve üretim seçimi korunur. Eğitim, kalibrasyon ve bağımsız değerlendirme yapılmaz.
