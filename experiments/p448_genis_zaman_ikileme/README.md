# P448 · Geniş zaman ikilemeleri

Kullanıcı [BASLAT.cmd](BASLAT.cmd) dosyasını açar. Başlatıcı projenin yerel Python ortamını ve CPU’yu kullanır. İlk durumda [status.json](status.json) READY değerindedir.

- Koşu başladığında `LATEST_RUN.txt` dizini gösterir. Günlük `runs/<koşu>/run.log` dosyasındadır.
- Tamamlandığında `LATEST_COMPLETE.txt` ve `SONUC.md` oluşur. Koşu dizininde `inceleme.tsv` 44 çiftin dört koşuldaki 176 karşılaştırmasını, `izler.jsonl` bütün gözlemleri ve `karsilastirma.json` iki taraftaki yolları gösterir.
- `kontroller.json` altı “gelir” adını ayrı tutar. `result.json` sayımları, `receipt.json` dosya özetlerini saklar. Aynı hazırlığa ait makbuz varsa başlatıcı kayıtlı çıktıları denetler. [Koşu denetimi](kosu_denetimi.py) deneyi tekrarlamaz.

[Yöntem](YONTEM.md) · [Hazırlık](preparation.json) · Ham cümleler (yerel kayıt) · Arşiv beklentileri (yerel kayıt) · Altı kontrol (yerel kayıt)

P21 sabit kalır. A1, A2 veya A3 eğitimi, eşik ayarı, etiket güncellemesi ve kapalı TEST bu pakette yoktur.
