# P562 · A2-A ve A2-B sonuç incelemesi

[Koşu raporu](SONUC.md) · 24 yanlış kabul adresi (yerel kayıt) · 33 değişim (yerel kayıt) · [Ölçümler](kosu_incelemesi.json) · [İnceleme makbuzu](kosu_inceleme_makbuzu.json)

**Yanlış kabule öncelik verdiğimizde B bir konum önde. A ise 12 fazla doğru kabul verdi ve 13 kez daha az BPE’ye döndü.** Bu farkla iki koldan birini elemek için yeterli kanıt yok. 17 belgenin 16’sında yanlış kabul sayısı aynı. 2.000 eşlenmiş örneklemede yanlış kabul farkı için %95 aralık sıfıra kadar uzanıyor.

## Kabul ve retler

| İç grup | A | B | B eksi A | Farkın %95 aralığı, adet |
|---|---:|---:|---:|---:|
| Doğru kabul | 3.480 | 3.468 | −12 | −29 ile +2 |
| Yanlış kabul | 24 | 23 | −1 | −3 ile 0 |
| Belirsiz kabul | 2 | 2 | 0 | 0 ile 0 |
| Eşik nedeniyle gereksiz ret | 1.198 | 1.210 | +12 | −1 ile +27 |
| Sabit korumanın engellediği doğru seçim | 3 | 3 | 0 | |
| BPE’ye dönüş | 1.489 | 1.502 | +13 | −2 ile +32 |
| Toplam çıktı kimliği | 11.675 | 11.687 | +12 | +1 ile +29 |

Etiketi bilinen kabullerde kaynakla uyum A’da 3.480/3.504 (%99,315), B’de 3.468/3.491 (%99,341). Etiketli 4.989 konum içindeki doğru kabul payları sırasıyla %69,753 ve %69,513. Etiketi belirsiz altı konum da dahil edildiğinde toplam 4.995 konumda BPE payları %29,81 ve %30,07. Kabul edilen iki belirsiz kayıt “Kırklareli'nden” ve “Ustaoğlu'na”. Bunların doğruluğu açık kalıyor.

BPE’ye giden 1.489 A kararının 1.198’i ve 1.502 B kararının 1.210’u doğru seçilen yolun eşik altında kalmasından kaynaklandı. Her iki kolda da üç doğru yol daha özel ad korumasına takıldı. Kalan BPE kararları A’da 284, B’de 285 yanlış öneri ile iki kolda da dört belirsiz öneriyi kapsıyor. Ön havuz tam hizalı konumlardan oluştuğu için bu sayılar tüm metnin BPE oranını vermez.

## Hangi kararlar değişti?

- 29 adreste çıkış yolu değişti. A’nın tek başına kabul ettiği 21 kayıt içinde 20 doğru, bir yanlış var. B’nin tek başına kabul ettiği sekiz kayıt da kaynağa uydu. İki kol 3.460 ortak doğru kabul ve 1.188 ortak gereksiz ret verdi.
- Farkı yaratan tek yanlış 3.131.55/8 adresinde “hayret eden o oldu” içindeki “o”. Kaynak zamir, iki A3’ün önerisi belirleyici. A’da 0,964845 puan 0,960634 eşiğini geçti. B’de 0,960964 puan 0,963025 eşiğinin altında kaldı. B burada yanlış kabulü önleyip BPE’ye döndü.
- Dört ek adreste A3 seçimleri değişti. “başkalarına”, “gerçeği”, “Çek” ve “Düzce” iki kolda da BPE’ye gitti. Bu yüzden P561’in iki kazanım ve iki kaybı son kabul farkına yansımadı.
- A ve B birlikte 23 yanlış kabul yaptı. 13’ünde kaynak yolu adaylar arasındaydı. Bunlara beş belirtme–iyelik uyuşmazlığı ve üç “ancak” örneği dahil. Kalan 10 konumun sekizinde kök türü, birinde kök ve birinde tam yol eksikti. Dört “Dur” konumunda kaynak özel ad, öneri emir. Bu 10 konum A3 seçim hatalarından ayrı tutuldu. Kaynakla uyuşmama tek başına dilbilimsel hata kanıtı sağlamaz.

