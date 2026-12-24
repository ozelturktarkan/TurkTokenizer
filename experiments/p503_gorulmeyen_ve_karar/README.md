# P503 · Görülmemiş sözcükler ve eğitim kararı

P500 kapanış planının (yerel kayıt) üçüncü grubudur. [P502 incelemesinde](../p502_ortak_isaret_maliyeti/KOSU-INCELEMESI.md) zorunlu seçim 14 olası düzeltmeye karşı 246 olası bozulma gösterdi. Bu paket, aynı etkiyi [P436’nın](../p436_gorulmeyen_bicimler/KOSU-INCELEMESI.md) öğrenmede görülmüş ve görülmemiş biçimlerinde ayırır. Yeni model veya sözcük çözümlemesi üretmez.

## Kullanım

Kullanıcı [BASLAT.cmd](BASLAT.cmd) dosyasını çalıştırır. Yerel Python ile 34 tasarım sınaması ve arşiv karşılaştırması yapılır. 32.385 iç geliştirme konumu ve dört öneri koşulu tek çalıştırmada ele alınır.

- Hazırlık makbuzu `preparation.json`, kapsam `hedefler.json`, durum `status.json` içinde tutulur.
- Çalışırken `runs/<koşu>/run.log` ilerlemeyi gösterir. İz tamamlanırsa `tarama.json` ile doğrulanır. Aynı hazırlıkla yeniden açıldığında doğrulanmış izden devam edilir.
- Bittiğinde `SONUC.md` eğitim karar raporunu, `LATEST_COMPLETE.txt` doğrulanmış çalışma dizinini gösterir. 11 çıktı koşu altındaki `receipt.json` ile denetlenir.

[Yöntem](YONTEM.md) · [Görülme tanımları](bag.py) · [Kayıt eşleme](izler.py) · [Ölçüm](olcum.py) · [Koşu doğrulaması](kosu_denetimi.py)

A1, A2, A3 eğitimi veya kalibrasyonu başlatılmaz. P21, etiket ve üretim sabit. Kapalı TEST kullanılmaz. Bu bir ajan taslağıdır.
