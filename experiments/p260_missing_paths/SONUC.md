# P260 · P259’da eksik kalan kaynak yolları

**767 konum · 601 ham yazılış · 582 biçim · 51 belge**

392 konumda aday yok. 375 konumda başka yollar var. Tüm adaylar dikkate alınınca 12 konumda seçili yoldan daha yakın bir kök veya kök türü bulundu.

Kaynak kök yazılışı 430 konumda P21’in sözlük envanterinde yok. Bunlar 305 ayrı kök yazılışı. Bu sayılar eklenecek madde sayısını vermez. Özel adlar, yazım, kaynak çözümlemesi ve kök sınırı ayrıca incelenmeli.

P21 iç geliştirme arşivi kullanıldı. Yalnız yeni biçimlerdeki eksik yollar incelendi. Kaynak yolu varken başka yol seçilen 346 konum dışarıda. Yeni A2 veya A3 ölçümü, bağımsız doğruluk iddiası, eğitim ve TEST erişimi yok.

Koşu dizininde cases.json her geçişi, inventory.json kanonik anahtarları ve fiziksel izleri, KAYITLAR.md bağlamları gösterir. Biçim, kök ve belge sayıları her satırda ayrıca tekilleştirilir. Aynı biçim veya belge birden çok gruba girebilir.

## İki başlangıç grubu

| Grup | Konum | Aday yok | Aday var | Biçim | Kök ve tür | Belge |
|---|---:|---:|---:|---:|---:|---:|
| Aday yok | 392 | 392 | 0 | 314 | 295 | 47 |
| Başka aday var | 375 | 0 | 375 | 269 | 237 | 50 |

## Seçilen yol ile bütün adayların karşılaştırması

| Kaynağa göre | Seçilen yol | Tüm adaylarda en yakın eşleşme |
|---|---:|---:|
| Aday yok | 392 | 392 |
| Kök yazılışı farklı | 188 | 177 |
| Kök aynı, tür farklı | 162 | 170 |
| Kök ve tür aynı | 25 | 28 |

Önce aynı kök ve tür, ardından aynı kök yazılışı aranır. Hiçbir adayın tam yolu kaynağa eşit olamaz. Böyle bir eşleşme görülürse koşu durur.

## İlk gözlenebilen ayrım

| Grup | Konum | Aday yok | Aday var | Biçim | Kök ve tür | Belge |
|---|---:|---:|---:|---:|---:|---:|
| Kök yazılışı sözlükte yok | 430 | 291 | 139 | 338 | 312 | 46 |
| Kök var, kaynak türü yok | 205 | 46 | 159 | 132 | 119 | 39 |
| Kök ve tür var, yüzey aramaya uygun değil | 0 | 0 | 0 | 0 | 0 | 0 |
| Kök ve tür var, yüzeyde başlangıç bulunmuyor | 34 | 25 | 9 | 30 | 28 | 19 |
| Başlangıç var, ad veya kesme kuralı engelliyor | 13 | 6 | 7 | 9 | 8 | 6 |
| Başlangıç uygun, aynı kök ve türde yol yok | 57 | 24 | 33 | 52 | 38 | 30 |
| Aynı kök ve türde aday var, kalan yol farklı | 28 | 0 | 28 | 22 | 20 | 17 |

Her geçiş tek satıra girer. Başlangıç denetimi P21’in ham biçim, gövde ve giriş kurallarını izler. Başlangıçtan sonra yolun eksik kalması ek kuralı, yüzey, temsil veya kaynak farkından gelebilir. Bu tablo tek başına hangi geçişin yanlış olduğunu göstermez.

## Sabit sözlük envanteri

| Grup | Konum | Aday yok | Aday var | Biçim | Kök ve tür | Belge |
|---|---:|---:|---:|---:|---:|---:|
| Kök yok | 430 | 291 | 139 | 338 | 312 | 46 |
| Yalnız başka tür | 205 | 46 | 159 | 132 | 119 | 39 |
| Kök ve tür mevcut | 113 | 46 | 67 | 98 | 80 | 42 |
| Kök ve tür yalnız ek okumada | 19 | 9 | 10 | 15 | 14 | 9 |

