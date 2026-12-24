# P534 · Kök ve bağ seçimi

295.907 uygun TRAIN konumunda P533 yeniden üretildi. Temel seçim ekli kök. Koruma hedefi 6.812 eşleşme.

- **Dar ortak** koşulunda 52 kayıptan **9** tanesi geri geldi. Yalnız P533 ortak koşulunun kazandığı 46 konumun **31** tanesi eşleşti. Diğer kazanım 2. Korunan **6.809**, kayıp **3**, toplam **6.851** ve net fark **+39**.
- **Ortak** koşulunda 52 kayıptan **17** tanesi geri geldi. Yalnız P533 ortak koşulunun kazandığı 46 konumun **43** tanesi eşleşti. Diğer kazanım 2. Korunan **6.794**, kayıp **18**, toplam **6.856** ve net fark **+44**.

Ortak koşulda 260 konumda 72, iki dalda 391 ve ana alanda 776 yanlış tek öneri kaldı. 373 ayrı gelecek konumunda 0, 284.294 dış konumda 0 değişim var.

## Aynı başlangıçtan yedi koşul

İlk üç satır eski kararları karşılaştırır. Her satırdaki değişim P533 ekli köke göre hesaplandı.

| Koşul | Geri / 52 | Ek / 46 | Diğer / 18 | Korundu / 6.812 | Kayıp | Başka yanlış | Puan dışı değişim | Net | Toplam |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| P533 ekli kök | 0 | 0 | 0 | 6.812 | 0 | 0 | 0 | 0 | 6.812 |
| P532 | 52 | 0 | 0 | 6.714 | 98 | 9 | 1 | -46 | 6.766 |
| P533 ortak | 0 | 46 | 0 | 6.766 | 46 | 6 | 0 | 0 | 6.812 |
| Kök denetimi | 17 | 0 | 0 | 6.802 | 10 | 0 | 0 | 7 | 6.819 |
| Bağ denetimi | 0 | 43 | 2 | 6.804 | 8 | 1 | 0 | 37 | 6.849 |
| Dar ortak | 9 | 31 | 2 | 6.809 | 3 | 0 | 0 | 39 | 6.851 |
| Ortak | 17 | 43 | 2 | 6.794 | 18 | 1 | 0 | 44 | 6.856 |

## İki farklı 6.812 kümesi

Yalnız ekli kökün eşleştirdiği 46 konum temel korumaya dahil. Yalnız ortak koşulun eşleştirdiği diğer 46 konum ek kazanım hedefidir. Tablodaki koruma kümeleri kesişir.

| Koşul | P532 / 6.766 | Ekli kök / 6.812 | Ortak / 6.812 | Yalnız ekli / 46 | Yalnız ortak / 46 | Odak koruma / 143 | Odak dışı / 6.669 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| P533 ekli kök | 6.714 | 6.812 | 6.766 | 46 | 0 | 143 | 6.669 |
| P532 | 6.766 | 6.714 | 6.669 | 45 | 0 | 45 | 6.669 |
| P533 ortak | 6.669 | 6.766 | 6.812 | 0 | 46 | 97 | 6.669 |
| Kök denetimi | 6.731 | 6.802 | 6.756 | 46 | 0 | 133 | 6.669 |
| Bağ denetimi | 6.706 | 6.804 | 6.809 | 38 | 43 | 135 | 6.669 |
| Dar ortak | 6.722 | 6.809 | 6.795 | 45 | 31 | 140 | 6.669 |
| Ortak | 6.723 | 6.794 | 6.799 | 38 | 43 | 125 | 6.669 |

## Odak ve kontroller

İlk üç satır 260 öneri konumunu bölüşüyor. Bu alanda bir aday eksikliği var. Diğer satırlar iç içe geçebilir. Ölçülemeyen öneriler kazanım veya kayıp sayılmaz.

