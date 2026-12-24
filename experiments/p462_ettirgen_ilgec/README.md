# P462 · Ettirgen eylem ve ortak ilgeç

[BASLAT.cmd](BASLAT.cmd) dosyasını çalıştır. Paket yerel Python 3.11 ortamını ve CPU’yu kullanır.

İki yeni bağlantı ayrı puanlanır. [P461’deki beş bağlantı](../p461_paylasilan_bas/KOSU-INCELEMESI.md) koruma grubudur. “Hızını”nın listeye katılması ve “sistem günlüğünü denetlemek” öbeğinin ayrılması ek ölçülerdir.

- [Durum](status.json) başlangıçta READY olur. LATEST_RUN.txt ve runs altındaki ilgili run.log ilerlemeyi gösterir.
- Tarama tamamlanınca tarama.json kaydedilir. Raporlamada kesinti olursa aynı başlatıcı aynı paketle doğrulanmış izlerden devam eder.
- COMPLETE sonrasında SONUC.md bu dizinde ve koşu dizininde yer alır. LATEST_COMPLETE.txt tamamlanmış koşuyu gösterir. inceleme.tsv yedi satırı, izler.jsonl tüm sözcükleri, kontroller.json ve karsilastirma.json karşılaştırmaları içerir. Sonuç verisi result.json ve dosya özetleri receipt.json içindedir.
- FAILED durumunda run.log hata ayrıntısını içerir. Tamamlanan koşunun makbuzu varsa başlatıcı yalnız kayıtları doğrular.

[Yöntem](YONTEM.md) · [Hazırlık](preparation.json) · Beklentiler (yerel kayıt) · [Kayıt denetimi](kosu_denetimi.py)

Önceden incelenmiş TRAIN verisi. P21 ve etiketler korunur. Eğitim, kalibrasyon ve kapalı TEST yok.
