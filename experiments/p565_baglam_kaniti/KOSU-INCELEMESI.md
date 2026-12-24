# P565 · 42 eski doğru geri geldi, bir ek yanlış kaldı

[Koşu raporu](SONUC.md) · Değişen kararlar (yerel kayıt) · Dört ek yanlış (yerel kayıt) · Eylem adı kayıtları (yerel kayıt) · [İnceleme sayımları](kosu_incelemesi.json) · [İnceleme makbuzu](kosu_inceleme_makbuzu.json)

**P565, P185’in 21.975 doğru kabulünün tamamını aynı kimliklerle korudu.** P564 bağlamın kaybettiği 42 doğru bu sayıya dahil. 46 kazanımın tamamı ve 17 yanlış kabulü önleyen BPE kararı da korundu. P185’e göre 46 fazla doğru, 16 az yanlış ve 30 az BPE dönüşü var.

## Adres bazında doğrulama

| P564 bağlamdan izlenen sonuç | DEV | Web | Toplam |
|---|---:|---:|---:|
| Geri alınan doğru | 41 | 1 | 42/42 |
| Korunan yeni doğru | 41 | 5 | 46/46 |
| BPE’de tutulan eski yanlış | 10 | 7 | 17/17 |
| BPE’ye geri alınan ek yanlış | 3 | 0 | 3/4 |

- 28 ortak rakip kararından 25’i eski doğruya döndü. Üçü “aksam”, “sandığın” ve “önler” için P185’in aynı belirsiz kabullerine döndü. Bu üçü doğru kazanım sayılmadı. “Sandığın” sözcüğünün kök düzeyinde doğrulanabilen eşleşmesi geri geldi.
- P546 ve seçici grubunda 13 doğru geri geldi, altı yanlış engellendi. Gelecek zaman ve sıfat-fiilde dört doğru geri geldi, bir yanlış engellendi.
- Riskli 11 kabulde yedi doğru korundu. “camiinde”, “balıkçınıza” ve “11 Eylül’den sonraki” içindeki “sonraki” BPE’ye döndü. “Daha sonraki turlarda” içindeki doğru kabul korundu. Üç yanlışın önlenmesi üç yeni morfolojik çözüm üretmedi.
- Diğer 49 kararın 39’u kazanım, 10’u engellenen yanlış. Tamamı aynı kimliklerle kaldı. 112 adresin dışındaki 28.338 konumda değişiklik yok. 4.218 ortak ret grubunun tamamında P185’in doğru kabulü korundu.

## Toplamların yorumu

| Sistem | Doğru kabul | Yanlış kabul | Belirsiz kabul | BPE | Bölünmüş |
|---|---:|---:|---:|---:|---:|
| P185 | 21.975 | 415 | 1.297 | 4.653 | 110 |
| P564 bağlam | 21.979 | 402 | 1.294 | 4.665 | 110 |
| P565 | 22.021 | 399 | 1.297 | 4.623 | 110 |

P185’e göre DEV’de net 41 fazla doğru ve dokuz az yanlış, P225’te beş fazla doğru ve yedi az yanlış kabul var. DEV’in 36 belgesinden 17’sinde, webin 512 belgesinden beşinde doğru tam yol sayısı arttı. Hiçbir belgede doğru tam yol sayısı düşmedi. 46 kazanımın 26’sı “çok” zarfı. Kazanımların farklı kelimelere genellendiği henüz gösterilmedi.

Webde kök düzeyinde beş doğru kazanılırken beş doğru BPE’ye gitti. Doğru kök toplamı 2.951’de kaldı. Yanlış kök 259’dan 257’ye indi. Tam yol uyumsuzluğu yüzünden geri çevrilen “gönderdiğin”, iki “aldığı”, “kazandığın” ve “ulaştığı” örneklerinde P185’in kökü doğruydu. Webin 3.148 tam yol ve 3.788 kök ölçümleri örtüşür.

## 489 tarihsel hedef

P545 aday arşivi, P563 paneli ve P564’ten gelen P546 önerileri karşılaştırıldı. 489/489 tarihsel önerinin anahtarı ve fiziksel kimlikleri eşleşti. Son çıktıda ilk 484 kabulün tamamı doğru. P564 bağlamda kaybedilen “şaşırmış”, “açabilecek” ve “alınır” geri geldi. Beş ek öneri olan “yerindedir”, “kaybettiği”, “gönderdiğin”, “kazandığın” ve “Katılmayan” BPE’de kaldı. Bu 489 konumda yanlış kabul kalmadı. 515 panelin diğer 26 uyuşmazlığı sürüyor.

## Kalan ek yanlış

“Güzellik yarışmasına girecek” örneğinde kaynak “yarışma” adını, ardından üçüncü tekil iyelik ve yönelme hâlini gösteriyor. DEV/3.139.193/80:91 konumundaki kayıtlı P21 araması tamamlanmış. Tek aday “yarış” fiilini eylem adı yapan -ma ile başlayan yol. Kaynak yolu bulunmuyor. Üç sistem de aynı yolu önerdi. P185 BPE’ye dönmüş, P564 bağlam ve P565 kabul etmiş.

[kural.py içindeki ad denetimi](kural.py#L26) hem kökün hem son türün ad veya özel ad olmasını bekliyor. [Kalıcı ad kontrolü](kural.py#L102) bunu soldaki sözcüğe uyguluyor. “Güzellik” için kök “güzel” sıfatı, -lik sonrasında üstlendiği tür ad. Bu nedenle denetim devreye girmedi. Bu durum doğru aday eksiği ile kabul hatasını birlikte içeriyor. Kaynak etiketi veya P21 değiştirilmedi.

## P566 için öneri

Sıfattan türemiş adları tamlayan olarak değerlendiren ek kanıtı yalnız kalıcı ad ile eylem adı ayrımında sınayalım. “Yarışmasına” için mevcut kapının ulaşabileceği güvenli sonuç BPE’ye dönmektir. Özel sözcük veya adres listesi kullanmadan önce 32 aynı ek dizisini ve diğer 720 eylem adı kaydını izleyelim.

| P185’in önerdiği yolda eylem adı | Konum | Doğru | Yanlış | BPE | Belirsiz |
|---|---:|---:|---:|---:|---:|
| Ardından üçüncü tekil iyelik ve yönelme | 32 | 28 | 1 | 3 | 0 |
| Üçüncü tekil iyelik taşıyan diğer yollar | 252 | 201 | 4 | 42 | 5 |
| Kalan eylem adı yolları | 468 | 332 | 3 | 119 | 14 |
| Toplam | 752 | 561 | 8 | 164 | 19 |

Bu döküm yalnız kayıtlı P185 önerilerinde VN_MA etiketi bulunan konumları kapsıyor. Yeni kural sınanmadı. Bir sonraki kıyasta 22.021 doğru kabul, 17 engellenen yanlış, 489 tarihsel hedef ve tüm 28.450 kaynak konumu ayrı izlenmeli.

## Doğrulama sınırı

20261223T220850004382Z koşusunun 845 kaynağı, 13 paket dosyası, 18 çıktısı ve 48 kayıtlı ön sınaması doğrulandı. P563, P564 ve P565 kayıtları adres ve kimliklerle karşılaştırıldı. Bunlar kural geliştirilirken incelenmiş DEV ve P225 verileridir. Bağımsız test veya dil modeli bit/bayt sonucu yok. Deney tekrarlanmadı. P21 kararlı sürüm ve P185 karşılaştırma tabanı olarak korundu.
