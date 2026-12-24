# P451 · K08.1–K08.4 · Eylem adı ve olumsuz emir

[BASLAT.cmd](BASLAT.cmd) dosyasını aç. Paket projenin Python ortamını ve yerel CPU’yu kullanır. [Durum](status.json) başlangıçta READY değerindedir.

Koşu başladığında `LATEST_RUN.txt` güncel dizini gösterir. İlerleme `runs/<koşu>/run.log` dosyasına kaydedilir. Tamamlandığında `LATEST_COMPLETE.txt`, `SONUC.md` ve koşu dizininde `receipt.json` oluşur. Aynı makbuzla tekrar açılırsa kayıtlı çıktı doğrulanır.

- `inceleme.tsv` 33 hedefin dört koşuldaki 132 karşılaştırmasını gösterir.
- `izler.jsonl` birimleri, adayları ve dayanakları, `karsilastirma.json` hedef ve kaynak karşılaştırmalarını tutar.
- `kontroller.json` 16 tasarımı ve P450 ile ortak girdi kontrolünü, `result.json` bütün sayımları içerir.
- [Koşu denetimi](kosu_denetimi.py) yalnız tamamlanmış kayıtları okur.

[Yöntem](YONTEM.md) · [Hazırlık](preparation.json) · Ham metinler (yerel kayıt) · Beklentiler (yerel kayıt) · [P450 incelemesi](../p450_maksizin_eylem/KOSU-INCELEMESI.md)

P21, kaynak ve eğitim etiketleri korunur. Eğitim, kalibrasyon ve kapalı TEST kullanılmaz.
