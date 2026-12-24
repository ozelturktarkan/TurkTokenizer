# P525 · Dört dalda uyuşmazlık ve doğru önerilerin korunması

Mevcut TRAIN üzerinde geliştirme ölçümü. 1.580 uyuşmazlık ve 6.044 doğru öneri aynı taramada karşılaştırıldı.

- **P525 dar** koşulu 461 uyuşmazlığı düzeltti, 6.038 doğruyu korudu ve 6 doğruyu kaybetti. Doğru tek öneri sayısındaki net değişim +455.
- **P525 ek** koşulu 583 uyuşmazlığı düzeltti, 6.003 doğruyu korudu ve 41 doğruyu kaybetti. Doğru tek öneri sayısındaki net değişim +542.

Hiçbir öneri üretime veya etikete aktarılmadı. P21 kilidi korundu. Eğitim yapılmadı.

## 1.580 uyuşmazlık ve 6.044 koruma

| Koşul | Düzeldi | Başka yanlış | Aynı yanlış | Ertelendi | Korundu | Yanlışa döndü | Sessize döndü | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| P524 temel | 0 | 0 | 1.580 | 0 | 6.044 | 0 | 0 | 0 |
| P521 geniş (etkin alan) | 366 | 48 | 942 | 224 | 5.728 | 147 | 169 | 50 |
| P525 dar | 461 | 7 | 1.112 | 0 | 6.038 | 6 | 0 | 455 |
| P525 ek | 583 | 15 | 982 | 0 | 6.003 | 41 | 0 | 542 |

Net değişim, düzeltmelerden kayıplar çıkarılarak hesaplandı. Ertelemeler kazanım sayılmadı.
Geniş koşul, P521'in kararlarını yalnızca yeniden değerlendirilen 6.633 konumda kullanır.

## Dört dalın ayrı sonuçları

Odak sütununa P524'te ayrılan sekiz olası kaynak uyuşmazlığı girmez. Bu sekiz kayıt kaynak puanında kalır.

| Dal ve koşul | Odak | Koruma | Düzeldi | Kayıp | Ertelendi | Net | Ölçülemeyen değişim |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| K02.2 Belirleyici ve ad · P521 geniş (etkin alan) | 529 | 3.940 | 267 | 45 | 0 | 222 | 0 |
| K02.2 Belirleyici ve ad · P525 dar | 529 | 3.940 | 256 | 4 | 0 | 252 | 0 |
| K02.2 Belirleyici ve ad · P525 ek | 529 | 3.940 | 283 | 6 | 0 | 277 | 1 |
| K16.2 Gelecek sıfat-fiili · P521 geniş (etkin alan) | 558 | 482 | 74 | 102 | 1 | -28 | 0 |
| K16.2 Gelecek sıfat-fiili · P525 dar | 558 | 482 | 5 | 0 | 0 | 5 | 1 |
| K16.2 Gelecek sıfat-fiili · P525 ek | 558 | 482 | 25 | 12 | 0 | 13 | 1 |
| K15.3 -CA nitelemesi · P521 geniş (etkin alan) | 190 | 592 | 23 | 6 | 136 | 17 | 1 |
| K15.3 -CA nitelemesi · P525 dar | 190 | 592 | 144 | 0 | 0 | 144 | 1 |
| K15.3 -CA nitelemesi · P525 ek | 190 | 592 | 181 | 0 | 0 | 181 | 3 |
| K04.2 Tamlayan ve iyelik · P521 geniş (etkin alan) | 303 | 1.030 | 2 | 163 | 87 | -161 | 0 |
| K04.2 Tamlayan ve iyelik · P525 dar | 303 | 1.030 | 56 | 2 | 0 | 54 | 0 |
| K04.2 Tamlayan ve iyelik · P525 ek | 303 | 1.030 | 94 | 23 | 0 | 71 | 0 |

## Koruma ve eski geniş kural

Yeni kurallar 5.016 doğru öneriyi yeniden değerlendirdi. Önceki dar kuralın değiştirdiği alandaki 1.028 doğru öneri her koşulda P524 yolunda kaldı. Aşağıdaki son üç sütun önceki örneklerin alt kümeleridir.

