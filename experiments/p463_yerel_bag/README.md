# P463 · K18.1 yerel bağ

[BASLAT.cmd](BASLAT.cmd) dosyasını çalıştır. Koşu yerel Python 3.11 ortamını ve CPU’yu kullanır.

- Beş “yeniden” konumunda zarfın bağlandığı yerel baş ve o baştaki kaynak yolu ayrı ölçülür. Üç kalıp ayrıca sayılır.
- Altı olumsuz fiilde P462 ile düzeltilmiş ettirgenlik işlevi karşılaştırılır. Yedi eski K18.2 bağlantısının aday yolları yeniden denetlenir.
- [Durum](status.json) başlangıçta READY olur. LATEST_RUN.txt çalışmanın dizinini, bu dizindeki run.log ilerlemeyi gösterir. Tarama sonrasında tarama.json oluşur. Raporlama kesilirse aynı başlatıcı kayıtlı izleri doğrulayarak devam eder.
- COMPLETE olduğunda SONUC.md bu dizinde ve koşu dizininde bulunur. LATEST_COMPLETE.txt tamamlanan koşuyu gösterir. Yerel bağlar inceleme.tsv, olumsuz çekimler olumsuzluk.tsv, eski bağlantılar koruma.tsv içindedir. İzler, karşılaştırma, kontroller, sonuç verisi ve makbuz aynı koşu dizinindedir. FAILED olursa ayrıntılar run.log içindedir.

[Yöntem](YONTEM.md) · [Hazırlık](preparation.json) · Beklentiler (yerel kayıt) · [Kayıt denetimi](kosu_denetimi.py) · [P462 incelemesi](../p462_ettirgen_ilgec/KOSU-INCELEMESI.md)

Önceden görülen TRAIN verisi üzerinde geliştirme çalışması. P21 ve kaynak etiketleri korunur. Eğitim, kalibrasyon ve kapalı TEST yok.