| Küme | Sayı | Eski doğru | Dar doğru | Ortak doğru | Kazanım | Kayıp | Yanlış | Değişim |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| aynı değişim | 159 | 97 | 104 | 104 | 17 | 10 | 54 | 27 |
| farklı seçim | 98 | 46 | 76 | 81 | 43 | 8 | 17 | 52 |
| eşit kanıt | 3 | 0 | 2 | 2 | 2 | 0 | 1 | 2 |
| odak | 260 | 143 | 182 | 187 | 62 | 18 | 72 | 81 |
| sağ komşu | 28 | 19 | 21 | 22 | 6 | 3 | 6 | 9 |
| aday eksiği | 18 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| inceleme | 8 | 0 | 0 | 0 | 0 | 0 | 8 | 1 |
| risk | 17 | 16 | 16 | 16 | 0 | 0 | 1 | 0 |
| önceki açık | 373 | 0 | 0 | 0 | 0 | 0 | 373 | 0 |
| soru çifti | 2 | 1 | 1 | 1 | 0 | 0 | 1 | 0 |
| K02.2 | 7.409 | 4.256 | 4.284 | 4.281 | 38 | 13 | 190 | 51 |
| K04.2 | 1.639 | 1.119 | 1.130 | 1.138 | 24 | 5 | 201 | 30 |
| K15.3 | 1.370 | 776 | 776 | 776 | 0 | 0 | 6 | 0 |
| K16.2 | 1.195 | 661 | 661 | 661 | 0 | 0 | 379 | 0 |

Ortak koşulda 1 konumda eşit bağ kanıtı görüldü. 0 konumda ekli kök korunarak bağ değişimi engellendi.

## Tüm tarama

Tek doğruluk yalnız kaynak adayı bulunan tek önerilerde hesaplanır. 100 önceki çelişki korunur.

| Alan ve koşul | Uygun | Tek doğru | Tek yanlış | Tek ölçülemedi | Tek doğruluk | Çoklu | Çelişki | Sessiz | Değişim |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| ana · P533 ekli kök | 11.613 | 6.812 | 820 | 37 | %89,26 | 3.933 | 11 | 0 | 0 |
| ana · P532 | 11.613 | 6.766 | 866 | 37 | %88,65 | 3.933 | 11 | 0 | 160 |
| ana · P533 ortak | 11.613 | 6.812 | 820 | 37 | %89,26 | 3.933 | 11 | 0 | 98 |
| ana · Kök denetimi | 11.613 | 6.819 | 813 | 37 | %89,35 | 3.933 | 11 | 0 | 27 |
| ana · Bağ denetimi | 11.613 | 6.849 | 783 | 37 | %89,74 | 3.933 | 11 | 0 | 54 |
| ana · Dar ortak | 11.613 | 6.851 | 781 | 37 | %89,77 | 3.933 | 11 | 0 | 45 |
| ana · Ortak | 11.613 | 6.856 | 776 | 37 | %89,83 | 3.933 | 11 | 0 | 81 |
| diğer · P533 ekli kök | 284.294 | 839 | 346 | 33 | %70,80 | 277 | 89 | 282.710 | 0 |
| diğer · P532 | 284.294 | 839 | 346 | 33 | %70,80 | 277 | 89 | 282.710 | 0 |
| diğer · P533 ortak | 284.294 | 839 | 346 | 33 | %70,80 | 277 | 89 | 282.710 | 0 |
| diğer · Kök denetimi | 284.294 | 839 | 346 | 33 | %70,80 | 277 | 89 | 282.710 | 0 |
| diğer · Bağ denetimi | 284.294 | 839 | 346 | 33 | %70,80 | 277 | 89 | 282.710 | 0 |
| diğer · Dar ortak | 284.294 | 839 | 346 | 33 | %70,80 | 277 | 89 | 282.710 | 0 |
| diğer · Ortak | 284.294 | 839 | 346 | 33 | %70,80 | 277 | 89 | 282.710 | 0 |
| tümü · P533 ekli kök | 295.907 | 7.651 | 1.166 | 70 | %86,78 | 4.210 | 100 | 282.710 | 0 |
| tümü · P532 | 295.907 | 7.605 | 1.212 | 70 | %86,25 | 4.210 | 100 | 282.710 | 160 |
| tümü · P533 ortak | 295.907 | 7.651 | 1.166 | 70 | %86,78 | 4.210 | 100 | 282.710 | 98 |
| tümü · Kök denetimi | 295.907 | 7.658 | 1.159 | 70 | %86,85 | 4.210 | 100 | 282.710 | 27 |
| tümü · Bağ denetimi | 295.907 | 7.688 | 1.129 | 70 | %87,20 | 4.210 | 100 | 282.710 | 54 |
| tümü · Dar ortak | 295.907 | 7.690 | 1.127 | 70 | %87,22 | 4.210 | 100 | 282.710 | 45 |
| tümü · Ortak | 295.907 | 7.695 | 1.122 | 70 | %87,27 | 4.210 | 100 | 282.710 | 81 |

