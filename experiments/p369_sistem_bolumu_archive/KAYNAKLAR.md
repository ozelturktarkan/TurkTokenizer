# P369 · Kayıt izi ve denetimler

[Sonuç](SONUC.md) · [Desenler](DESENLER.md) · [Makbuz](receipt.json)

## İki cümledeki üç adres

[Desen kayıtları](DESENLER.md) üç konum ve bunların iki cümlesindeki 28 sözcük ve noktalama konumunu aktardı. Kaynak izleri (yerel kayıt) ve TRAIN kayıtları (yerel kayıt) üzerinden P8, P12 ve P15’te üç etiketin de `bölüm+Noun+A3sg+Pnon+Acc` olduğu doğrulandı. P23 ile bu dilimde ortak kayıt yok.

| Adres | P8 satırı | P15 satırı | P21 üstveri satırı | Birim | İşaret | Taslak tercihi |
|---|---:|---:|---:|---:|---:|---:|
| 2.1.1195/3 | 130215 | 8392 | 58697 | 6 | 253564 | 253565 |
| 2.1.1195/6 | 130218 | 8392 | 58699 | 12 | 253570 | 253571 |
| 2.1.1197/1 | 130243 | 8394 | 58713 | 2 | 253630 | 253630 |

Dosya satırları birden, sözcük, birim ve aday dizinleri sıfırdan başlıyor. İlk iki hedef (yerel kayıt) aynı cümle imzasını taşıyor. Ayrı sözcük ve aday dizinlerine sahipler. İki öneri de `bölüm+Noun+A3sg+P3sg+Nom` yönünde ve bu çözüm P15 adayları arasında zaten bulunuyor.

## Kapsam

Tarama (yerel kayıt) P15 TRAIN’de 27.512 cümle ve 364.498 konumu kapsıyor. Her hedef için aynı belgedeki önceki ve sonraki ikişer kayıtla birlikte yedi cümlelik bir pencere var. Bağlam dosyasında (yerel kayıt) karşılaştırmalarla birlikte 20 belgeden 62 cümle kaydı, 60 ayrı metin ve 1.228 konum bulunuyor. 1.110 konum önceki arşivde vardı. Yeni 118 adresle toplam 73.405 oldu.

- [Desen kayıtları](DESENLER.md) iki hedef cümle arasındaki kayıt. “Bölüm” ve “sürücü” yalın biçimlerinin P21 kök ID’leri 104664 ve 55614. Sonraki cümlede bunlara sırasıyla 223454 ve 223466 ekleniyor. İki ekin kanonik görevi CASE_ACC.
- [Desen kayıtları](DESENLER.md) “sistem” veya “önyükleme”den hemen sonra “bölüm” ile başlayan bir yazım var. [Desen kayıtları](DESENLER.md) böyle bir yazımdan hemen sonra “veya” geliyor. Gruplar 2.1.1195/3’te kesişiyor. Toplamlar birbirine eklenmedi.
- [Dört konumda](karsilastirma.json) “bölümü”nün hemen öncesinde “o”, “bu” veya “şu” var. Türkçe küçük harfe çevirme yalnızca tarama için kullanıldı. “O bölümü veya sürücüyü” dışındaki üç konum (yerel kayıt) sonraki aşamaya ayrıldı.

## Adaylar ve işaretler

P11 kaynak kayıtları (yerel kayıt) ve P21 farklarıyla 39 yazımın önbelleği (yerel kayıt) derlendi. 182 aday yolunun (yerel kayıt) yüzeyleri 345.127 ID’lik sözlükteki parçalarla doğrulandı. 102 kanıt konumunun (yerel kayıt) 90’ında üstveri, 12’sinde tekil sıklık anahtarı var. Bu konumlarda eksik yol kaydı bulunmuyor.

Üç hedefte (yerel kayıt) aynı üç yol var. 104664 + 223454 belirtme, 104664 + 224060 üçüncü tekil iyelik, 104556 + 224038 + 223454 ise “bölü + m + ü” okuması. “Önyükleme” için kaynak 91710 + 223153 yolunu işaretliyor. Öbekler ve cümleler arası bağlar (yerel kayıt) ayrı kaydedildi.

Doğal iç eğitimde (yerel kayıt) 44 küçük ve beş büyük baş harfli yazım aynı belirtme anahtarını taşıyor. Kökten bağımsız belirtme deseni 3.426, iyelik deseni 9.324 kez işaretli. P17 her desene 144 işaret ekliyor. Ortak sayımlar üç kez toplanmadı.

Geçmiş seçimler (yerel kayıt) önceki 23 adres, üç yeni hedef ve sıradaki üç karşılaştırma için kontrol edildi. Tek iç seçim (yerel kayıt) P366’daki 3.232.13/4 adresinde. P369 hedefleri ve P370 önerileri iç eğitimde. Model başarımı ölçülmedi. İnsan doğrulaması ve otomatik düzeltme yapılmadı.
