# P563 · P185 ile iki A3–A2 çiftinin sonuç incelemesi

[Koşu raporu](SONUC.md) · 258 karar farkı (yerel kayıt) · 515 kontrol (yerel kayıt) · Beş ek örnek (yerel kayıt) · [İnceleme sayımları](kosu_incelemesi.json) · [İnceleme makbuzu](kosu_inceleme_makbuzu.json)

**P185 deney tabanı olarak kalmalı.** İki yeni kolun da yanlış kabul sayısı daha düşük. P185 hem daha çok doğru yolu kabul ediyor hem de sonucu bilinen kabullerde iki kolu geçiyor. P185’in yanlış kabul ettiği 415 konumun hiçbirinde A veya B doğru yolu son çıktıya taşıyamadı.

## Tam yol sonuçları

| Küme | Sistem | Doğru kabul | Yanlış kabul | Belirsiz kabul | BPE | Bilinen kabullerde uyum |
|---|---|---:|---:|---:|---:|---:|
| DEV | P185 | 19.522 | 155 | 3 | 3.688 | %99,212 |
| DEV | A | 15.794 | 151 | 2 | 7.421 | %99,053 |
| DEV | B | 15.722 | 145 | 2 | 7.499 | %99,086 |
| P225 | P185 | 2.453 | 260 | 1.294 | 965 | %90,417 |
| P225 | A | 1.969 | 229 | 1.022 | 1.752 | %89,581 |
| P225 | B | 1.956 | 227 | 1.019 | 1.770 | %89,601 |

DEV’de 23.478 konumun 110’u üç sistemde de bölünmüş. P225’te 4.972 sözcüğün 3.148’i tam yolda puanlanabilir. BPE sütununda referansı belirsiz sözcükler de var. Bilinen kabullerde uyum, doğru sayısının doğru ve yanlış kabullerin toplamına oranıdır. Webde 3.788 konumun kökü puanlanabilir. Kök düzeyinde P185 2.951 doğru ve 259 yanlış, A 2.371 doğru ve 221 yanlış, B 2.359 doğru ve 219 yanlış kabul verdi. Kök ve tam yol sayıları örtüşüyor.

Her iki kol DEV’in 36 belgesinin tamamında P185’ten daha az doğru kabul verdi. Webde 512 belgenin A’da 287’sinde, B’de 293’ünde düşüş var. Doğru kabulü artan belge sayıları sırasıyla 5 ve 3. Kayıtlı 2.000 eşlenmiş belge örneklemesinde DEV’de yanlış kabul farkının %95 aralığı A için −27 ile +21, B için −33 ile +15 civarında. Webde iki aralık da sıfırın altında. Doğru kabul farkları her iki kümede ve iki kolda da sıfırın altında kaldı.

## Değişen kararlar

Aşağıdaki geçişler P185’ten yeni kola doğrudur. Bir doğrunun kaybı her seferinde BPE’ye dönüştü. P185’in doğru kabulünden yanlış kabule geçiş yok. Yeni doğru ve yeni yanlış kabullerin tamamı P185’in BPE’ye bıraktığı konumlardan geldi.

| Küme ve kol | BPE → doğru | Doğru → BPE | Net doğru | Yanlış → BPE | BPE → yanlış | Net yanlış |
|---|---:|---:|---:|---:|---:|---:|
| DEV A | 54 | 3.782 | −3.728 | 75 | 71 | −4 |
| DEV B | 32 | 3.832 | −3.800 | 77 | 67 | −10 |
| P225 A | 9 | 493 | −484 | 38 | 7 | −31 |
| P225 B | 8 | 505 | −497 | 37 | 4 | −33 |

İki kümenin adetlerini topladığımızda A, 63 yeni doğruya karşılık 4.275 eski doğruyu kaybetti. B, 40 yeni doğruya karşılık 4.337 eski doğruyu kaybetti. P185’te 4.653, A’da 9.173, B’de 9.269 BPE dönüşü var. B, A’ya göre sekiz daha az yanlış ve 85 daha az doğru kabul verdi. Bunlar iki geliştirme kümesindeki iş yükünü gösterir. Kümelerin tek bir ortak başarı oranı olarak yorumlanmamalı.

## A3’ün önerisi ve A2’nin kararı

| Küme ve kol | Doğru öneri | Doğru öneride ret | P185’in kaybedilen doğruları içinde hâlâ doğru önerilip eşikte elenen |
|---|---:|---:|---:|
| DEV P185 | 21.071 | 1.549 | — |
| DEV A | 21.008 | 5.214 | 3.743 / 3.782 |
| DEV B | 21.013 | 5.291 | 3.788 / 3.832 |
| P225 P185 | 2.761 | 308 | — |
| P225 A | 2.763 | 794 | 492 / 493 |
| P225 B | 2.765 | 809 | 504 / 505 |