| Koşul | Etkin koruma / 5.016 | Sabit koruma / 1.028 | Doğru / 366 kazanım | Korunan / 316 kayıp | Doğru / 224 erteleme |
| --- | ---: | ---: | ---: | ---: | ---: |
| P524 temel | 5.016 | 1.028 | 0 | 316 | 0 |
| P521 geniş (etkin alan) | 4.700 | 1.028 | 366 | 0 | 0 |
| P525 dar | 5.010 | 1.028 | 221 | 312 | 136 |
| P525 ek | 4.975 | 1.028 | 252 | 288 | 182 |

## Tüm uygun konumlar

27.512 cümlede 364.498 metin konumu, 295.907 uygun konum. 11.613 ana, 284.294 dış konum.
Kaynak yolu bulunan 287.389, aday eksiği bulunan 8.050, diğer 468 konum var. Doğruluk oranının paydası yalnız puanlanabilen tek önerilerdir.

| Alan ve koşul | Uygun | Tek doğru | Tek yanlış | Tek ölçülemedi | Tek doğruluk | Çoklu | Çelişki | Sessiz | Değişim |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| ana · P524 temel | 11.613 | 6.044 | 1.588 | 37 | %79,19 | 3.933 | 11 | 0 | 0 |
| ana · P521 geniş (etkin alan) | 11.613 | 6.094 | 1.145 | 36 | %84,18 | 3.933 | 11 | 394 | 955 |
| ana · P525 dar | 11.613 | 6.499 | 1.133 | 37 | %85,15 | 3.933 | 11 | 0 | 476 |
| ana · P525 ek | 11.613 | 6.586 | 1.046 | 37 | %86,29 | 3.933 | 11 | 0 | 644 |
| diğer · P524 temel | 284.294 | 839 | 346 | 33 | %70,80 | 277 | 89 | 282.710 | 0 |
| diğer · P521 geniş (etkin alan) | 284.294 | 839 | 346 | 33 | %70,80 | 277 | 89 | 282.710 | 0 |
| diğer · P525 dar | 284.294 | 839 | 346 | 33 | %70,80 | 277 | 89 | 282.710 | 0 |
| diğer · P525 ek | 284.294 | 839 | 346 | 33 | %70,80 | 277 | 89 | 282.710 | 0 |
| tümü · P524 temel | 295.907 | 6.883 | 1.934 | 70 | %78,07 | 4.210 | 100 | 282.710 | 0 |
| tümü · P521 geniş (etkin alan) | 295.907 | 6.933 | 1.491 | 69 | %82,30 | 4.210 | 100 | 283.104 | 955 |
| tümü · P525 dar | 295.907 | 7.338 | 1.479 | 70 | %83,23 | 4.210 | 100 | 282.710 | 476 |
| tümü · P525 ek | 295.907 | 7.425 | 1.392 | 70 | %84,21 | 4.210 | 100 | 282.710 | 644 |

## Ek kontroller

Önceki zarf ve seçici riskleri temel satırda görülür. Son sütun, seçicinin doğru olduğu konumlarda P524'e göre yeni yanlış tek önerileri sayar.

| Koşul | Kişi dışı / 1.834 | Zarf farkı / 41 | Panel riski / 257 | Doğru / 17 risk | Doğru / önceki 14 | Doğru / etiket 8 | Yeni seçici riski |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| P524 temel | 0 | 10 | 2 | 16 | 6 | 0 | 0 |
| P521 geniş (etkin alan) | 0 | 10 | 2 | 16 | 6 | 0 | 15 |
| P525 dar | 0 | 10 | 2 | 16 | 6 | 0 | 1 |
| P525 ek | 0 | 10 | 2 | 16 | 6 | 0 | 4 |

63 yapay sınama geçti. Tarama 49.8 saniye, kaynak ölçümü 17.0 saniye sürdü. Bağımsız değerlendirme yapılmadı.

## Dosyalar

- Koşullar (yerel kayıt) · Dallar (yerel kayıt) · Gerekçeler (yerel kayıt) · Ana grup (yerel kayıt)
- Odak (yerel kayıt) · Koruma (yerel kayıt) · Yeni değişiklikler (yerel kayıt) · Kayıplar (yerel kayıt)
- Geniş kazanımlar (yerel kayıt) · Olası etiket farkları (yerel kayıt) · Önceki odak (yerel kayıt)
- Eski riskler (yerel kayıt) · Çelişkiler (yerel kayıt) · Kontroller (yerel kayıt)
- [Ölçüm](runs/20261222T164222397799Z/result.json) · Girdiler (yerel kayıt) · İzler (yerel kayıt) · [Makbuz](runs/20261222T164222397799Z/receipt.json)
