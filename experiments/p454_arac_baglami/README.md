# P454 · Araç adlarında sınır ve bağlam

[BASLAT.cmd](BASLAT.cmd) ile projenin yerel Python ortamında CPU koşusunu başlat. [Durum](status.json) ilk açılıştan önce READY değerindedir. Çalışma sırasında `LATEST_RUN.txt` güncel dizini, `runs/<koşu>/run.log` ilerlemeyi gösterir. Bitişte `LATEST_COMPLETE.txt`, `SONUC.md` ve koşu dizininde `receipt.json` oluşur. Aynı hazırlıkla tamamlanmış koşu yeniden açılırsa kayıtlı sonuç doğrulanır.

- `inceleme.tsv` 37 ana konumdaki koşulları ve puanlamanın dışındaki 49 kontrolü gösterir.
- `izler.jsonl` her sözcüğün eski ve yeni ad aralığını, önerilen anahtarları ve değişiklik dayanaklarını tutar.
- `karsilastirma.json` koşul başına kazanılan ve kaybedilen eşleşmeleri, önceki tek önerileri ve tekrarsız sayımı içerir.
- `kontroller.json` ayrı kontrolleri ve hedef dışı değişiklikleri, `result.json` özeti saklar.

[Yöntem](YONTEM.md) · [Hazırlık kaydı](preparation.json) · [P453 incelemesi](../p453_arac_adi/KOSU-INCELEMESI.md)

P453’ün 84 cümle kaydı ve 1.220 sözcük izi kullanılır. Aday üretimi tekrarlanmaz. P21 sabittir. Eğitim, kalibrasyon ve kapalı TEST yoktur.
