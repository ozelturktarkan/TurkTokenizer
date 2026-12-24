# P520 · Yinelemeli morfolojik hata denetimi

**Ön değerlendirme** — Aynı metni bir kez okuyup çok sayıda kuralı birlikte denetleyebiliriz. En güvenilir ilk kullanım, değişen kararları bulup yeni yanlışları ve kaybolan doğruları otomatik olarak raporlamak. Kayıtlar, her yeni tek öneriyi eski seçimin üzerine yazmayı desteklemiyor.

**[BASLAT.cmd](BASLAT.cmd)** dosyasına çift tıkla. Altı koşul ve başlangıca dönüş tek yerel CPU koşusunda tamamlanır. [Durum](status.json) ve koşu klasöründeki `run.log` ilerlemeyi gösterir. Bittiğinde `SONUC.md` oluşur. İz yazımı tamamlanmışsa yeniden başlatma aynı kaydın doğrulamasından devam eder.

62 dalın envanteri (yerel kayıt) · [Karşılaştırma yöntemi](YONTEM.md) · [Hazırlık makbuzu](preparation.json)

## Kaçını birlikte çalıştırabiliriz?

| Katman | Eldeki kanıt | P520’de karşılığı |
|---|---|---|
| 19 aile, 62 kural dalı | 98 işaretten 12 tanesi için ortak gözlem tanımı mevcut. Bunların sekizi TRAIN’de görülmüş. | 18 dal için kısmi öneri, 44 dal için ek girdi veya uyarlama gereği |
| P502 | 18 dal aynı geçişte bağlam önerisi verdi. 17 dalın en az bir önerisinde kaynak yolu bulundu. | 18 dalın özgün kararlarını aynı adres ve aday anahtarlarında sınama |
| P514–P517 | Özgün iyelik çiftleri, uzak tamlayan, öbek sınırı ve aynı çözümleme yolunda kişi kanıtı | 19.252 konumda dört bağlı aşama, 16.869 eş çiftte kişi karşılaştırması |
| P518–P519 | Yerel zarf ile öbek ve yüklem bağlantısı | 2.339 konumda iki bağlı aşama, kişi kanıtıyla olası çatışmalar |

18 dal ile altı aşama farklı birimler. P514 eski kişi yordamlarını çağırıyor ve sonraki aşamalar önceki kararları kullanıyor. Bunları toplayarak bağımsız algoritma sayısı çıkarmıyoruz. P501’deki 12 işaret tek başına hiçbir dalın bütün gereksinimlerini karşılamıyor. K13.6 için P502’de 19 bağlantı var fakat kaynak yoluna erişilemediğinden bu dalın doğruluğu açık. 44 dalın bir bölümü önceki dar deneylerde zaten çalışıyor. Toplu kullanım için girdi ve çıktılarını ortak biçime taşımak gerekiyor.

## Önceki ölçümler ne söylüyor?

Aşağıdaki sayılar **önceki TRAIN kayıtlarından** geliyor. P520’nin birlikte çalışma süresi ve kararları kullanıcı koşusundan sonra belli olacak.

| Yöntem | Kaynakla uyuşan tek öneri / değerlendirilebilir tek öneri | Uyum | Eski doğru seçime ters |
|---|---:|---:|---:|
| [P502 ortak koşul](../p502_ortak_isaret_maliyeti/SONUC.md) | 2.194 / 2.897 | %75,7 | 72 |
| [P502 bir aday yolunun desteği](../p502_ortak_isaret_maliyeti/SONUC.md) | 5.840 / 8.377 | %69,7 | 246 |
| [P518 yerel](../p519_obek_yuklem_bagi/KOSU-INCELEMESI.md) | 41 / 42 | %97,6 | 0 |
| [P519 öbek ve yüklem](../p519_obek_yuklem_bagi/KOSU-INCELEMESI.md) | 58 / 89 | %65,2 | 4 |

P502’de önceki seçiciyle karşılaştırılabilen tek önerilerde ortak koşul 3 düzeltme karşılığında 72, geniş koşul 14 düzeltme karşılığında 246 doğru seçimi riske attı. P519’da odaktaki 12 yeni öneri doğruydu. Bütün panelde ise 48 değişikliğin 17’si doğru, 31’i yanlıştı. 1.834 kişi uyumundan 19’u kayboldu. Bu iki deneyin kapsamları farklı. Yüzdeler tüm sözcüklerin çözülme oranı veya bağımsız başarı tahmini olarak kullanılamaz.

[Önceki geniş taramada](../p502_ortak_isaret_maliyeti/SONUC.md) 27.512 cümle için 42,315 saniye, izlerin değerlendirilmesi için ayrıca yaklaşık 13,829 saniye ölçüldü. Önbellek ve biçim denetimi ilk sürenin yaklaşık 22,93 saniyesini aldı. Her karar değişiminde bu ön işlemleri tekrarlamamak mantıklı. P520’de tam ve artımlı karar hesaplarını **aynı kaydedilmiş kanıtlarda** karşılaştıracağız. İndeks maliyeti tasarrufu aşarsa bu boyutta tam karar taraması daha uygun olabilir.

## Sonucu nasıl okuyacağız?

- Altı koşulda tam ve artımlı kararlar konum konum aynı olmalı. Başlangıca dönüş ayrıca doğrulanır.
- Yeni doğru, yeni yanlış, eski doğru kaybı, eski seçiciyle çelişki ve erteleme ayrı sütunlardır. Kişi kararı ile tam morfolojik yol ayrı değerlendirilir.
- Yeni hata veya kayıp üreten koşul inceleme için işaretlenir. Bir koşulun iyi görünmesi üretim kararı doğurmaz. Tekrarlanan TRAIN denetimi yeni sözcüklere genellemeyi kanıtlamaz.
- Karar aşamasına etiket ve eski seçici tercihi verilmez. Adayı eksik 8.050 konum ile diğer 468 konum yanlış seçici kararı sayılmaz. P21, eğitim etiketleri ve model çıktıları korunur. Eğitim, ağ, kalibrasyon ve kapalı TEST yok.

Kaynaklar arasında [P501 işaret denetimi](../p501_isaret_erisimi/SONUC.md) ve [P519 inceleme kaydı](../p519_obek_yuklem_bagi/kosu_incelemesi.json) da var. Bu çalışma bir ajan taslağıdır.
