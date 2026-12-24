# P528 · Değişen gelecek zamanı ve sıfat-fiil kararları

P527 ek koşuluna göre mevcut TRAIN kayıtlarındaki tam çözümleme yolları karşılaştırıldı.

- **P528 dar** koşulunda 20 kaybın 7 tanesi geri geldi. 18 farklı yanlışın 3 tanesi düzeldi. 6.661 eşleşme korundu, 0 yeni kayıp var. Net değişim +10, toplam 6.671 doğru tek öneri.
- **P528 ek** koşulunda 20 kaybın 19 tanesi geri geldi. 18 farklı yanlışın 5 tanesi düzeldi. 6.660 eşleşme korundu, 1 yeni kayıp var. Net değişim +23, toplam 6.684 doğru tek öneri.

## Değişen 117 karar

20 kayıp, 18 farklı yanlış ve 79 eski kazanım aynı kurallardan geçti. İlk iki grup 38 hedefi oluşturuyor. Diğer 6.582 eşleşme sabit karşılaştırmadır.

| Koşul | Geri geldi / 20 | Düzeldi / 18 | Aynı yanlış | Başka yanlış | Kalan / 38 | Korundu / 79 | Sabit / 6.582 | Yeni kayıp | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| P527 ek | 0 | 0 | 38 | 0 | 38 | 79 | 6.582 | 0 | 0 |
| P528 dar | 7 | 3 | 28 | 0 | 28 | 79 | 6.582 | 0 | 10 |
| P528 ek | 19 | 5 | 14 | 0 | 14 | 78 | 6.582 | 1 | 23 |

Dağılım P527 ek koşulunun seçtiği okuma üzerinden verilir. Rakip havuzuna P526’daki sıfat-fiil yolu da dahildir. İzinli sütunu kişi kısıtı sonrasını gösterir.

| Önceki karar | Hedef | Kaynak adaylarda | Havuzda | İzinli | Dar düzeltme | Ek düzeltme |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| çekimli | 2 | 2 | 2 | 2 | 1 | 1 |
| adlaşmış | 16 | 16 | 16 | 16 | 5 | 11 |
| farklı kök | 20 | 20 | 20 | 20 | 4 | 12 |

## Ayrı kontroller

Kaynak inceleme örnekleri 117 kararla örtüşür. Çoğul başların yedisi eski doğru, yedisi eski kayıptır. Bu gruplar toplama tekrar eklenmez. Etiketler korunmuştur.

| Koşul | Kaynak örneği doğru / 14 | Çoğul baş doğru / 14 | Aynı yanlış / 433 | Kök eksiği / 2 | Dış değişim | Çelişki | Toplam koruma / 6.661 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| P527 ek | 4 | 7 | 433 | 2 | 0 | 100 | 6.661 |
| P528 dar | 5 | 7 | 433 | 2 | 0 | 100 | 6.661 |
| P528 ek | 7 | 7 | 433 | 2 | 0 | 100 | 6.660 |

## Tüm uygun konumlar

27.512 cümlede 364.498 metin konumu, 295.907 uygun konum. 11.613 ana, 284.294 dış konum.
Kaynak yolu bulunan 287.389, aday eksiği bulunan 8.050, diğer 468 konum var. Doğruluk oranının paydası yalnız puanlanabilen tek önerilerdir.

| Alan ve koşul | Uygun | Tek doğru | Tek yanlış | Tek ölçülemedi | Tek doğruluk | Çoklu | Çelişki | Sessiz | Değişim |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| ana · P527 ek | 11.613 | 6.661 | 971 | 37 | %87,28 | 3.933 | 11 | 0 | 0 |
| ana · P528 dar | 11.613 | 6.671 | 961 | 37 | %87,41 | 3.933 | 11 | 0 | 10 |
| ana · P528 ek | 11.613 | 6.684 | 948 | 37 | %87,58 | 3.933 | 11 | 0 | 25 |
| diğer · P527 ek | 284.294 | 839 | 346 | 33 | %70,80 | 277 | 89 | 282.710 | 0 |
| diğer · P528 dar | 284.294 | 839 | 346 | 33 | %70,80 | 277 | 89 | 282.710 | 0 |
| diğer · P528 ek | 284.294 | 839 | 346 | 33 | %70,80 | 277 | 89 | 282.710 | 0 |
| tümü · P527 ek | 295.907 | 7.500 | 1.317 | 70 | %85,06 | 4.210 | 100 | 282.710 | 0 |
| tümü · P528 dar | 295.907 | 7.510 | 1.307 | 70 | %85,18 | 4.210 | 100 | 282.710 | 10 |
| tümü · P528 ek | 295.907 | 7.523 | 1.294 | 70 | %85,32 | 4.210 | 100 | 282.710 | 25 |

## Eski kontroller

Önceki sapmalar temel satırda görünür. Seçici sütunlarında yalnız karşılaştırılabilir tek öneriler sayılır.

| Koşul | Kişi dışı / 1.834 | Zarf farkı / 41 | Panel riski / 257 | Doğru / 17 risk | Seçici sayısı | Olası düzeltme | Ters öneri |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| P527 ek | 0 | 10 | 2 | 16 | 908 | 14 | 105 |
| P528 dar | 0 | 10 | 2 | 16 | 908 | 14 | 105 |
| P528 ek | 0 | 10 | 2 | 16 | 908 | 14 | 104 |

| Koşul | Kaynak / 9 | Etiket farkı / 8 | Önceki eksikte değişim / 5 | Eski yanlış / 452 | Önceki açık / 33 | Yeni seçici riski |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| P527 ek | 4 | 8 | 0 | 452 | 33 | 0 |
| P528 dar | 4 | 8 | 0 | 452 | 33 | 0 |
| P528 ek | 4 | 8 | 0 | 452 | 33 | 0 |

64 yapay sınama geçti. Tarama 51.6 saniye, kaynak ölçümü 15.1 saniye sürdü. Bağımsız değerlendirme yapılmadı.

## Dosyalar

- Odak (yerel kayıt) · Çoğul başlar (yerel kayıt) · Koruma (yerel kayıt) · Etkin grup (yerel kayıt)
- Kaynak incelemesi (yerel kayıt) · Değişmeyen 433 hedef (yerel kayıt)
- Rakipler (yerel kayıt) · Kök eksikleri (yerel kayıt) · Ana grup (yerel kayıt)
- Koşullar (yerel kayıt) · Dallar (yerel kayıt) · Gerekçeler (yerel kayıt)
- Ek koşuldaki değişiklikler (yerel kayıt) · Ek koşuldaki kayıplar (yerel kayıt) · Etiket farkları (yerel kayıt) · Karşılaştırmalar (yerel kayıt)
- Eski riskler (yerel kayıt) · Çelişkiler (yerel kayıt) · Kontroller (yerel kayıt)
- [Ölçüm](runs/20261222T180443265856Z/result.json) · Girdiler (yerel kayıt) · İzler (yerel kayıt) · [Makbuz](runs/20261222T180443265856Z/receipt.json)
