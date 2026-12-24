# P485 · Komşu sözcükler hangi çözümlemeyi destekliyor?

P484’te 357 sorunun 218’inde kaynak çözümlemesi P21 adayları arasında bulunuyor ve seçilen kümenin dışında kalıyor. Bu deneyde bağlam önerisi ayrı hesaplanır. Önceki seçimler, kaynak anahtarları, ajan tercihleri, dal ve baş bilgileri öneri işlevine girmez. Kurallar geliştirilirken bu TRAIN örnekleri görülmüştür. Sonuç bağımsız doğruluk ölçmez.

## Kapsam

| Aile | Soru | Adres |
|---|---:|---:|
| Geniş zaman ve -ken | 156 | 135 |
| Ek fiil ve -ken | 5 | 5 |
| -madan / -meden ve eylem adı | 20 | 20 |
| Birinci tekil istek | 17 | 17 |
| Toplam | 198 | 177 |

21 “ederken” hem zaman bağı hem birleşik eylem sorusu taşır. Her iki karar ayrı kaydedilir. Ana çiftlerde kaynak veya karşılaştırma sonucu ayrışırsa tekil adres toplamı sonuç tablosuna yazılmaz. Adres dosyası ilk paket kaydını gösterir. Çiftleri ana.tsv ve karsilastirma.json içinde karşılaştır.

Kalan 20 fark ile kaynak anahtarı desteklenen 122 soru iki ayrı karşılaştırma grubudur. Kaynağı tanımsız, etiketi desteklenmeyen veya adayı eksik 17 soru ayrıca gösterilir. Dokuz desteksiz hedef, 17 yalnız bağ ve altı açık ilişki kalan 32 kayıttır.

## Aynı kuralla üç görünüm

P466–P474’ün kayıtlı birimlerinde 6.834 paket konumu taranır. Her koşulda hedef yazım ve aynı P21 adayları kullanılır. Yalnız sol, yalnız sağ ve iki yön birlikte değerlendirilir. Komşulara bakarken en fazla 12 birim ilerlenir. Öbek değişimi, noktalama, belirli bağlaçlar, eksik arama veya adaysız birim taramayı sonlandırır. Hemen sağdaki soru işareti ayrıca görülebilir. Bu yerel sınır uzak bağları kaçırabilir.

- Geniş zaman ve -ken için yön, nesne, yardımcı eylem, yalın ad veya belirteç ile izleyen yargı araştırılır. P468 hareket ve nesne fiili kümeleri kullanılır. Ad okumasına işaret eden belirleyiciler de izlenir.
- Ad veya sıfat tabanında -ken için sayı ve çevreleyen yargı incelenir. Aynı bağlam COP_WHILE ve CONV_KEN gösterimlerini ayıramıyorsa iki aday da öneride kalır.
- -madan / -meden için “önce” veya “evvel” eylem adı ve ayrılma hâline işaret eder. Olumsuzluk, yeterlik, nesne veya belirteçle birlikte izleyen yargı zarf-fiil için kanıt sağlayabilir. Başka bir ayrılma ilgeci varsa seçim ertelenir.
- Birinci tekil istek için amaç, aktarım, soru, belirtili nesne, olumsuzluk ve komşu istek çekimi aranır. Tek başına kişi işareti yeterli sayılmaz.

## Ölçüm

Öneriler kaydedildikten sonra hedefler ve P484 yolları açılır. Önerinin yalnız P484 kümesiyle, yalnız kaynak yoluyla, ikisiyle birden veya hiçbiriyle kesişmesi ayrı sayılır. Öneri üretilemeyenler ertelemedir. Birden fazla anahtar içeren öneri tam yol seçimi anlamına gelmez. Yalnızca P484’ü destekleyen sonuç da doğru etiket olarak kabul edilmez.

389 soru ve 365 adresin önceki durumu sabittir. 24 çift, 351 tek yol, altı çoklu, 383 ilişki uyumu, iki dayanak ve dört çatı eksiği, 63 kontrol, 95 etkin ek öneri ile yedi görev ve yol önerisi korunur. Üç yazım ve 52 eski aday eksikliği ayrı kalır. Eğitim, kalibrasyon, P21 veya etiket değişikliği ve kapalı TEST kullanımı yoktur.