## Eski kontroller

Önceki sapmalar temel satırda görünür. Seçici sütunlarında yalnız karşılaştırılabilir tek öneriler sayılır.

| Koşul | Kişi dışı / 1.834 | Zarf farkı / 41 | Panel riski / 257 | Doğru / 17 risk | Seçici sayısı | Olası düzeltme | Ters öneri |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| P533 ekli kök | 0 | 10 | 2 | 16 | 908 | 16 | 94 |
| P532 | 0 | 10 | 2 | 16 | 908 | 15 | 98 |
| P533 ortak | 0 | 10 | 2 | 16 | 908 | 17 | 96 |
| Kök denetimi | 0 | 10 | 2 | 16 | 908 | 15 | 93 |
| Bağ denetimi | 0 | 10 | 2 | 16 | 908 | 17 | 93 |
| Dar ortak | 0 | 10 | 2 | 16 | 908 | 16 | 93 |
| Ortak | 0 | 10 | 2 | 16 | 908 | 16 | 92 |

70 yapay sınama geçti. Tarama 58.2 saniye, kaynak ölçümü 24.7 saniye sürdü. Mevcut TRAIN üzerindeki bu karşılaştırma bağımsız başarı ölçümü değildir. Eğitim ve üretim değişikliği yok.

## Dosyalar

- 260 karar (yerel kayıt) · Hedefler (yerel kayıt) · 52 kayıp (yerel kayıt) · Yalnız ortak (yerel kayıt)
- Yalnız ekli (yerel kayıt) · Diğer açıklar (yerel kayıt) · 6.812 ekli kök (yerel kayıt) · 6.812 ortak (yerel kayıt)
- P532 koruma (yerel kayıt) · Odak koruma (yerel kayıt) · Odak dışı koruma (yerel kayıt) · Aynı değişim (yerel kayıt)
- Farklı seçim (yerel kayıt) · Eşit kanıt (yerel kayıt) · Sağ komşu (yerel kayıt) · Geri alınanlar (yerel kayıt)
- Ek eşleşmeler (yerel kayıt) · Tüm kazanımlar (yerel kayıt) · Yeni kayıplar (yerel kayıt) · Başka yanlış (yerel kayıt)
- Odakta kalanlar (yerel kayıt) · İki dalda kalanlar (yerel kayıt) · Ortak koşul değişimleri (yerel kayıt) · Tüm değişimler (yerel kayıt)
- Gerekçeler (yerel kayıt) · 18 aday eksiği (yerel kayıt) · 373 kontrol (yerel kayıt) · Eski işaretler (yerel kayıt)
- İki soru (yerel kayıt) · Riskler (yerel kayıt) · Etiket şüpheleri (yerel kayıt) · Kaynak (yerel kayıt)
- Önceki 481 (yerel kayıt) · Çelişkiler (yerel kayıt) · İki dal (yerel kayıt) · Ana alan (yerel kayıt)
- Koşullar (yerel kayıt) · Dallar (yerel kayıt) · Kontroller (yerel kayıt) · [Ölçüm](runs/20261222T202155390962Z/result.json)
- Girdiler (yerel kayıt) · İzler (yerel kayıt) · [Makbuz](runs/20261222T202155390962Z/receipt.json)
