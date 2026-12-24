# P568 · Dokuz doğru geri geldi, on yeni engelleme korundu

[Koşu raporu](SONUC.md) · 27 konum (yerel kayıt) · Değişen dokuz karar (yerel kayıt) · Koşudaki 14 etiket farkı (yerel kayıt) · Etiket incelemesi için 14 + 1 konum (yerel kayıt) · [Sayımlar](kosu_incelemesi.json) · [İnceleme makbuzu](kosu_inceleme_makbuzu.json)

**P568, P566’nın 22.021 tam yol doğrusunu aynı kimliklerle korudu.** P567’ye göre dokuz BPE kararı eski doğruya döndü. Yeniden kabul edilen yanlış yok. P566’ya göre tek fark, önceki on yanlış kabulün BPE’ye dönmesidir. Yeni bir morfolojik yol üretilmedi.

| Karşılaştırma | Doğru kabul | Yanlış kabul | Belirsiz kabul | BPE | Bölünmüş |
|---|---:|---:|---:|---:|---:|
| P185 | 21.975 | 415 | 1.297 | 4.653 | 110 |
| P566 | 22.021 | 398 | 1.297 | 4.624 | 110 |
| P567 | 22.012 | 388 | 1.297 | 4.643 | 110 |
| P568 | 22.021 | 388 | 1.297 | 4.634 | 110 |

P185’e göre 46 ek doğru ve 27 daha az yanlış kabul var. Bu 27 engellemenin 17’si önceki çalışmalardan, 10’u P567’den geliyor. 46 kazanımın ve daha önce geri alınan 42 doğrunun tamamı korundu. Bu gruplar 22.021 doğrunun içinde. Webde “cevap verme” konumunun yanlış tam yolu engellenirken doğru kökü de BPE’ye gitmişti. Tam yol ve kök ölçümleri ayrı değerlendirilmeli.

## 27 konumun sonucu

- “Açık açık”, “kolay kolay” ve “sık sık” sonrasında birden çok aday vardı. “Tek tek” sonrasındaki baş BPE’deydi. Bu dört ikilemede sekiz sözcük P566’nın sıfat çözümüne döndü. “Yavaş yavaş kayboluyor” örneğinde sağdaki çekimli fiilin tek adayı vardı ve iki ret korundu.
- Dokuzuncu geri dönüş “yer alan İsveç’e” içindeki “alan”. Sağdaki hâl ekli özel ad nedeniyle P566’nın ad okumasına dönüldü. Bu karar kaynakla eşleşiyor. Dilbilgisel yorumu aşağıda ayrıca değerlendiriliyor.
- Sekiz ek kontrolün çıktıları değişmedi. DEV’de altı doğru, webde aynı “Sık sık” ifadesinin iki sözcüğünde yanlış kabul var. 27 konumda toplam 15 doğru, 2 yanlış, 10 BPE bulunuyor. Diğer 28.423 konum P567 ile aynı.
- 515 panel adresi değişmedi. P545 aday arşivi ve P563 paneliyle 489 tarihsel önerinin anahtarı ve fiziksel kimlikleri doğrulandı. 484 doğru kabul, BPE’de kalan beş ek öneri ve 26 yanlış kabul var.

## Kaynak etiketleri

27 konumun 23’ü kısa öbek karşılaştırmasına girdi. Bunların 14’ünde, dokuz cümleye dağılmış iki öbek için farklı referans okumaları var. Bu sayı hatalı olduğu kanıtlanmış etiket sayısını göstermez.

### “Yer alan” için öncelikli inceleme

DEV’de “listenin ilk sırasında yer alan İsveç’e” örneğinde kaynak “alan” sözcüğünü ad olarak işaretliyor. Burada “yer alan” öbeği İsveç’i niteliyor. “İsveç’e” üzerindeki yönelme eki “hayranlık duyuyor” yüklemiyle ilişkili. Bu yüzden “al-” fiilinin “-an” sıfat-fiil biçimi daha güçlü bir okuma. Üç web örneğinde kaynak bu biçimi kullanıyor ve eski ad kabulleri BPE’ye gönderilmiş.

Koşunun 27 konumu dışında kalan DEV/3.270.28/16:20 adresinde “Kitabınızda yer alan … birkaç sayfa” örneğinde de aynı ad etiketi var. Burada “yer alan”, “içeren” ve “aşağılayan” aynı “sayfa” başını niteliyor. Bu ikinci örnek ilk yorumu güçlendiriyor. İki DEV etiketi için ayrı inceleme öneriyorum. İkincisi koşunun 14 konumuna eklenmedi.

### “Sık sık” için etiketleme düzeyi

DEV’de dört cümlede sekiz sözcük sıfat, P225 webde bir cümlede iki sözcük zarf etiketli. “Sık sık kullanırım” ve “Sık sık Akut faranjit geçiren hastalarda…” örneklerinde öbek eylemin sıklığını bildiriyor. Kökün sözlük türü ile öbeğin cümledeki işlevi ayrı incelenmeli. On etiketi topluca hatalı kabul etmek için yeterli dayanak yok.

## Karar sınırı

P568 geliştirme karşılaştırması için P567’nin önüne geçti. Kaynak etiketleri, adaylar, model ve eşikler değişmedi. Aynı örnekler kural tasarımında kullanıldığı için bağımsız genelleme sonucu çıkarılamaz. Önceki 51 doğru alternatifin dokuzu BPE’de, 42’si hâlâ yanlış kabulde. Bu alternatifler çıktıya yazılmadı.

20261223T225904506771Z koşusunun 970 kaynağı, 13 paket dosyası, 21 çıktısı ve 47 kayıtlı ön sınaması kontrol edildi. Tüm 28.450 adres ile 27 hedefin özgün DEV ve P225 referansları karşılaştırıldı. Bu inceleme ajan taslağıdır. Deney yeniden çalıştırılmadı. Eğitim, kalibrasyon, kapalı TEST veya üretim değişikliği yok.
