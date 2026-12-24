# P418 · Tamlayan–tamlanan koşusunun incelemesi

17 Aralık 2026 · Ana TRAIN · Koşu (yerel kayıt) · 63 çift ve eksik uçlar (yerel kayıt) · [Koşu makbuzu](runs/20261217T190407922926Z/receipt.json) · İnceleme makbuzu (yerel kayıt)

**Beklenen açık tamlayanlar 55 hedefin 50’sinde eksiksiz olarak adaylar arasında bulundu. Destekli bağ çıkmadı.** Beş hedefte algoritma tek bir varsayım bildirdi. Beşinin de tamlayan adresi önceki taslakla uyuştu. Hiçbirinde dört bağlam işareti kesin kanıt olarak verilmedi.

## Kapsam ve karar

| Hedef durumu | Beklenen bütün uçlar var | Bir kısmı var | Beklenen uç yok | Önceki taslakta açık bağ yok | Toplam |
|---|---:|---:|---:|---:|---:|
| Destekli | 0 | 0 | 0 | 0 | 0 |
| Koşullu varsayım | 5 | 0 | 0 | 0 | 5 |
| Engellenen çift var | 45 | 1 | 0 | 6 | 52 |
| Yerel çift yok | 0 | 0 | 4 | 40 | 44 |
| **Toplam** | **50** | **1** | **4** | **46** | **101** |

- Eksiksiz aday kapsamı **50/55 (%90,9)**. Aynı metin ve sözcük sırası bir kez sayılınca **49/54**. Beş varsayım da farklı konumlarda kaldı. Bunlar çıkarım doğruluğunu ölçmüyor.
- Bir hedefte iki tamlayan kayıtlı. Böylece karşılaştırılacak 56 ayrı ilişki var. Hedeflere gelen 63 çiftin 51’i kayıtla eşleşti. Kalan 12 çiftin tümü engellendi. Altısı beklenen bağın yanında fazladan bir rakipti. Altısında önceki taslakta açık bağ yoktu.
- 97 cümlenin tümünde 196 olası çift var. Bunların 188’i engellendi, sekizi varsayım olarak kaldı. Sekizden yalnız beşi karşılaştırılan hedeflere ait. 101 hedef dışındaki üç varsayımın bağımsız doğrulaması yok.

## Neden destekli bağ çıkmadı?

Dört yazımda da tamlananın birden fazla morfolojik yolu var. “Bölümü” ve “kısmı” için belirtme ile iyelik yarışıyor. “Bölümünü” için ikinci ve üçüncü kişi iyeliği aynı yüzeyde buluşuyor. [İlk sürüm](bag.py) destek vermek için her iki uçtaki **bütün** aday çiftlerinin uyumlu olmasını istiyor. Tamlamanın çözmesi beklenen belirsizlik, ilişkiyi destekli saymayı baştan engelliyor. 63 çiftin tamamında tamlanan tarafında rakip okuma, niteleyici alternatifi ve olası zincir uyarısı da var.

Bağ varsayılınca 51 eşleşen çiftin tamamında tamlanan için arşivdeki anahtar tek başına kalıyor. Ancak **fazladan gelen 12 çiftin her birinde de** tek bir tamlanan anahtarı kalıyor. Bu yüzden tek anahtar kalmasını ilişkinin doğruluğuna kanıt sayamayız.

| Karşılaştırılan varsayım | Tamlanan adresi |
|---|---|
| Sayının kesirli bölümü | 2.1.3760/2 |
| gövdesinin üst bölümünü | 1.15.141/6 |
| içeriğinin bir bölümünü | 2.1.1128/3 |
| Listenin bir bölümünü | 2.1.3672/2 |
| adının bir bölümünü | 2.1.5291/17 |

Bu beşinde K03.1 ve K03.2 yalnız bağ varsayımı altında etkinleşti. K04.2 ve K05.4 için ek ortak özellikler sağlanmadı. P416 tamlanan tarafında her seferinde iki adayla çekimser kaldı. Anahtarı teke indiren, iki ucun koşullu kişi uyumuydu.

