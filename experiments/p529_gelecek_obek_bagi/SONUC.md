# P529 · Gelecek biçimlerinde öbek ve yargı bağı

P528 ek kararları temel alındı. Mevcut TRAIN üzerinde tam çözümleme yolları karşılaştırıldı.

- **Kapalı** koşulunda 455 hedeften 1 tanesi düzeldi. 6.683 eşleşme korundu, 1 yeni kayıp var. Net +0. “Depolanacağı” geri geldi, “olacağı” kaybedildi.
- **Bağ** koşulunda 455 hedeften 1 tanesi düzeldi. 6.684 eşleşme korundu, 0 yeni kayıp var. Net +1. “Depolanacağı” geri geldi, “olacağı” korundu.
- **P529 dar** koşulunda 455 hedeften 18 tanesi düzeldi. 6.683 eşleşme korundu, 1 yeni kayıp var. Net +17. “Depolanacağı” geri geldi, “olacağı” korundu.
- **P529 ek** koşulunda 455 hedeften 69 tanesi düzeldi. 6.677 eşleşme korundu, 7 yeni kayıp var. Net +62. “Depolanacağı” geri geldi, “olacağı” korundu.

## Hedef ve koruma

Eşleşme sayısı dört dalda puanlanabilir tek öneriler üzerinden verilir. Bağ koşulu yalnız bulunma kuralını daraltır. Dar ve ek koşullar diğer bağlantıları da sınar.

| Koşul | Düzeldi | Aynı yanlış | Başka yanlış | Kalan / 455 | Etkin / 557 | Sabit / 6.127 | Koruma / 6.684 | Kayıp | Net | Toplam doğru |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| P528 ek | 0 | 455 | 0 | 455 | 557 | 6.127 | 6.684 | 0 | 0 | 6.684 |
| Kapalı | 1 | 454 | 0 | 454 | 556 | 6.127 | 6.683 | 1 | 0 | 6.684 |
| Bağ | 1 | 454 | 0 | 454 | 557 | 6.127 | 6.684 | 0 | 1 | 6.685 |
| P529 dar | 18 | 437 | 0 | 437 | 556 | 6.127 | 6.683 | 1 | 17 | 6.701 |
| P529 ek | 69 | 386 | 0 | 386 | 550 | 6.127 | 6.677 | 7 | 62 | 6.746 |

## Dört kaynak grubu

İlk sütunlar kaynak yolunun erişilebilirliğini, koşul sütunları kaynakla eşleşen seçim sayısını gösterir. Alt gruplar yalnız ölçümde kullanılır.

| Kaynak | Hedef | Adaylarda | Havuzda | İzinli | Kapalı | Bağ | P529 dar | P529 ek |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| çekimli | 285 | 285 | 285 | 285 | 0 | 0 | 7 | 27 |
| adlaşmış | 151 | 151 | 151 | 151 | 1 | 1 | 4 | 34 |
| farklı kök | 18 | 18 | 18 | 18 | 0 | 0 | 7 | 7 |
| sıfat-fiil | 1 | 1 | 1 | 1 | 0 | 0 | 0 | 1 |

## İki bulunma hâli ve önceki kontroller

Kapalı koşul iki eski kararı birlikte geri alır. Bağ koşulunda edilgen gövde, iyelikli eylem adı ve sonraki sıfat-fiil birlikte aranır. İki örnek genelleme için yeterli değildir.

| Koşul | Depolanacağı | Olacağı | Düzeldi / 433 | Düzeldi / 15 | Geri geldi / 7 çoğul | Korundu / 7 çoğul | Kaynak incelemesi doğru / 14 | Kök eksiği değişti / 2 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| P528 ek | uyuşmadı | eşleşti | 0 | 0 | 0 | 7 | 7 | 0 |
| Kapalı | eşleşti | uyuşmadı | 0 | 1 | 0 | 7 | 7 | 0 |
| Bağ | eşleşti | eşleşti | 0 | 1 | 0 | 7 | 7 | 0 |
| P529 dar | eşleşti | eşleşti | 17 | 1 | 0 | 7 | 7 | 0 |
| P529 ek | eşleşti | eşleşti | 67 | 2 | 0 | 7 | 8 | 0 |

Etiketler korunmuştur. Soru kişisi ile fiil türü ve sözlük adı ile fiil arasındaki uyuşmazlıklar ayrıca incelenmelidir. İki bulunma örneği ve iki ayrı 14’lü kontrol grubu genel sayılara ikinci kez eklenmedi.

## Tüm uygun konumlar

27.512 cümlede 364.498 metin konumu, 295.907 uygun konum. 11.613 ana, 284.294 dış konum.
Kaynak yolu bulunan 287.389, aday eksiği bulunan 8.050, diğer 468 konum var. Doğruluk oranının paydası yalnız puanlanabilen tek önerilerdir.

