# P544 · İki yüzey işareti A3 kararlarını nasıl değiştirdi?

**B ana grupta dört ek kaynak eşleşmesi verdi. Üç rol birlikte incelendiğinde B üç eşleşme geride kaldı.** Ağırlık değişimi ile doğrudan puan katkısının yönleri farklı. İç karşılaştırmada A’yı koruyoruz. P185’i kendi A2’siyle uçtan uca deneylerin ana referansı olarak kaydettik.

[Koşu sonucu](SONUC.md) · Beş işaretli karar (yerel kayıt) · [Sayımlar](kosu_incelemesi.json) · [P185 kararı](P185-KARAR.md) · [Makbuz](kosu_inceleme_makbuzu.json)

## Karşılaştırma

A ve B, P543’te ayrı ayrı öğrenilen iki model. C hesabı B’nin ek sütunlarını kapatır. D hesabı B’nin ek sütunlarını A’nın ortak ağırlıklarına ekler. C ve D yalnızca kayıtlı puanları anlamak için kullanıldı.

| Kapsam | Konum | A | C | B | D |
|---|---:|---:|---:|---:|---:|
| İç değerlendirme, birincil | 7.053 | 6.790 | 6.792 | 6.794 | 6.791 |
| Aynı grupta işaretli | 105 | 98 | 97 | 99 | 99 |
| A2 için ayrılan | 6.754 | 6.507 | 6.506 | 6.506 | 6.507 |
| Eşik için ayrılan | 7.120 | 6.883 | 6.877 | 6.877 | 6.884 |
| Üç rol birlikte, tanı amaçlı | 20.927 | 20.180 | 20.175 | 20.177 | 20.182 |
| Üç rolde işaretli | 307 | 296 | 295 | 297 | 298 |
| Üç rolde işaretsiz | 20.620 | 19.884 | 19.880 | 19.880 | 19.884 |

Her sayı kaynaktaki kanonik yolla eşleşen seçim sayısıdır. İç içe gruplar ikinci kez toplanmaz. A2’nin kabulü ve gerçek BPE kullanımı bu karşılaştırmada ölçülmedi.

- **Ana 7.053 konumda** A → C dört kazanım, iki kayıp verdi. C → B iki kazanım getirdi. Bu ikincinin biri C’de kaybolan “sözleşmeden” yolunun geri alınması. A → B net farkı +4, 105 işaretli konumdaki net fark +1.
- **20.927 konumda** A → C yedi kazanım ve on iki kayıpla −5 verdi. C → B üç kazanım ve bir kayıpla +2 getirdi. Toplam A → B farkı −3. C’de geri dönüp B’de dengelenen bir karar olduğu için ara geçişlerin sayısı doğrudan değişim sayısını aşar.
- **A ile B’nin ayrıştığı 21 konumun** 18’i işaretsizdi. Hepsinde ortak sütunlar etkili oldu, 7 kazanım ve 11 kayıp vardı. İşaretli üç değişimde 2 kazanım ve 1 kayıp görüldü. Ek özelliklerin eğitim sırasında ortak ağırlıkları hangi mekanizmayla etkilediği bu ölçümden belirlenemez.
- **100 kontrolde** dört düzen de eski 83 doğruyu korudu. Eski kuralın kazandığı diğer 17 konumda C ve B birer kez, aynı “gelir getirecek tahvil” örneğinde kaynakla eşleşti. A ve D bu 17 yolu seçemedi. “Getirecek”te ek sütun katkısı sıfır.

## 307 konum ve dilsel inceleme

20.672 yeni sütunun 787’si (%3,81) en az bir konumda devreye girdi. 112’si aday yapısı, 339’u sol, 336’sı sağ komşu bilgisi taşıyordu. 307 konumun tamamında en az bir sütun bulundu. Kalan 19.885 sütunun bu örneklerde görülmemesi başka metinlerde değersiz olduklarını göstermez.

| İşaret | Konum | A | C | B | D |
|---|---:|---:|---:|---:|---:|
| -madan / -meden | 42 | 38 | 37 | 38 | 38 |
| -ca / -ce / -ça / -çe | 265 | 258 | 258 | 259 | 260 |

Dört düzenin birincil adayı yalnız beş işaretli konumda farklılaştı. Aşağıdaki cümle yorumları ajan taslağıdır. Kaynak etiketleri ve puanlar korundu.

| Bağlam | Kaynakla eşleşen | Yorum |
|---|---|---|
| “Düzce deki 60 bin metrekarelik alana” | B, D | Yer adı okuması güçlü. Sözcük sonu bir yapım ekinin öğrenildiğini kanıtlamıyor. |
| “ahmakça başlıklar” | A, C | Sözcük bir adı niteliyor. Ek sütunlar zarfı öne çıkarıp bu eşleşmeyi kaybettirdi. |
| “elimden geldiğince” | B, D | Kaynağın ikinci tekil iyelik hedefi tartışmalı. A ve C üçüncü tekil yolu seçti. |
| “sözleşmeden kalan 1.5 yıl” | A, B, D | C anlaşma adı olan sözleşme kökünü seçti. Kaynak sözleş- kökünden eylem adı istiyor. İki yol da ayrılma hâlinde. P262 (yerel kayıt) aynı ayrımı kaydetmişti. |
| “doğru adamı bulamayınca” | D | D’nin kaynakla eşleşen kökü bula-. Bağlamda bul- ve olumsuz yeterlik güçlü. Bu, D’ye özgü bir kaynak eşleşmesi. |

**D’nin +2 sonucuna temkinli yaklaşmak gerekiyor.** D, A’ya göre Düzce, geldiğince ve bulamayınca örneklerinde kaynakla eşleşip ahmakça örneğini kaybetti. Üç kazanımın ikisi etiket incelemesi gerektiriyor. Ana gruptaki ortalama negatif log olasılığı A’da 0,123226, B’de 0,123428 ve D’de 0,122891. D’nin daha düşük kaybı tek başına bir model seçimi için yeterli kanıt sağlamıyor.

## Denetim kapsamı

Koşu 20261223T030121696546Z. 5.303 kaynak, 11 paket dosyası, 10 tarihsel kayıt ve 10 çıktı doğrulandı. 22 sınamanın kayıtları, 20.927 konumun A ve B seçimleri ve kayıpları, 25 gruptaki beşer karşılaştırma ile sütun kullanımları denetlendi. Yeni deney çalıştırılmadı. Eğitim, A2 kalibrasyonu, etiket değişikliği veya kapalı TEST erişimi yapılmadı.
