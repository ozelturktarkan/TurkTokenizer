# P427 · COMMON sonrasındaki 30 “için” bağlantısı

18 Aralık 2026 · Tek paket · Yerel CPU · Ana TRAIN · Ajan taslağı

[Başlatıcı](BASLAT.cmd) · [Durum](status.json) · [Sonuç](SONUC.md) · [Yöntem](YONTEM.md) · [Hazırlık makbuzu](preparation.json)

[BASLAT.cmd](BASLAT.cmd) dosyasına çift tıkla. P145’in yerel Python ortamı kullanılır. Kullanıcı koşusunda önce paket ve P21 kilidi doğrulanır. Yapısal sınamalar geçince kayıtlı adaylardan bağlam izleri oluşturulur. Eğitim ve yeni aday üretimi yapılmaz.

[Önceki incelemede](../p426_icin_baglari/KOSU-INCELEMESI.md) açık kalan 30 koşullu bağlantı tek pakette tutuldu. Bunların 29’unda ilgecin solundaki öbek, sağdaki alternatif çözüm ve yakındaki çekimli fiil karşılaştırılır. Olası kaynak yazımı “Bunu için” ayrı izlenir.

Koşu dizinini `LATEST_RUN.txt`, son tamamlanan dizini `LATEST_COMPLETE.txt` gösterir. Günlük `runs/<koşu>/run.log` dosyasındadır. Aynı paket tamamlandıysa başlatıcı çıktıları makbuzla karşılaştırır. Yarım kalan koşuda yalnız bu paketin tamamlanmamış hesabı yeniden yapılır.

- `SONUC.md` yöntemleri ve 30 kesiti gösterir.
- `inceleme.tsv` iki uç adresini, imzayı ve karşılaştırma sütunlarını verir.
- `baglar.jsonl` 30 bağ ve iki doğal kontrolün kanonik adaylarını ve kanıtlarını taşır.
- `karsilastirma.json` yeni izleri, önceki askıları ve kontrol örneklerini ayrı tutar.
- `kontroller.json` kurma örneklerini, kaynak kaydını ve P417 gruplarını listeler.
- `result.json` özetleri, `receipt.json` altı çıktının SHA-256 değerlerini içerir.

Durum COMPLETE olduğunda “P427 bitti” demen yeterli. FAILED olursa günlükten devam edilebilir.
