# P527 · Gelecek zaman, sıfat-fiil ve adlaşma

Karşılaştırma temeli P526 dar. Ölçüm mevcut TRAIN konumlarında yapıldı.

- **P527 dar** koşulunda 530 hedeften 37 tanesi kaynakla eşleşti. Yedi eski kayıptan 0 tanesi geri geldi. 6.598 eşleşme korundu, 4 eşleşme kaybedildi. Net değişim +33.
- **P527 ek** koşulunda 530 hedeften 79 tanesi kaynakla eşleşti. Yedi eski kayıptan 0 tanesi geri geldi. 6.582 eşleşme korundu, 20 eşleşme kaybedildi. Net değişim +59.

14 çoğul başın yedisi koruma grubunda, yedisi eski kayıplarda. Bu konumlar ikinci kez sayılmadı.
Üretim kararları ve etiketler değişmedi. Eğitim yapılmadı.

## 530 hedef ve kaynak yoluna erişim

Kaynak yolu önce özgün adaylarda, sonra kuralların ayırdığı rakiplerde ve varsa kişi kısıtından sonra aranır. Son iki sütun kaynakla eşleşen seçimleri gösterir.

| Kaynak çözümlemesi | Hedef | Adaylarda | Rakiplerde | İzinli | Dar doğru | Ek doğru |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| çekimli | 312 | 312 | 312 | 312 | 15 | 34 |
| adlaşmış | 183 | 183 | 183 | 183 | 12 | 31 |
| farklı kök | 35 | 35 | 35 | 35 | 10 | 14 |
| Toplam | 530 | 530 | 530 | 530 | 37 | 79 |

| Koşul | Düzeldi | Aynı yanlış | Başka yanlış | Kalan / 530 | Yeni kayıp / 475 | Sabit / 6.127 | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| P526 dar | 0 | 530 | 0 | 530 | 0 | 6.127 | 0 |
| P527 dar | 37 | 487 | 6 | 493 | 4 | 6.127 | 33 |
| P527 ek | 79 | 433 | 18 | 451 | 20 | 6.127 | 59 |

Net değişim 530 hedefteki düzeltmeler ve yedi eski kayıptan geri gelenlerin toplamından yeni kayıpların çıkarılmasıyla hesaplandı.

## Çoğul başlar ve koruma

1.014 etkin konumda 530 odak, 475 eski doğru, yedi eski kayıp ve puanlanamayan iki kök eksikliği var. 6.127 doğru öneri P526 yolunda sabit kaldı.

| Koşul | Çoğul korundu / 7 | Geri geldi / 7 | Doğru / 14 | Etkin koruma / 475 | Toplam koruma / 6.602 | Kök eksiğinde değişim / 2 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| P526 dar | 7 | 0 | 7 | 475 | 6.602 | 0 |
| P527 dar | 7 | 0 | 7 | 471 | 6.598 | 0 |
| P527 ek | 7 | 0 | 7 | 455 | 6.582 | 0 |

## Tüm uygun konumlar

27.512 cümlede 364.498 metin konumu, 295.907 uygun konum. 11.613 ana, 284.294 dış konum.
Kaynak yolu bulunan 287.389, aday eksiği bulunan 8.050, diğer 468 konum var. Doğruluk oranının paydası yalnız puanlanabilen tek önerilerdir.

| Alan ve koşul | Uygun | Tek doğru | Tek yanlış | Tek ölçülemedi | Tek doğruluk | Çoklu | Çelişki | Sessiz | Değişim |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| ana · P526 dar | 11.613 | 6.602 | 1.030 | 37 | %86,50 | 3.933 | 11 | 0 | 0 |
| ana · P527 dar | 11.613 | 6.635 | 997 | 37 | %86,94 | 3.933 | 11 | 0 | 47 |
| ana · P527 ek | 11.613 | 6.661 | 971 | 37 | %87,28 | 3.933 | 11 | 0 | 117 |
| diğer · P526 dar | 284.294 | 839 | 346 | 33 | %70,80 | 277 | 89 | 282.710 | 0 |
| diğer · P527 dar | 284.294 | 839 | 346 | 33 | %70,80 | 277 | 89 | 282.710 | 0 |
| diğer · P527 ek | 284.294 | 839 | 346 | 33 | %70,80 | 277 | 89 | 282.710 | 0 |
| tümü · P526 dar | 295.907 | 7.441 | 1.376 | 70 | %84,39 | 4.210 | 100 | 282.710 | 0 |
| tümü · P527 dar | 295.907 | 7.474 | 1.343 | 70 | %84,77 | 4.210 | 100 | 282.710 | 47 |
| tümü · P527 ek | 295.907 | 7.500 | 1.317 | 70 | %85,06 | 4.210 | 100 | 282.710 | 117 |

## Eski kontroller

Önceki sapmalar temel satırda görünür. Seçici sütunlarında yalnız karşılaştırılabilir tek öneriler sayılır.

| Koşul | Kişi dışı / 1.834 | Zarf farkı / 41 | Panel riski / 257 | Doğru / 17 risk | Seçici sayısı | Olası düzeltme | Ters öneri |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| P526 dar | 0 | 10 | 2 | 16 | 908 | 13 | 113 |
| P527 dar | 0 | 10 | 2 | 16 | 908 | 14 | 109 |
| P527 ek | 0 | 10 | 2 | 16 | 908 | 14 | 105 |

| Koşul | Kaynak / 9 | Etiket farkı / 8 | Önceki eksikte değişim / 5 | Eski yanlış / 452 | Önceki açık / 33 | Yeni seçici riski |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| P526 dar | 4 | 8 | 0 | 452 | 33 | 0 |
| P527 dar | 4 | 8 | 0 | 452 | 33 | 0 |
| P527 ek | 4 | 8 | 0 | 452 | 33 | 1 |

63 yapay sınama geçti. Tarama 51.1 saniye, kaynak ölçümü 14.6 saniye sürdü. Bağımsız değerlendirme yapılmadı.

## Dosyalar

- Odak (yerel kayıt) · Çoğul başlar (yerel kayıt) · Koruma (yerel kayıt) · Etkin grup (yerel kayıt)
- Rakipler (yerel kayıt) · Kök eksikleri (yerel kayıt) · Ana grup (yerel kayıt)
- Koşullar (yerel kayıt) · Dallar (yerel kayıt) · Gerekçeler (yerel kayıt)
- Değişiklikler (yerel kayıt) · Kayıplar (yerel kayıt) · Etiket farkları (yerel kayıt) · Karşılaştırmalar (yerel kayıt)
- Eski riskler (yerel kayıt) · Çelişkiler (yerel kayıt) · Kontroller (yerel kayıt)
- [Ölçüm](runs/20261222T172654012895Z/result.json) · Girdiler (yerel kayıt) · İzler (yerel kayıt) · [Makbuz](runs/20261222T172654012895Z/receipt.json)