| Alan ve koşul | Uygun | Tek doğru | Tek yanlış | Tek ölçülemedi | Tek doğruluk | Çoklu | Çelişki | Sessiz | Değişim |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| ana · P528 ek | 11.613 | 6.684 | 948 | 37 | %87,58 | 3.933 | 11 | 0 | 0 |
| ana · Kapalı | 11.613 | 6.684 | 948 | 37 | %87,58 | 3.933 | 11 | 0 | 2 |
| ana · Bağ | 11.613 | 6.685 | 947 | 37 | %87,59 | 3.933 | 11 | 0 | 1 |
| ana · P529 dar | 11.613 | 6.701 | 931 | 37 | %87,80 | 3.933 | 11 | 0 | 19 |
| ana · P529 ek | 11.613 | 6.746 | 886 | 37 | %88,39 | 3.933 | 11 | 0 | 76 |
| diğer · P528 ek | 284.294 | 839 | 346 | 33 | %70,80 | 277 | 89 | 282.710 | 0 |
| diğer · Kapalı | 284.294 | 839 | 346 | 33 | %70,80 | 277 | 89 | 282.710 | 0 |
| diğer · Bağ | 284.294 | 839 | 346 | 33 | %70,80 | 277 | 89 | 282.710 | 0 |
| diğer · P529 dar | 284.294 | 839 | 346 | 33 | %70,80 | 277 | 89 | 282.710 | 0 |
| diğer · P529 ek | 284.294 | 839 | 346 | 33 | %70,80 | 277 | 89 | 282.710 | 0 |
| tümü · P528 ek | 295.907 | 7.523 | 1.294 | 70 | %85,32 | 4.210 | 100 | 282.710 | 0 |
| tümü · Kapalı | 295.907 | 7.523 | 1.294 | 70 | %85,32 | 4.210 | 100 | 282.710 | 2 |
| tümü · Bağ | 295.907 | 7.524 | 1.293 | 70 | %85,34 | 4.210 | 100 | 282.710 | 1 |
| tümü · P529 dar | 295.907 | 7.540 | 1.277 | 70 | %85,52 | 4.210 | 100 | 282.710 | 19 |
| tümü · P529 ek | 295.907 | 7.585 | 1.232 | 70 | %86,03 | 4.210 | 100 | 282.710 | 76 |

## Eski kontroller

Önceki sapmalar temel satırda görünür. Seçici sütunlarında yalnız karşılaştırılabilir tek öneriler sayılır.

| Koşul | Kişi dışı / 1.834 | Zarf farkı / 41 | Panel riski / 257 | Doğru / 17 risk | Seçici sayısı | Olası düzeltme | Ters öneri |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| P528 ek | 0 | 10 | 2 | 16 | 908 | 14 | 104 |
| Kapalı | 0 | 10 | 2 | 16 | 908 | 14 | 104 |
| Bağ | 0 | 10 | 2 | 16 | 908 | 14 | 104 |
| P529 dar | 0 | 10 | 2 | 16 | 908 | 14 | 104 |
| P529 ek | 0 | 10 | 2 | 16 | 908 | 15 | 100 |

| Koşul | Kaynak / 9 | Etiket farkı / 8 | Önceki eksikte değişim / 5 | Eski yanlış / 452 | Önceki açık / 33 | Yeni seçici riski |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| P528 ek | 4 | 8 | 0 | 452 | 33 | 0 |
| Kapalı | 4 | 8 | 0 | 452 | 33 | 0 |
| Bağ | 4 | 8 | 0 | 452 | 33 | 0 |
| P529 dar | 4 | 8 | 0 | 452 | 33 | 0 |
| P529 ek | 4 | 8 | 0 | 452 | 33 | 1 |

68 yapay sınama geçti. Tarama 51.9 saniye, kaynak ölçümü 18.4 saniye sürdü. Bağımsız değerlendirme yapılmadı.

## Dosyalar

- Odak (yerel kayıt) · Çoğul başlar (yerel kayıt) · Koruma (yerel kayıt) · Etkin grup (yerel kayıt)
- Kaynak incelemesi (yerel kayıt) · Önceki 433 (yerel kayıt) · Son 15 (yerel kayıt) · Bulunma hâli (yerel kayıt)
- Rakipler (yerel kayıt) · Kök eksikleri (yerel kayıt) · Ana grup (yerel kayıt)
- Koşullar (yerel kayıt) · Dallar (yerel kayıt) · Gerekçeler (yerel kayıt)
- Ek koşuldaki değişiklikler (yerel kayıt) · Ek koşuldaki kayıplar (yerel kayıt) · Etiket farkları (yerel kayıt) · Karşılaştırmalar (yerel kayıt)
- Eski riskler (yerel kayıt) · Çelişkiler (yerel kayıt) · Kontroller (yerel kayıt)
- [Ölçüm](runs/20261222T182106763581Z/result.json) · Girdiler (yerel kayıt) · İzler (yerel kayıt) · [Makbuz](runs/20261222T182106763581Z/receipt.json)
