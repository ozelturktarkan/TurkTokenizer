# P363 · Kaynaklar ve denetimler

[Sonuç](SONUC.md) · [Desenler](DESENLER.md) · [Makbuz](receipt.json)

## İki hedefin izi

[Desen kayıtları](DESENLER.md) iki P15 TRAIN konumunu ve cümlelerdeki 31 adresi aktardı. İki kaynak kaydında da P8, P12 ve P15 etiketleri aynı. P23 inceleme listesiyle bu arşiv diliminde ortak adres yok.

| Adres | P8 satırı | P15 satırı | P21 üstveri satırı | Birim | İşaretli dizin | Tercih |
|---|---|---|---|---|---|---|
| 3.105.40/5 | 308422 | 18125 | 136293 | 10 | 629517 | 629517 |
| 3.314.31/17 | 490111 | 25855 | 194465 | 34 | 876885 | 876889 |

Satırlar birden, sözcük ve eğitim dizinleri sıfırdan başlar. P8 satırları (yerel kayıt) ve P15 kayıtları (yerel kayıt) aynı ham sözcükler ve aday kümeleri üzerinden eşleştirildi. Bağlam (yerel kayıt) ilk belgedeki 40, ikinci belgedeki 56 TRAIN kaydını ve karşılaştırmaları içeriyor. Tarama (yerel kayıt) ölçütleriyle seçilen toplam 157 cümlede 156 ayrı metin ve 2.822 adres var. Bunların 548’i önceki arşivdeydi.

## Karşılaştırma nasıl seçildi?

P15 TRAIN’in 27.512 kaydında 364.498 konum var. Türkçe küçük harfle “artacağı” olan iki konum da incelendi. Daha geniş karşılaştırmada yazım sonu “acağı” veya “eceği” olan, hem `^DB+Adj+FutPart+P3sg` hem `^DB+Noun+FutPart+A3sg+P3sg+Nom` ile biten adayları bulunan ve bu ikisinden biriyle işaretlenmiş 303 konum sayıldı. Kaynakta 92 sıfat ve 211 ad var. Bu toplamı doğruluk ölçüsü olarak kullanmadım.

Bu filtreden sonra gelen “bir”, zaman bildirebilen adlar ve belirlenmiş dokuz ad kökü ayrı gruplarda (yerel kayıt) sayıldı. Gruplar örtüşebilir. “Beklenti” köklü 32 adın dördünün hemen solunda bu ölçütleri karşılayan bir fiilimsi var. “Artacağı” dışındaki üçünde P21 işaretli zincirinin sonu `PART_FUT → NOUN + POSS_3_SING`. Üçü de bu aşamada karşılaştırma. [Tek tek kayıtlar](karsilastirma.json) seçilen 130 konumun kaynak ve aday bilgisini gösteriyor.

[Yapısal karşılaştırma için Ótott-Kovács’ın 18. dipnotundaki Türkçe örneği](https://scholarworks.iu.edu/journals/index.php/iulcwp/article/download/26057/31724/61600#page=17) kullandım. “İddia” adının içeriğini veren yan cümle ile baş addaki tamlama işaretinin ilişkisini gösteriyor. Örnek farklı bir ekle kurulmuş. “Artacağı” için P21 anahtar seçimi, bu iki cümlenin bağlamına ve TRAIN karşılaştırmalarına dayanan ajan yorumudur.

## Donmuş kayıtlar

- P11 önceki yolları (yerel kayıt) ve P21 aday farkları 103 yazımlık önbellekten (yerel kayıt) izlenebilir. “Artacağı” için üç ayrı çözüm kimliği beş kanonik anahtara açılıyor. P11 ve P21’de bu beş anahtar aynı. 345.127 ID’lik sözlükte 568 yolun (yerel kayıt) ham yazımları doğrulandı.
- Aday dökümünde (yerel kayıt) 94 adresin eğitim üstverisi, 35 adresin tekil sıklık anahtarı, bir adresin eksik aday kaydı var. Beş yolun karşılaştırması (yerel kayıt) son türü, sıfır adlaştırmayı, iyeliği ve belirtmeyi ayrı gösteriyor.
- İç eğitim sayımlarında (yerel kayıt) art- fiil kökünün 272 işareti var. İyelikli sıfat deseninin 56, doğrudan ad deseninin 43 doğal işareti var. Art- ile bu tam yollar sırasıyla iki ve sıfır kez işaretli. P17 bu beş desenin hiçbirine örnek eklemiyor. Aynı yazımın iki satırındaki sayımlar toplanmaz.
- P21 iç değerlendirme ve P259 kayıtlarında (yerel kayıt) hedefler için seçim yok. İki kayıtlı seçim (yerel kayıt) önceki “artacak gibi” ile sonraki incelemeye ayrılan “karşılanmayacağı” konumuna ait. İlkini P360 değerlendirdi. İkincisi için P363 yeni karar vermedi.

Bağımsız insan incelemesi veya yeni başarı ölçümü yapılmadı. [Özette](summary.json) geçmiş düzeltme önerileri ayrı tutuldu. [Makbuz](receipt.json) yerel kaynak ve çıktıların SHA-256 değerlerini içeriyor.
