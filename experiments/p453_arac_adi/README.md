# P453 · K19.1 · Fiilden türemiş araç adları

[BASLAT.cmd](BASLAT.cmd) ile projenin yerel Python ortamında CPU koşusunu başlat. [Durum](status.json) ilk açılıştan önce READY değerindedir. Koşu sırasında `LATEST_RUN.txt` güncel dizini, `runs/<koşu>/run.log` ilerlemeyi gösterir. Tamamlandığında `LATEST_COMPLETE.txt`, `SONUC.md` ve koşu dizininde `receipt.json` oluşur. Aynı hazırlıkla bitmiş bir koşu yeniden açılırsa kayıtlı çıktı doğrulanır.

- `inceleme.tsv` önce 37 ana konumu, ardından puan sütunları boş 49 kontrolü gösterir.
- `izler.jsonl` 84 cümledeki sözcükleri, korunmuş adayları, öbek sınırlarını, fiziksel parçaları ve bağlam dayanaklarını saklar.
- `karsilastirma.json` üç koşulu, tekrarlar ayıklandığındaki sayımı ve hedef dışı biçim eşleşmelerini gösterir.
- `kontroller.json` 47 boş aday listesiyle iki kök eksikliğini ayırır. `result.json` özeti ve konum kararlarını içerir.

[Yöntem](YONTEM.md) · [Hazırlık](preparation.json) · [P452 incelemesi](../p452_fiil_tabani/KOSU-INCELEMESI.md)

Bu bir TRAIN geliştirme çalışmasıdır. P21 adayları ve kaynak etiketleri korunur. A1–A2–A3 eğitimi, kalibrasyon ve kapalı TEST yoktur.
