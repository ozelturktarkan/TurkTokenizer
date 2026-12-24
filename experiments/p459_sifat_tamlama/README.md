# P459 · Sıfat nitelemesi ve belirtisiz ad tamlaması

[BASLAT.cmd](BASLAT.cmd) dosyasını çalıştır. Paket yerel Python ortamını ve CPU’yu kullanır.

P458’de hem ad hem sıfat okunabilen 19 sol sözcük var. Bu koşu K01.1 ve K03.3’ü aynı konumlarda karşılaştırır. Sol tür seçimini, sağ başın kökünü ve iki çözümlemenin birlikte uyumunu ayrı gösterir. Dayanak olan tek bir cümle çıkarıldığında değişen kararları işaretler.

- [Durum](status.json) başlangıçta READY olur. Koşu başlayınca LATEST_RUN.txt koşu dizinini, o dizindeki run.log ilerlemeyi gösterir.
- COMPLETE olduğunda bu dizinde SONUC.md açılır. Koşu dizininde ayrıca inceleme.tsv, izler.jsonl, karsilastirma.json, kontroller.json, result.json ve receipt.json bulunur. LATEST_COMPLETE.txt tamamlanan koşuyu gösterir.
- FAILED durumunda hata ayrıntıları run.log içindedir. Aynı paketi yeniden açtığında kayıtlı makbuz varsa sonuç tekrar hesaplanmadan doğrulanır.

[Yöntem](YONTEM.md) · [Hazırlık](preparation.json) · [Kayıt denetimi](kosu_denetimi.py) · [P458 incelemesi](../p458_belirtisiz_tamlama/KOSU-INCELEMESI.md)

Bu bir TRAIN geliştirme incelemesidir. P21 ve etiketler sabit kalır. Eğitim, kalibrasyon ve kapalı TEST yok.