Tam kök yazılışı ve başlangıç türü kullanılır. Ek okumalar P21’in ad, yazım, bağlı gövde ve birleşik gövde kayıtlarını içerir. Bunlar ayrı bir ön sözlük maddesi sayılmaz.

## Etiketli eğitim desteği ile sözlük kesişimi

| Eğitimde | Kök yok | Yalnız başka tür | Kök ve tür mevcut | Yalnız ek okumada | Toplam |
|---|---:|---:|---:|---:|---:|
| Kök yazılışı görülmemiş | 383 | 166 | 26 | 10 | 585 |
| Yalnız başka türle görülmüş | 8 | 4 | 1 | 1 | 14 |
| Aynı kök ve tür görülmüş | 39 | 35 | 86 | 8 | 168 |

## Birlikte görülebilen inceleme işaretleri

| Grup | Konum | Aday yok | Aday var | Biçim | Kök ve tür | Belge |
|---|---:|---:|---:|---:|---:|---:|
| Kaynağın başka bir çözümlemesi adaylarda var | 101 | 0 | 101 | 77 | 63 | 33 |
| A3’ün seçimi kaynak alternatiflerinde var | 84 | 0 | 84 | 63 | 52 | 32 |
| Aynı kökte NOUN ve PROPN ayrımı | 113 | 0 | 113 | 68 | 68 | 31 |
| Aynı belgede kesmeli özel ad karşılığı var | 19 | 18 | 1 | 12 | 12 | 7 |
| Kaynak kökü özel ad | 183 | 109 | 74 | 129 | 113 | 37 |
| Kaynak kökü farklı madde başının gövdesi | 3 | 2 | 1 | 3 | 3 | 3 |
| Aynı türde, vurgu veya düzeltme işareti farklı kök | 12 | 11 | 1 | 10 | 7 | 5 |
| İşaret farkıyla başka türde kök kaydı var | 38 | 29 | 9 | 21 | 14 | 9 |
| Ham sözcük başı ile kökte işaret farkı | 26 | 25 | 1 | 15 | 10 | 6 |
| Kesme işareti var | 87 | 79 | 8 | 77 | 69 | 26 |
| Kaynak, yüzeyi eksiz kök olarak almış | 357 | 150 | 207 | 234 | 234 | 43 |
| Kaynak eksiz, daha kısa kökten türemiş aday var | 72 | 0 | 72 | 39 | 39 | 26 |
| Aynı kök, tür ve ek adları, farklı tür geçişi veya son tür | 7 | 0 | 7 | 4 | 4 | 4 |
| Kaynakta yalnız çoğul olayı var, aday eksiz | 3 | 0 | 3 | 1 | 1 | 1 |
| Yerli analiz var, kanonik aday yok | 14 | 14 | 0 | 13 | 13 | 10 |
| Ek desenine etiketli destek yok | 17 | 0 | 17 | 17 | 14 | 13 |
| Başka bir aday, kaynak köküne seçili yoldan daha yakın | 12 | 0 | 12 | 10 | 7 | 10 |

İşaretler toplanmaz. Kaynak alternatifleri P15 kaydındaki diğer çözümlemelerdir. A1 adaylarıyla kesişmeleri, seçili yorumun doğruluğunu kanıtlamaz. Vurgu ve düzeltme işaretleri yalnız karşılaştırmada kullanıldı. Özel adlar ve kısaltmalar ayrıca okunmalı.

## İzlenebilirlik

Arşivden 601 ham yazılış alındı. Arşiv dışı sabit A1 çağrısı 0. Ham yazılışların dağılımı P11_TRAIN (553), P21_DELTA (48).

A1 sözleşmesi `5b91c209c17834816a2c8a07ab70e3a0880ed6e6c1f612c9e2534e4fde2e10b6`. P259 koşusu 20261215T091030921930Z.

Kararlı sözlük, morfotaktik kurallar, kimlikler ve kaynak etiketleri korundu.
