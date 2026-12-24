# P450 · K13.6 · Zarf-fiilin bağlandığı eylem

[BASLAT.cmd](BASLAT.cmd) dosyasını aç. Kullanıcı koşusu projenin yerel Python ortamı ve CPU ile çalışır. [Durum](status.json) hazırlıkta READY değerindedir.

Koşu başlayınca `LATEST_RUN.txt` güncel dizini gösterir. Günlük `runs/<koşu>/run.log` içindedir. Sonuçta `SONUC.md`, `LATEST_COMPLETE.txt` ve koşu dizininde `receipt.json` oluşur. Aynı hazırlıkta makbuz varsa mevcut sonuç doğrulanır.

- `inceleme.tsv` 24 konumun dört koşuldaki 96 karşılaştırmasını içerir.
- `izler.jsonl` ham metin, sınırlar, P21 adayları ve bağ kanıtlarını yeniden incelemek için birim izlerini saklar.
- `karsilastirma.json` konumları ve korunmuş yolları, `kontroller.json` 14 tasarımı ve P449 S15 karşılaştırmasını, `result.json` sayımları saklar.
- [Makbuz denetimi](kosu_denetimi.py) tamamlanmış koşunun kayıtlarını okur.

[Yöntem](YONTEM.md) · [Hazırlık](preparation.json) · Ham cümleler (yerel kayıt) · Karşılaştırma hedefleri (yerel kayıt) · [P449 incelemesi](../p449_ikileme_yargi/KOSU-INCELEMESI.md)

Eğitim, kalibrasyon, kapalı TEST, üretim değişikliği veya P21 güncellemesi yoktur.
