# P496 · Kalan 12 adreste bağlam ve biçim

Bağlamla 7 adres daraldı. 2 tek ve 10 çoklu öneri kaldı. Kaybedilen tam kaynak desteği 0, kaybedilen P484 desteği 0.

P495’in sıfat karşılaştırması başlangıç alındığında 293 öneri adresinin 283 tanesi tek yollu. Önceki 60 kontrolün 60 tanesi korundu. Hiçbir seçim uygulanmadı.

## Beş görünüm

| Görünüm | Tek | Çoklu | Kaynak yolu | Kök ve ilk türetim | P484 kesişimi | Kaynak kaybı | P484 kaybı |
|---|---:|---:|---:|---:|---:|---:|---:|
| P495 sıfat | 0 | 12 | 7 | 12 | 11 | 0 | 0 |
| Bağlam | 2 | 10 | 7 | 12 | 11 | 0 | 0 |
| Durumda CONV_KEN | 4 | 8 | 7 | 12 | 6 | 0 | 5 |
| Doğrudan gövde | 7 | 5 | 5 | 8 | 11 | 2 | 0 |
| Türetim | 7 | 5 | 7 | 10 | 9 | 0 | 2 |

12 adres 13 izde geçiyor. “Kayıplarımız” iki pakette aynı adres. P484 için yalnız 11 adresin eski sorusu var. Ek “kapatırken” için kaynak P15 TRAIN kaydından okundu. Eski kaynakla P15 arasında 0 fark var. Kök ve ilk türetimin eşleşmesi tam yol uyumu sayılmadı.

## Adresler

| Adres | Sözcük | Önce | Bağlamla | Gerekçe |
|---|---|---:|---:|---|
| 3.79.33/3 | inmeyeyim | 2 | 1 | yön ve birinci tekil istek |
| 1.15.561/8 | kapatırken | 2 | 2 | aynı devam ekleriyle iki gövde |
| 3.337.45/7 | kayıplarımız | 2 | 2 | adlaşmış sıfat ve doğrudan ad birlikte |
| 1.6.66/3 | çocukken | 4 | 2 | iki dış belge taraması aynı kök türünde birleşti |
| 1.6.79/0 | Küçükken | 5 | 3 | iki dış belge taraması aynı kök türünde birleşti |
| 1.8.5/2 | yaşındayken | 4 | 2 | özel ad, sayı ve sağda üçüncü kişi iyeliği |
| 3.134.20/0 | Çocukken | 5 | 3 | iki dış belge taraması aynı kök türünde birleşti |
| 3.134.77/0 | Çocukken | 5 | 3 | iki dış belge taraması aynı kök türünde birleşti |
| 2.1.4266/4 | kapatmadan | 2 | 2 | aynı devam ekleriyle iki gövde |
| 2.1.6734/6 | kapatmadan | 2 | 2 | aynı devam ekleriyle iki gövde |
| 3.273.2/2 | bulunmadan | 2 | 2 | aynı devam ekleriyle iki gövde |
| 3.303.17/5 | karşılanmadığı | 5 | 1 | tamlayan, eşgüdümlü edilgen sıfat-fiiller ve ortak çoğul baş |

Son üç görünüm yalnız tercihlerin maliyetini gösterir. Tekilleşme doğruluk kanıtı değildir. 6.887 iz ve 389 soruda 7 eski soru daraldı. 38 yapay sınama geçti. P21, etiketler ve üretim sabit. TRAIN üzerinde ajan incelemesi. Kapalı TEST, eğitim ve kalibrasyon kullanılmadı.

İnceleme (yerel kayıt) · Çoklu (yerel kayıt) · Kayıplar (yerel kayıt) · Tanıklar (yerel kayıt) · Koruma (yerel kayıt) · Eski sorular (yerel kayıt) · [Ölçümler](runs/20261220T220311156450Z/result.json) · [Makbuz](runs/20261220T220311156450Z/receipt.json)