**A’nın kaybettiği 4.275 doğrunun 4.235’inde, B’nin kaybettiği 4.337 doğrunun 4.292’sinde A3 doğru yolu seçmişti.** Bu kayıtlar P562’nin sabit eşiğinin altında kaldı. İki kol birlikte 4.218 eski doğruyu reddetti. Bunların 4.172’sinde üç sistem de aynı kanonik yolu ve fiziksel kimlikleri önerdi. Aynı görüş birliği iki kolun da reddettiği 110 eski yanlışın 103’ünde de var. Bu yüzden yalnızca üç önerinin aynı olması veya eşiği genel olarak düşürmek güvenli kabul için yeterli kanıt sağlamıyor.

P185’in yanlış kabul ettiği konumlardan A dört, B altı tanesinde doğru yolu önerdi ama hepsi BPE’ye gitti. Örneğin ikisi de “kaybettiği”, “kazandığın” ve “ulaştığı” için doğru öneriye geçti. A’nın yeni kabul ettiği 63 doğrudan yalnız üçünde P185’ten farklı bir öneri var. Bunlar “verdiği”, “evini” ve “yönettiği”. B’nin 40 yeni doğrusunda bu özellik yalnız “evini” örneğinde var. P185’in eski önerisi ile son kabulü bu nedenle ayrı izlenmeli.

## 489 tarihsel eşleşme

515 konum ana tablolarda zaten sayıldı. 489 hedef, P185’in 484 doğru kabulüyle sonraki beş doğru öneriden oluşuyor. İki yeni kolun son durumları ve çıktı kimlikleri 515 konumun tamamında birbirinin aynısı.

| 489 hedef içinde | A | B |
|---|---:|---:|
| Doğru A3 önerisi | 484 | 485 |
| Eski kimlikleriyle doğru kabul | 33 | 33 |
| Doğru öneri eşik altında | 451 | 452 |
| Diğer öneri BPE’ye gitti | 5 | 4 |
| Yanlış kabul | 0 | 0 |

- Aynı 33 kabulün 29’u DEV, dördü web. Diğer 456 hedefte iki kol da BPE’ye döndü. İlk 484 içinde “şaşırmış” ve “alınır” iki seçicide de kaynakla uyuşmadı.
- Beş ek konumda “kaybettiği” ve “kazandığın” için iki kol, “gönderdiğin” için yalnız B doğru yolu önerdi. “yerindedir” ve “Katılmayan” için iki öneri de uyuşmadı. Beşinin tamamı iki kolda da reddedildi.
- Kalan 26 uyuşmazlığın 25’i BPE’ye döndü. A, “ister” için bağlacı önerdi ancak kabul etmedi. Tek yanlış kabul “karıştırmamak” oldu. Kaynağın “kar” ile başlayan yolu adaylarda yok, üç sistem de “karış” ile başlayan yolu seçti. Bu konumda aday eksikliği ile A3 seçimi ayrı değerlendirilmeli.

## P564 için öneri

258 farklı adres (yerel kayıt) iki ayrı soruya ayrıldı.

1. P185’in BPE’ye bıraktığı 148 konumu en az bir yeni kol kabul etti. 66 doğru, 78 yanlış ve dört belirsiz kabul var. Yanlışların 65’inde doğru aday yok, 13’ünde var. P185 ile A ve B, 148 konumun 142’sinde zaten aynı fiziksel yolu öneriyor. A ve B’nin ikisinin birden kabul ettiği kesitte 37 doğru, 71 yanlış ve üç belirsiz var.
2. P185’in yanlış kabul ettiği 110 konumu iki yeni kol birlikte reddetti. 79’unda doğru aday var, 31’inde yok. Bu gruptan 30 adres aynı zamanda 515 kontrol grubunda yer alıyor.

Sonraki adımda P185’i taban alıp bu 258 konumun karar gerekçelerini inceleyelim. 66 doğru fırsatı, 65 aday eksiğini, doğru adayın bulunduğu 13 uyuşmazlığı ve dört belirsizi ilk bölümde ayırıp 110 eski yanlışı karşılaştırma için kullanalım. İki kolun da reddettiği 4.218 eski doğruyu özellikle izleyelim. Bir değişiklik önerilirse P185’in 21.975 doğru kabulünü ve 489 tarihsel hedefi ayrı izleyelim. Kaynak etiketi ve aday eksikliği bilgisi yalnız değerlendirmede kullanılmalı. Bu inceleme eşiği veya üretim seçimini değiştirmedi.

## Doğrulama

20261223T204230089233Z koşusunda 464 kaynak, 14 paket dosyası, 153 ara kayıt, 13 çıktı, 40 kayıtlı sınama ve 28.450 adres denetlendi. Model kimlikleri, kayıtlı eşikler, kabul geçişleri, belge toplamları ve panel adresleri kontrol edildi. Çalışma daha önce incelenmiş geliştirme verileriyle sınırlı. Yeni eğitim, kalibrasyon, model çalıştırması, kapalı TEST veya dil modeli bit/bayt ölçümü yapılmadı. Kararlı sürüm P21 olarak kaldı.