## Hangi ilişkiler kayboldu?

| Hedef | Arşivdeki öbek | Kayıtta görülen sınır |
|---|---|---|
| 3.11.16/5 | Kredinin yaklaşık 200 milyon dolarlık bölümü | 200 sayısı morfolojik sözcük akışında yok. |
| 3.35.25/18 | akvaryumun Predetor ve Kelp Forest adlı iki bölümü | Predetor ile Kelp için aday yok. “ve” de kesit sınırı. |
| 3.97.36/15 | notunun “sonuç” bölümü | İki tırnak akışı kesiyor. |
| 2.1.5579/5 | defterinin tümünü veya bir bölümünü | “veya” sonrasına ortak tamlayan geçmiyor. |
| 3.93.40/11 | gücünün ve sermayesinin önemli bölümünü | Yalnız “sermayesinin” çifti var. “gücünün” bağı “ve” sınırında kalıyor. |

## P419 için öneri

**Önce rakip başın kendi öbeğinde mümkün olup olmadığını kontrol edelim.** “Evin o bölümü kimsenin uğradığı bir yer değildir” cümlesinde “Evin → bölümü” yalnız çoklu baş gerekçesiyle durdu. Rakip “Evin → uğradığı” bağı arada bir başka iyelik veya ilgi ucu bulunması ve açıklanamayan ara birim nedeniyle zaten engellenmişti. “Kimsenin → uğradığı” ayrıca kayıtlı. Uzaklığı tek başına belirleyici yapmadan bu yapıları karşılaştırabiliriz.

1. Yedi eşleşen çiftin tek kapsam engeli birden fazla baş. Yedisinde de rakip başın hem arada rol hem açıklanamayan ara birim uyarısı var. Bağları silmeden, kendi başına kapsam sorunu olan rakiple gerçekten yarışan başı ayrı saymayı sınayalım.
2. On üç eşleşen çiftin tek kapsam engeli fiilimsi uyarısı. Dokuzunda işaretli sözcüklerin her birinde işaretsiz yol da var. “Bankacıların bir bölümü” örneğinde 12 tamlayan yolundan sekizi bu uyarıyı üretiyor. “Diskin veri içeren kısmı” örneğinde ise “içeren”in iki yolu da sıfat-fiil. Bir adayın uyarısını sözcüğün bütün yollarına yaymanın etkisini ayrı ölçelim.
3. Beş mevcut varsayımı, 12 fazladan çifti ve hedef dışındaki “Bölümü daraltmak **için diski** yeniden biçimlendirmeye gerek yoktur” örneğini izleyelim. 2.1.6122/2–3 konumlarında “için” sözcüğünün ilgeç okuması yanında “iç + ilgi” adayı var. Bu yanıltıcı bağ varsayım düzeyinde kalmış. Yalnız uyumlu bir yol bulmak yeterli olmaz.

İlk iki grupta toplam 16 konum bulunuyor. Bunlar incelenecek ortak koşulları gösteriyor. Kapsam engeli kalksa bile rakip morfolojik okumalar kalabilir. Bu sayı beklenen kazanç olarak kullanılmamalı. Yeni deney başlatılmadı.

## Doğrulama

[Hazırlık makbuzu](preparation.json), 26 kaynak ve 13 paket dosyası, [koşunun dört çıktısı](runs/20261217T190407922926Z/receipt.json) ve 24 yapay sınamanın tamamlanma kaydı denetlendi. [Kayıt incelemesi](inceleme.py) yalnız kaydedilmiş çiftleri, hedefleri, önbellek anahtarlarını ve önceki taslakları karşılaştırır. Çıkarıcı yeniden çağrılmadı. P21, A2/A3, kaynak etiketleri, üç yazım ve 52 eski aday eksikliği korundu. Kapalı TEST açılmadı. Bu karşılaştırma aynı geliştirme arşivine ait ajan taslaklarına dayanır.
