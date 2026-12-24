# P455 · İyelik ve belirtme

[BASLAT.cmd](BASLAT.cmd) dosyasını aç. Koşu yerel CPU ve projenin Python ortamını kullanır. [Durum](status.json) başlangıçta READY değerindedir. Başlatılınca `LATEST_RUN.txt` güncel dizini, `runs/<koşu>/run.log` ilerlemeyi gösterir. Tamamlandığında `LATEST_COMPLETE.txt`, `SONUC.md` ve koşu dizininde `receipt.json` oluşur. Aynı hazırlıkla yeniden açılan tamamlanmış koşuda kayıtlı çıktı doğrulanır.

- `inceleme.tsv` 12 konumda beklenen görev, bağlantı, aday sayısı ve aşama sonuçlarını gösterir.
- `izler.jsonl` her sözcükte K04.1 ve K04.3 için adayları, bağları ve karar gerekçesini kaydeder.
- `karsilastirma.json` koşullara göre kazanılan ve kaybedilen eşleşmeleri, grup sonuçlarını ve puanlanmayan ek önerileri içerir.
- `kontroller.json` P454’ün kayıtlı sonuçlarını ve “performans verilerini” için önceki yardımcı yolu karşılaştırır. `result.json` özet ve konum bazında sonuçları tutar.

[Yöntem](YONTEM.md) · [Hazırlık kaydı](preparation.json) · [P454 incelemesi](../p454_arac_baglami/KOSU-INCELEMESI.md)

Bu çalışma tek TRAIN belgesindeki geliştirme verisini kullanır. P21 ve kaynak etiketleri sabittir. Eğitim, kalibrasyon ve kapalı TEST yoktur.
