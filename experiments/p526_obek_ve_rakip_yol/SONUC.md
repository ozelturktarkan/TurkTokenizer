# P526 · Öbek sınırı ve rakip çözümleme yolları

P525 ek koşuluna göre 41 kayıp, 15 farklı yanlış ve 6.586 koruma aynı TRAIN taramasında ölçüldü.

- **P526 dar** önceki 41 kayıptan 16 tanesini geri kazandı, 15 farklı yanlıştan 7 tanesini düzeltti. 6.579 eşleşme korundu, 7 eşleşme kaybedildi. Net değişim +16.
- **P526 ek** önceki 41 kayıptan 19 tanesini geri kazandı, 15 farklı yanlıştan 8 tanesini düzeltti. 6.575 eşleşme korundu, 11 eşleşme kaybedildi. Net değişim +16.

Beş aday eksikliği ayrı tutuldu. Kaynak etiketi ve üretim değişmedi. Eğitim yapılmadı.

## 56 karar ve koruma

| Koşul | Geri kazanım / 41 | Düzeldi / 15 | Kalan / 56 | Farklı yanlışa geçti | Korundu / 583 | Sabit / 6.003 | Kayıp | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| P525 ek | 0 | 0 | 56 | 0 | 583 | 6.003 | 0 | 0 |
| P526 dar | 16 | 7 | 33 | 0 | 576 | 6.003 | 7 | 16 |
| P526 ek | 19 | 8 | 29 | 2 | 572 | 6.003 | 11 | 16 |

P525’in karar değiştirdiği 644 konumda 583 önceki kazanım, 56 uyuşmazlık ve beş aday eksikliği var. 6.003 eski eşleşme P525 yolunda sabit tutuldu. Farklı bir yanlışa geçiş kalan sayısına dahildir.

## Dal sonuçları

| Dal ve koşul | Odak | Koruma | Düzeldi | Kayıp | Net | Ölçülemeyen değişim |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| K02.2 Belirleyici ve ad · P526 dar | 9 | 4.217 | 4 | 0 | 4 | 0 |
| K02.2 Belirleyici ve ad · P526 ek | 9 | 4.217 | 4 | 0 | 4 | 0 |
| K16.2 Gelecek sıfat-fiili · P526 dar | 15 | 495 | 9 | 7 | 2 | 0 |
| K16.2 Gelecek sıfat-fiili · P526 ek | 15 | 495 | 12 | 10 | 2 | 0 |
| K15.3 -CA nitelemesi · P526 dar | 5 | 773 | 3 | 0 | 3 | 0 |
| K15.3 -CA nitelemesi · P526 ek | 5 | 773 | 3 | 0 | 3 | 0 |
| K04.2 Tamlayan ve iyelik · P526 dar | 27 | 1.101 | 7 | 0 | 7 | 0 |
| K04.2 Tamlayan ve iyelik · P526 ek | 27 | 1.101 | 8 | 1 | 7 | 0 |

## Aday eksikleri ve kaynak incelemesi

Dört kök ve bir tür eksikliğinde değişim yalnız izlenir. Bu kararlar kazanım veya kayıp sayılmaz. P525 incelemesindeki dokuz karşılaştırma konumu etkin grubun alt kümesidir. Önceki sekiz etiket uyuşmazlığı ve değişmeyen 982 yanlış ayrı kalır.

| Koşul | Eksikte değişim / 5 | Kaynakla uyum / 9 | Etiket farkı / 8 | Eski yanlış / 982 | Yeni seçici riski |
| --- | ---: | ---: | ---: | ---: | ---: |
| P525 ek | 0 | 4 | 8 | 982 | 0 |
| P526 dar | 0 | 4 | 8 | 982 | 0 |
| P526 ek | 0 | 4 | 8 | 982 | 0 |

## Tüm uygun konumlar

27.512 cümlede 364.498 metin konumu, 295.907 uygun konum. 11.613 ana, 284.294 dış konum.
Kaynak yolu bulunan 287.389, aday eksiği bulunan 8.050, diğer 468 konum var. Doğruluk oranının paydası yalnız puanlanabilen tek önerilerdir.

| Alan ve koşul | Uygun | Tek doğru | Tek yanlış | Tek ölçülemedi | Tek doğruluk | Çoklu | Çelişki | Sessiz | Değişim |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| ana · P525 ek | 11.613 | 6.586 | 1.046 | 37 | %86,29 | 3.933 | 11 | 0 | 0 |
| ana · P526 dar | 11.613 | 6.602 | 1.030 | 37 | %86,50 | 3.933 | 11 | 0 | 30 |
| ana · P526 ek | 11.613 | 6.602 | 1.030 | 37 | %86,50 | 3.933 | 11 | 0 | 40 |
| diğer · P525 ek | 284.294 | 839 | 346 | 33 | %70,80 | 277 | 89 | 282.710 | 0 |
| diğer · P526 dar | 284.294 | 839 | 346 | 33 | %70,80 | 277 | 89 | 282.710 | 0 |
| diğer · P526 ek | 284.294 | 839 | 346 | 33 | %70,80 | 277 | 89 | 282.710 | 0 |
| tümü · P525 ek | 295.907 | 7.425 | 1.392 | 70 | %84,21 | 4.210 | 100 | 282.710 | 0 |
| tümü · P526 dar | 295.907 | 7.441 | 1.376 | 70 | %84,39 | 4.210 | 100 | 282.710 | 30 |
| tümü · P526 ek | 295.907 | 7.441 | 1.376 | 70 | %84,39 | 4.210 | 100 | 282.710 | 40 |

## Eski kontroller

Önceki sapmalar temel satırda görünür. Seçici sütunlarında yalnız karşılaştırılabilir tek öneriler sayılır.

| Koşul | Kişi dışı / 1.834 | Zarf farkı / 41 | Panel riski / 257 | Doğru / 17 risk | Seçici sayısı | Olası düzeltme | Ters öneri |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| P525 ek | 0 | 10 | 2 | 16 | 908 | 13 | 115 |
| P526 dar | 0 | 10 | 2 | 16 | 908 | 13 | 113 |
| P526 ek | 0 | 10 | 2 | 16 | 908 | 14 | 113 |

61 yapay sınama geçti. Tarama 52.8 saniye, kaynak ölçümü 14.8 saniye sürdü. Bağımsız değerlendirme yapılmadı.

## Dosyalar

- Odak (yerel kayıt) · Aday eksikleri (yerel kayıt) · Koruma (yerel kayıt) · Etkin grup (yerel kayıt)
- Koşullar (yerel kayıt) · Dallar (yerel kayıt) · Gerekçeler (yerel kayıt) · Ana grup (yerel kayıt)
- Değişiklikler (yerel kayıt) · Kayıplar (yerel kayıt) · Eski etiket farkları (yerel kayıt) · Karşılaştırmalar (yerel kayıt)
- Eski riskler (yerel kayıt) · Çelişkiler (yerel kayıt) · Kontroller (yerel kayıt)
- [Ölçüm](runs/20261222T170702129090Z/result.json) · Girdiler (yerel kayıt) · İzler (yerel kayıt) · [Makbuz](runs/20261222T170702129090Z/receipt.json)
