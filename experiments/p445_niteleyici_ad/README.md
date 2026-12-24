# P445 · Niteleyici hangi ada bağlanıyor?

K15.3 ve K16.2 aynı baş aramasını kullanır. On TRAIN cümlesi ile altı tasarım ayrı ölçülür. P444’ten kalan altı rakip için üçüncü bir tablo tutulur. Bu bir geliştirme deneyidir.

## Çalıştırma

1. [BASLAT.cmd](BASLAT.cmd) dosyasını aç. Başlatıcı projenin yerel Python ortamını ve CPU’yu kullanır.
2. [Durum](status.json) dosyasında ilerlemeyi, `LATEST_RUN.txt` içindeki koşu dizininde `run.log` dosyasını izleyebilirsin.
3. Durum `COMPLETE` olduğunda bu dizindeki `SONUC.md` özetini ve `LATEST_COMPLETE.txt` ile gösterilen koşuyu incele. Aynı hazırlığa ait makbuz varsa başlatıcı kayıtlı sonucu denetler.

Her koşu `runs/<koşu>/` altında tutulur. `izler.jsonl` tüm cümledeki gözlemleri, `inceleme.tsv` dört koşuldaki 64 karşılaştırmayı, `karsilastirma.json` aday anahtarlarını, `kontroller.json` eski altı çifti gösterir. `result.json` sayımları ve `receipt.json` çıktı özetlerini içerir. [Koşu denetimi](kosu_denetimi.py) yalnız kayıtlı çıktıları okur.

[Yöntem](YONTEM.md) · [Hazırlık makbuzu](preparation.json) · Girdiler (yerel kayıt) · Önceki öneriler ve tasarım beklentileri (yerel kayıt) · Ayrı kontrol (yerel kayıt)

P21 kilidi, adaylar ve kaynak etiketleri değişmez. A1, A2 ve A3 eğitimi, kalibrasyon ve kapalı TEST bu paketin kapsamı dışındadır.
