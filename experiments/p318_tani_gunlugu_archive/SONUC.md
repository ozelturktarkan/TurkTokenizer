# P318 · “Tanı günlüğü’nü” ile “Tanı Günlüğü’nü”

16 Aralık 2026 · [Desen kayıtları](DESENLER.md) · [Konum konum gerekçeler](DESENLER.md) · Kararlar (yerel kayıt) · [Sayım](summary.json) · [Kaynaklar](KAYNAKLAR.md) · [Makbuz](receipt.json)

**Üç yönergede de “Tanı günlüğü” tıklanacak öğenin adı.** Son sözcükteki *-ü* tamlamayı, *-nü* belirtme hâlini gösteriyor. İkinci sözcüğün üç kaynak etiketini de korudum. Üç değişiklik önerisi ilk sözcükteki **Tanı** için.

## Bir harfin değiştirdiği adaylar

[Desen kayıtları](DESENLER.md) ardışık TRAIN kayıtları. Ham cümlelerde yalnız bir karakter farklı.

> İşlemler'in ardından Bağlanma ve Raporlama bölümünde Tanı **g**ünlüğü'nü tıklatın .
>
> İşlemler'in ardından Bağlanma ve Raporlama bölümünde Tanı **G**ünlüğü'nü tıklatın .

| TRAIN adresi | Kaynak yazımı | Kök türü | İlk çözümleme | Fiziksel yol | Tekil anahtar |
|---|---|---|---:|---:|---:|
| 2.1.3645/10 | günlüğü'nü | NOUN | 0 | 0 | 0 |
| 2.1.4361/7 | günlüğü'nü | NOUN | 0 | 0 | 0 |
| 2.1.4362/7 | Günlüğü'nü | PROPN | 8 | 2 | 1 |

[Desen kayıtları](DESENLER.md) iki ayrı tıklama komutu içeriyor. İlki “İşlemler’i”, ikincisi “Tanı günlüğü’nü” seçtiriyor. “Günlüğe Kaydetme ve Raporlama” bölüm adı.

P21’in [kök denetiminde](../early/P011/grammar_p11.py) kesmeli sözcük için özel ad türü, özel ad adayı için de büyük başlangıç harfi gerekiyor. Bu yüzden iki küçük harfli konumda **NO_NATIVE_PATH** var. [Desen kayıtları](DESENLER.md) için 12 TRAIN konumunun tamamında beklenen ad kökü ve çekim yolu mevcut.

Büyük harfli **Günlüğü’nü** için iki ayrı sözlük girdisi aynı `günlük/PROPN + POSS_3_SING + CASE_ACC` anahtarına ulaşıyor.

| Sözlük kökeni | Kök ID | İyelik *-ü* | Belirtme *-nü* |
|---|---:|---:|---:|
| günlük sıfatı | 278491 | 224060 | 223478 |
| günlük adı | 293607 | 224060 | 223478 |

Kesme bir yerleşim parçası. [Desen kayıtları](DESENLER.md) kök kimlikleri farklı, kanonik anahtarları aynı. Bu konumun karşıt adaylı eğitim üstverisinde satırı yok. Tam ve iç sayımlarda kaynak anahtarı var. İki fiziksel yoldan hangisinin seçildiği hakkında çıkarım yapmadım.

Aynı belgedeki [Desen kayıtları](DESENLER.md) küçük harfli beş örneğin tamamında ve büyük harfli 15 örneğin üçünde yol eksik. Büyük harf yeni bir adayı mümkün kılıyor. Arayüzde geçen özgün yazımın hangisi olması gerektiği bu kayıtlardan kesinleşmiyor.

## Üç başlıkta ortak kök sorunu

[Desen kayıtları](DESENLER.md) sözcüğü 2.1.3645/9, 2.1.4361/6 ve 2.1.4362/6 adreslerinde P8’den beri `tan+Noun+A3sg+P3sg+Nom` etiketli. Bu çözümlemede son *ı* iyelik eki sayılmış. Burada günlük türünü belirten yalın **tanı** adı bağlama uyuyor. İyelik ekini “günlüğü” taşıyor.

| Okuma | Parçalar | Kimlikler |
|---|---|---|
| Kaynak | Tan + ı | 59003 + 224054 |
| Öneri | Tanı | 59054 |

Önerdiğim `tanı+Noun+A3sg+Pnon+Nom` üç konumda da P15 seçeneklerinde ve P21 adaylarında var. İlk sözcüğün büyük harfi korunuyor.

TRAIN’de “tanı koyabilirsiniz” ve CALIB’de “spesifik tanı konulabilir” (yerel kayıt) aynı ad okumasını destekliyor. CALIB 3.116.14/5 için kayıtlı model kararı da kaynak gibi “tan + ı” yolunu seçmiş. Bu örnekte kaynakla eşleşme, kökün bağlama uygunluğunu tek başına doğrulamıyor. İki karşılaştırma üç öneriye katılmadı. Ölçüm değiştirilmedi.

## Kapsam ve devam

Geliştirme amaçlı ajan incelemesi. Üç yazım korundu. Eğitim etiketleri, P21 ve üretim değişmedi. Adayı bulunmayan iki konum seçici hatası sayılmadı. Model veya deney çalıştırılmadı. Kapalı TEST açılmadı.

[Desen kayıtları](DESENLER.md) 27.273 adres ve 349 kart var. 123 TRAIN ve bir CALIB adresinin 71’i arşive yeni eklendi.

**P319 için** [Desen kayıtları](DESENLER.md) karşılaştıralım. Dört konumu inceleyip 3.346.16/18 adresindeki P23 kararını kontrol olarak kullanalım. Özellikle “uyarıları için” ile “uyarıları … yönetebilir” arasındaki görev farkı önemli.
