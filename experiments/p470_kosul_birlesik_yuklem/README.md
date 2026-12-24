# P470 · Koşul ve birleşik yüklem

[BASLAT.cmd](BASLAT.cmd) yerel CPU’da yalnız bu deneyi çalıştırır. [Durum](status.json) hazır olduğunda READY, çalışırken RUNNING, tamamlandığında COMPLETE veya FAILED görünür. Koşu dizini LATEST_RUN.txt dosyasına yazılır. Günlük run.log, kapanmış tarama tarama.json, makbuz receipt.json içindedir. Geçerli bir tarama varsa başlatıcı onu kullanır.

Koşu bitince SONUC.md ile inceleme.tsv, kontroller.tsv, dallar.tsv ve p469.tsv üretilir. Son tablo hem P469 hem P468 kayıtlarını ayrı satırlarda gösterir. Başlatıcı model eğitimi yapmaz.

[Yöntem](YONTEM.md) · [P469 incelemesi](../p469_madan_zaman_kosul/KOSU-INCELEMESI.md) · Beklentiler (yerel kayıt) · [Hazırlık](preparation.json)
