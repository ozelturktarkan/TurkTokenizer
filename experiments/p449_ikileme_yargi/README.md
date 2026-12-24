# P449 · İkilemenin sağındaki yargı

[BASLAT.cmd](BASLAT.cmd) dosyasını aç. Paket, projenin yerel Python ortamında CPU ile çalışır. [Durum](status.json) başlangıçta READY değerindedir.

- Çalışırken `LATEST_RUN.txt` güncel koşuyu, `runs/<koşu>/run.log` ilerlemeyi gösterir.
- Tamamlanınca `SONUC.md`, `LATEST_COMPLETE.txt` ve koşunun `receipt.json` dosyası oluşur. Aynı makbuzla tekrar açılırsa kayıtlı sonuç doğrulanır.
- `inceleme.tsv` 44 çiftin dört koşuldaki 176 karşılaştırmasını gösterir. `izler.jsonl` adayları, geçilen sözcükleri ve yargı gerekçelerini saklar. `karsilastirma.json` hedef ve kaynak karşılaştırmalarını, `kontroller.json` ayrı tutulan altı ad ile 14 tasarımı, `result.json` bütün sayımları içerir.
- [Makbuz denetimi](kosu_denetimi.py) yalnız sonuçları okur. Bu paket eğitim, kalibrasyon, üretim değişikliği veya kapalı TEST erişimi yapmaz.

[Yöntem](YONTEM.md) · [Hazırlık](preparation.json) · Ham cümleler (yerel kayıt) · P21 adayları (yerel kayıt) · Karşılaştırma hedefleri (yerel kayıt) · [Önceki inceleme](../p448_genis_zaman_ikileme/KOSU-INCELEMESI.md)
