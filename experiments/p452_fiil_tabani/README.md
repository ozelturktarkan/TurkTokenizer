# P452 · İşlem adında iki fiil tabanı

[BASLAT.cmd](BASLAT.cmd) dosyasını aç. Windows başlatıcısı yerel Python ortamını ve CPU’yu kullanır. [Durum](status.json) hazırlıkta READY değerindedir. Çalışma sırasında `LATEST_RUN.txt` ve `runs/<koşu>/run.log` ilerlemeyi gösterir. Bitişte `LATEST_COMPLETE.txt`, `SONUC.md` ve koşu dizininde `receipt.json` oluşur. Aynı makbuzla yeniden açılırsa yalnız tamamlanan çıktı denetlenir.

- [Yöntem](YONTEM.md) iki dalın kanıtlarını ve erteleme koşullarını açıklar.
- `inceleme.tsv` on konumu bağ, fiziksel parçalar ve iki kanıt kaynağıyla gösterir.
- `izler.jsonl` 53 P451 izindeki adayları ve etiket kullanılmadan bulunan aile tanıklarını içerir.
- `karsilastirma.json` diğer belgelerin etiketlerini ve dört karşılaştırmayı içerir.
- `kontroller.json` iki emir kontrolünü, kapsam dışı izleri ve sınamaları, `result.json` özeti saklar.

Bu bir TRAIN geliştirme çalışmasıdır. Kök veya etiket güncellemez. A1–A2–A3 eğitimi, kalibrasyon ve kapalı TEST yoktur. [P451 incelemesi](../p451_eylem_adi_emir/KOSU-INCELEMESI.md) ile [hazırlık kaydı](preparation.json) girdi zincirini gösterir.