## Yeni biçimler ve ortak kontroller

| Kesit | Konum | Doğru A / B | Yanlış A / B | BPE A / B |
|---|---:|---:|---:|---:|
| Yeni yazım | 944 | 275 / 280 | 0 / 0 | 667 / 662 |
| Yeni kök ve yazım | 232 | 47 / 47 | 0 / 0 | 185 / 185 |
| P561’de aynı yanlış yol | 126 | 0 / 0 | 14 / 13 | 112 / 113 |
| Doğru aday eksik | 180 | 0 / 0 | 10 / 10 | 170 / 170 |

Yeni yazımlarda yedi doğru yalnız B’de, iki doğru yalnız A’da kabul edildi. İki belirsiz kabul de bu alt gruptadır. Yeni kök ve yazım grubunda B “cezbeder”i, A “Redingotuyla”yı tek başına doğru kabul etti. “Düzce” iki kolda da reddedildi. Bu gruptaki yenilik P561 öğrenme kayıtlarına göre tanımlı. Sözlük dışı kök bulma başarısı bu sayılardan hesaplanamaz.

P561’in tüm iç grubundaki 271 ortak uyuşmazlığın 126’sı burada değerlendirildi. P561’in ana 3.347 konumunun 3.344’ü P562 ile ortak. “iyileşiyor.”, “önemli.” ve “para.” kaynakta noktayla bitişik olduğundan P561’de sözcük kısmı değerlendirilmişti. P562’nin tam hizalı ön havuzu bu üç konumu içermiyor.

## Olasılık kalitesi ve karar

Her kolda beş belge grubundan 6.160 geçerli belge dışı puan elde edildi. Ayrı eşik grubunda Wilson alt sınırları A’da 0,990037 ve B’de 0,990205. İkisi de planlanan 0,99 koşulunu sağladı. Bu sınır yeni belgeler için güvence vermez.

| 4.986 puanlanabilir etiketli konum | A ham → kalibre | B ham → kalibre |
|---|---:|---:|
| Brier | 0,042620 → 0,042701 | 0,042766 → 0,042844 |
| Log kaybı | 0,149352 → 0,148789 | 0,149751 → 0,149182 |
| Ortalama kalibrasyon hatası | 0,009681 → 0,008823 | 0,010297 → 0,008973 |

İki kolda log kaybı ve ortalama kalibrasyon hatası düştü, Brier az miktarda yükseldi. Kalibrasyon sonrasında üç ölçütte de A biraz daha düşük. B’nin bir yanlış kabul daha az vermesi, B’nin bütün puanlarının daha iyi kalibre edildiği anlamına gelmiyor. Sonuçlar birer A3–A2 çiftine ait. Modeller ve eşikler birlikte değiştiği için fark tek bir bileşene yüklenemez.

**Sonraki öneri** P563’te iki çifti de sabit tutup P185’i kendi kapısıyla DEV ve P225 üzerinde karşılaştırmak. Öncelik yanlış ve belirsiz kabuller, ardından doğru kabul, gereksiz ret ve BPE. Eski 515 panel konumunda 489 eşleşmeyi adres düzeyinde ayrıca izleyelim. Bu iç inceleme model seçmedi. DEV, web, kapalı TEST ve bit/bayt karşılaştırması yapılmadı.

## Doğrulama

Koşu 20261223T201742946363Z. 14 paket dosyası, 136 kaynak, 20 çıktı ve 37 kayıtlı sınama denetlendi. İki modelin A1 ve A3 bağları, kat belge ayrımları, kayıtlı eşik kararları ve Wilson ölçüleri kontrol edildi. 4.995 adresin kararları, belge toplamları ve olasılık ölçüleri kayıtlardan doğrulandı. Belge aralıkları koşunun kayıtlı eşlenmiş örneklemesinden alındı. Yeniden eğitim, kalibrasyon veya eşik araması yapılmadı.
