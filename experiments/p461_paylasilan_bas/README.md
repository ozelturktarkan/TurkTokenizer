# P461 · K18.2 paylaşılan baş

[BASLAT.cmd](BASLAT.cmd) dosyasını çalıştır. Koşu yerel Python ortamını ve CPU’yu kullanır.

Beş “veya” bağlantısında iki adın aynı görevle aynı eyleme bağlanıp bağlanamadığını ölçer. Tekrarlanan iki yönerge nedeniyle sonuçlar üç farklı kalıp üzerinden de verilir. İki “günlükleri” örneğinde kaynak iyelik yolu ile P317’nin belirtme önerisi ayrı karşılaştırılır.

- [Durum](status.json) başlangıçta READY olur. LATEST_RUN.txt son koşuyu, ilgili runs dizinindeki run.log ilerlemeyi gösterir.
- Başarılı tarama tarama.json ile kaydedilir. Raporlama kesilirse aynı başlatıcı aynı paket için kayıtlı izlerin özetini denetleyerek kaldığı yerden devam eder.
- COMPLETE olduğunda SONUC.md burada ve koşu dizininde bulunur. LATEST_COMPLETE.txt tamamlanan koşuyu gösterir. Koşu dizininde inceleme.tsv, izler.jsonl, karsilastirma.json, kontroller.json, result.json ve receipt.json da bulunur.
- FAILED durumunda hata ayrıntıları run.log içindedir. Tamamlanmış koşunun makbuzu varsa çalıştırıcı kayıtları doğrular.

[Yöntem](YONTEM.md) · [Hazırlık](preparation.json) · [Kayıt denetimi](kosu_denetimi.py) · [P460 incelemesi](../p460_gunluk_anlam/KOSU-INCELEMESI.md)

Tek TRAIN belgesi üzerinde geliştirme çalışması. P21, etiketler ve üretim korunur. Eğitim, kalibrasyon ve kapalı TEST yok.
