# P446 · Tarz zarfı ve ad nitelemesi

[BASLAT.cmd](BASLAT.cmd) dosyasını aç. Başlatıcı proje kökündeki yerel Python ortamını kullanır. Kullanıcı çalıştırdığında P21 kilidi, önceki makbuzlar ve paket denetlenir. Yapısal sınamaların ardından yalnız TRAIN önbelleği okunur.

- [Durum](status.json) ve `LATEST_RUN.txt` ilerlemeyi gösterir. Günlük `runs/<koşu>/run.log` altında tutulur.
- Başarıyla bitince `SONUC.md` ve `LATEST_COMPLETE.txt` oluşur. `inceleme.tsv` içinde 36 konumun dört koşuldaki 144 satırını görebilirsin.
- Her koşuda `izler.jsonl`, `karsilastirma.json`, `kontroller.json`, `result.json`, `SONUC.md` ve `receipt.json` tutulur. Aynı hazırlık için tamamlanmış makbuz varsa kayıtlı sonuç denetlenir. [Koşu denetimi](kosu_denetimi.py) bağ aramasını çalıştırmaz.

[Yöntem](YONTEM.md) · [Hazırlık](preparation.json) · Girdiler (yerel kayıt) · Beklentiler (yerel kayıt) · Ayrı çiftler (yerel kayıt)

Kullanıcı koşuyu başlatana kadar durum READY olarak kalır. Bu paket eğitim, kalibrasyon veya üretim değişikliği yapmaz. Kapalı TEST kullanılmaz.
