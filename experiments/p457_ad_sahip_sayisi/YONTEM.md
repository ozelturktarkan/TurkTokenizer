# P457 · Adın sayısıyla sahibin sayısını ayrı sınama

## Doğal örnekler

[P456 incelemesinde](../p456_nesne_hali/KOSU-INCELEMESI.md) üçer aday kalan altı konumun tamamı önceden ayrıldı. Aynı cümledeki iki hedef farklı başlangıçlara sahip. Beş cümle kaydı ve beş farklı içerik imzası var. İlgi kontrolü altı hedefin dışında kalır.

| Adres | Bağlam | Grup |
|---|---|---|
| 2.1.5619/5 | günlük dosyalarını açabilir | Ana |
| 2.1.5619/9 | geçmiş verilerini görüntülerken | Ana |
| 2.1.5620/16 | performans verilerini görüntüleyemez | Ana |
| 2.1.5623/5 | performans verilerini görüntüleyebilir | Ana |
| 2.1.5644/4 | performans verilerini … görüntülemek | Ana |
| 2.1.5662/20 | günlük verilerini görüntüleyebilirsiniz | Ana |
| 2.1.2466/7 | en son tarihin verilerini görüntüler | Ayrı ilgi kontrolü |

## Hangi yollar karşılaştırılıyor?

| Dal | Adın sayısı | İyelik biçimi | P21 olay sırası |
|---|---|---|---|
| K05.1 | Çoğul | Üçüncü tekil | NUMBER_PL + POSS_3_SING + CASE_ACC |
| K05.2 | Çoğul | Üçüncü çoğul | NUMBER_PL + POSS_3_PLUR + CASE_ACC |
| K05.3 | Tekil | Üçüncü çoğul | POSS_3_PLUR + CASE_ACC |

P416’nın bu üç okuması içinde karşılaştırma yapılır. Aynı doğrudan ad tabanında, aynı dış hâlde üç yolun her biri bulunmalıdır. İç türetimli ve ikinci kişi adayları fiziksel kümede kalır. Aday sırası, kaynak etiketi ve hedef yazımı kararı belirlemez. Tekil iyelik işareti her bağlamda tek bir somut sahibi kanıtlamaz.

## Kanıtların ayrılması

[Tarama](izler.py) P453’teki 84 cümle ve 1.220 sözcüğü kullanır. P456’dan yalnız nesne varsayımı ile iyelik ve belirtme yapısının birlikte bulunup bulunmadığı aktarılır. Eski tekil seçimler, K04.3 çıkışı olan anahtar listesi ve P435 etiketleri sayı işlevine verilmez. İlgi kontrolünde de bütün P21 yollarından başlanır. P416’nın 55 ayrı kontrol adresi kanıt vermez.

[Ortak işlev](bag.py) üç ayrı soruyu kaydeder.

1. **Adın sayısı için ayrı kanıt var mı?** Sınırlı bir yakın niteleyici kümesinde “çeşitli” çoğul, “tek” ve “biricik” tekil işareti olarak denenir. Sıfat desteği gerekir. Ad, zamir veya fiil rakibi varsa bu işaret kullanılmaz. “Bir”, yalın ad, çoğul özne ve yüklemin kişi eki kendi başına yetmez.
2. **Tamlayan kim, hangi uyumu destekliyor?** Bitişik ilgi adayı veya tanınan sayı niteleyicisinin hemen önündeki ilgi adayı aranır. Basit tekil adın ilgi okuması ve “onun” tekil, “onların” çoğul uyumu için koşul sağlar. Çoğul ad tamlayanı görülürse tamlayanın sayısı kaydedilir, tekil iyelik uyumu da mümkün olduğu için seçim zorlanmaz. İki ilgi adayı, belirsiz sayı, grup sınırı, noktalama, eksik arama veya kontrol adresi aşılmaz. “Tarihin” için ilgi dışındaki sol yollar da yazılır.
3. **İki kanıt aynı adayda birleşiyor mu?** P416’da her dalın olay dizisi ayrı bir varsayımla sınanır. Bu biçim denetimi bağlam gözlemi sayılmaz. Doğrudan dal desteği için hem ad hem iyelik işareti gerekir. Yalnız bir işaretle tek seçenek kalırsa koşullu seçim olarak raporlanır. Örneğin tekil uyum üçlü içinde yalnız K05.1 ile uyumludur. Bundan adın çoğulluğunun ayrıca gözlendiği sonucu çıkmaz. Çelişkide seçim ertelenir.

Biçim, yalnız ad, yalnız sahip ve ortak koşul karşılaştırılır. Her konumda ortak liste iki tekil karşılaştırmanın kesişimidir. Tamlayan kapatıldığında ilgi kontrolünün nasıl değiştiği ayrıca gösterilir.

## Ayrı tamlama varsayımı

Tür bildiren yalın ad ile aynı baş kökü başka bir cümlede farklı bir dış hâlle geçiyorsa üçüncü tekil iyelik işaretini tercih etmenin etkisi ayrıca gösterilir. Yalın adın sıfat, fiil veya zamir rakibi, yakın ilgi tamlayanı ya da bağımsız sayı işareti varsa bu tercih uygulanmaz. Aynı metnin tekrarları ve aynı dış hâl tanık sayılmaz. Bu karşılaştırma, kullanımın kalıplaşmış olduğu varsayımını araştırır. Ana sonuca veya doğrudan dal kanıtına eklenmez. Tanıklar aynı geliştirme belgesinden gelir.

## Sınamalar ve ölçüm

Doğal izler kapandıktan sonra her ana konumun fiziksel aday kümesi korunur ve yalnız sol tarafta üç yapay girdi denenir. “Onun + çeşitli”, “onların + çeşitli”, “onların + tek” işaretleri sırasıyla K05.1, K05.2 ve K05.3 için tasarlanmıştır. Bunlar denetimli aday dizileridir. P21’den geçirilmiş yeni cümle veya bağımsız dil etiketi sayılmaz. Toplam 18 karşılaştırma ve [43 birim sınaması](kontrol.py) kullanıcı başlattığında çalışır.

Kaynak yolunun kümede bulunması, tek doğru kaynak eşleşmesi, farklı tek yol, çoklu öneri ve boş küme ayrı sayılır. Altı kaynak anahtarı da K05.1 biçimindedir. K05.2 ve K05.3 için doğal olumlu örnek bulunmadığından bu iki dalın genelleme başarısı ölçülemez. Önceki üç ad–sıfat farkı ve iki “belirtmedikçe” kaydı açık kalır. P456, P455 ve P454 sonuçları kayıttan korunur. 49 eski kontrol, iki ek konum ve P455’teki iki ayrı konum ana gruba katılmaz.

Bu paket yalnız öneri üretir. P21, A1 sözleşmesi, etiketler ve üretim korunur. A1–A2–A3 eğitimi, kalibrasyon ve kapalı TEST yok.
