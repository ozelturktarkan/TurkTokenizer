# P421 · Dört örnekte yanlış askıya alma denetimi

[Başlatıcı](BASLAT.cmd) · [Durum](status.json) · [Sonuç](SONUC.md) · [Hazırlık makbuzu](preparation.json) · [P420 incelemesi](../p420_tamlayan_turu_kisi/KOSU-INCELEMESI.md)

**BASLAT.cmd** dosyasını çift tıkla. Dört örnek yerel CPU üzerinde işlenir. P418, P419 ve P420’nin aynı karar kodları yeni metinlerde kullanılır. Eski koşular yeniden başlatılmaz. Aday motoru, kurallar, model ve etiketler değişmez.

## Önceden belirlenen ilişkiler

| Kod | Ham metin | Korunması beklenen bağ | İncelenen fark |
|---|---|---|---|
| A | Evin kapısı açıldı. | Evin → kapısı | Yan yana iki ad. “Evin” için hem yalın ad hem ilgi hâli adayı kayıtlı. |
| B | Evin o kapısı açıldı. | Evin → kapısı | Aynı sözcükler arasına “o” girdiğinde bağın durumu. |
| C | Benim suç duyurum. | Benim → duyurum | Birinci tekil iyelik doğrudan adın üzerinde. |
| D | Benim suç duyurusunda bulunmamı… | Benim → bulunmamı | Zamirle uyumlu birinci tekil iyelik fiilimside. |

D’de “Benim → duyurusunda” ayrıca yanıltıcı yakın bağ olarak izlenir. Böylece dört metinden beş ayrı kontrol çıkar. “Suç duyurusu”nun kendi içindeki belirtisiz tamlama, açık ilgi bağı olarak puanlanmaz. D yarım bırakılmış bir ifade olarak korunur.

Bu küçük örnekler geliştirme amacıyla seçilmiş ajan taslaklarıdır. Yeni bir bağımsız değerlendirme, eğitim verisi veya kapalı TEST içeriği yoktur.

## Nasıl okunur?

- **P21** tam yazımı eşleşen sekiz kayıtlı yüzeyi kullanır. “Duyurum” önbellekte bulunmadığından yalnız kullanıcı koşusunda kilitli P21 sağlayıcısından istenir. Kayıt bulunmaması ile aday kümesinin boş olması ayrı tutulur.
- **P418 ve P419** olası iki ucu, kişi uyumunu ve kapsamı denetler. Beklenen çift hiç yoksa ya da bu aşamada elendiyse P420 kaybı yazılmaz. Önceden destekli bir bağ da P420’nin varsayım denetimine girmez.
- **P420** önceki RF görünümünde kalan varsayıma T, K ve TK denetimlerini uygular. T sözcük türünü, K aynı ilgi anahtarının iki baştaki kişi uyumunu, TK ikisini ve zamir etkileşimini kullanır.
- **Yanlış askıya alma** yalnız beklenen ilişki P419’da kendi anahtar çiftiyle kullanılabilir bir varsayımken ilgili P420 denetimi onu askıya aldığında sayılır. Payda bu denetime ulaşan olumlu ilişki sayısıdır. D’deki yanıltıcı yakın bağ paydaya girmez.
- **P416** koşullu aday uyumunu ayrıca gösterir. Özellikle birinci tekil iyeliğin P416’da elenmesiyle P420’nin bağ kararı karıştırılmaz. Bir ilişkinin açık kalması, doğru kök ve ek yolunun seçildiğini tek başına kanıtlamaz.

Ham metinler (yerel kayıt) ve beklentiler (yerel kayıt) ayrı dosyalardadır. [İşlem zinciri](zincir.py) dört kaydın aday ve ilişki izlerini kapattıktan sonra [karşılaştırma](karsilastir.py) beklentileri okur. Beklenen rol, tamlayanın kök ve türü ile dış ilgi olayı, tamlananın son türü ve olay dizisinin sonuyla tanımlanır. Kök veya çatıdaki alternatifler silinmez. [Sayım sınamaları](kontrol.py) da kullanıcı koşusunda çalışır.

## Dosyalar

`status.json` ilerlemeyi gösterir. `LATEST_RUN.txt` son koşu klasörünün adını, `LATEST_COMPLETE.txt` son başarılı koşunun adını verir. Klasörler `runs/` altındadır. Günlük `run.log`, dört metnin anahtar ve karar izleri `baglar.jsonl`, beş ilişkinin durumları `hedefler.json`, sayımlar `result.json`, rapor `SONUC.md` ve makbuz `receipt.json` içindedir. Başarılı koşu aynı paketle yeniden açılırsa mevcut sonuç doğrulanır.
