# P447 · İlk olası baş ve sonraki eylemler

Kullanıcı [BASLAT.cmd](BASLAT.cmd) dosyasını açar. Başlatıcı projenin yerel Python ortamını ve CPU’yu kullanır. P446’nın tamamlanmış izleri korunur. P447 önceki deneyi yeniden başlatmaz.

- [Durum](status.json) başlangıçta READY değerindedir. Koşu sırasında `LATEST_RUN.txt` ve `runs/<koşu>/run.log` ilerlemeyi gösterir.
- Tamamlandığında `SONUC.md` ve `LATEST_COMPLETE.txt` oluşur. Aynı paketin tamamlanmış bir koşusu varsa başlatıcı makbuzu denetler.
- Koşu dizininde `izler.jsonl` karar kanıtlarını, `inceleme.tsv` 180 karşılaştırmayı, `karsilastirma.json` önerilen ve korunan yolları, `kontroller.json` altı eski çifti gösterir. `result.json` sayaçları ve `receipt.json` dosya özetlerini içerir. [Denetim](kosu_denetimi.py) yalnız tamamlanmış koşu kayıtlarını okur.

[Yöntem](YONTEM.md) · [Hazırlık makbuzu](preparation.json) · Girdiler (yerel kayıt) · Ayrı beklentiler (yerel kayıt) · Eski kontrol grubu (yerel kayıt)

Eğitim ve kalibrasyon yoktur. P21, eski kayıtlar, kaynak etiketleri ve kapalı TEST değişmez.
