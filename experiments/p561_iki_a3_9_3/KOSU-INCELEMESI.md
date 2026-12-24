# P561 · İki A3 eğitiminin karşılaştırması

[Koşu raporu](SONUC.md) · Günlük (yerel kayıt) · Değişen 16 karar (yerel kayıt) · [İnceleme verileri](kosu_incelemesi.json) · [İnceleme makbuzu](kosu_inceleme_makbuzu.json)

**İki A3 kaydı da ayrı A2 kalibrasyonuna hazır.** A'yı temel karşılaştırma kolu olarak tutalım. B'nin ana grupta net kazancı yok. Koruma grubunda dört eşleşme kaybediyor. B'nin kendi güven puanlarıyla daha az yanlış kabul üretip üretmediği hâlâ açık.

## Süre ve 9/3

Kullanıcının CMD çıktısında yer alan 90 günlük satırı kayıtlı koşuyla aynı. Düzeltmeden sonraki koşu yaklaşık 5 dakika 42 saniye sürdü. Ortak matris hazırlığı 33,6 saniye, iki eğitim toplam 277,4 saniye aldı. Kalan süre kaynak denetimlerini, değerlendirmeyi ve raporlamayı da içeriyor. P560'taki 8–17 dakika bütçe tahminiydi. P543'te iki eğitimin toplamı 290,3 saniyeydi.

İki kol da 174.247 doğal ve 576 yardımcı örnekle sıfırdan eğitildi. Durdurma grubu 17 belgede 10.247 örnek. Her beş L-BFGS-B adımında ve gerekirse son adımda ölçüm yapıldı. Her iki kolda da gradyan için belirlenen yakınsama koşulu sağlandı. 250 adım üst sınırdı. 9/3 durdurma eşiğine ulaşılmadı.

| Kayıt | A | B |
|---|---:|---:|
| Süre | 138,6 sn | 138,8 sn |
| Adım / amaç çağrısı | 154 / 163 | 155 / 164 |
| Doğrulama / en iyi kayıt sayısı | 31 / 24 | 31 / 22 |
| En yüksek sabır / joker | 2 / 1 | 2 / 0 |
| Son sabır / joker | 0 / 0 | 1 / 0 |
| Geri yüklenen adım | 154 | 150 |
| Seçilen kaydın belge ortalamalı kaybı | 0,122809 | 0,122773 |
| Seçilen kaydın doğrulama eşleşmeleri | 9.851 | 9.853 |

- A kolunda (yerel kayıt) 85. adımda öğrenme kaybı düşerken doğrulama kaybı 0,127292'den 0,130769'a çıktı. 17 belgenin 10'u kötüleşti. Dört koşul birlikte gerçekleşince joker 1/3 oldu. 90. adımda kayıp toparlanınca joker sıfırlandı. Sabır 2/9'a ulaştı. 95. adımda yeni en iyi kayıtla iki sayaç da sıfırlandı.
- B kolunda (yerel kayıt) 150. adımdan 155'e belge kaybı 0,122773'ten 0,122823'e yükseldi. 150. adımın geri yüklenmesi durdurma grubunda 9.850 yerine 9.853 eşleşme sağladı. Aynı farkı iç değerlendirmeye taşımak için son adımın o gruptaki sonuçları gerekir.
- Kayıt seçiminde belge ortalamalı kaybın en az 0,0001 düşmesi arandı. Salt doğru sayısı en yüksek ölçümler A'da 80. adımda 9.863, B'de 115. adımda 9.855 oldu. Bunlar farklı seçim ölçütleri. Kayıtlar sonradan değiştirilmedi. Bu iki koşu 9/3'ün ne kadar süre kazandırdığını ölçmüyor.

## İlk aday seçimindeki değişim

Kazanım ve kayıp, B'nin A'ya göre kaynak çözümlemeyle eşleşme değişimini gösterir. Ana ve koruma satırlarının toplamı 7.053'tür. Diğer kesitler bu toplamın içinde yer alır.

| Kesit | Konum | A | B | Kazanım | Kayıp | Net |
|---|---:|---:|---:|---:|---:|---:|
| Ana | 3.347 | 3.219 | 3.219 | 2 | 2 | 0 |
| Koruma | 3.706 | 3.557 | 3.553 | 4 | 8 | −4 |
| Tüm iç değerlendirme | 7.053 | 6.776 | 6.772 | 6 | 10 | −4 |
| Ana, yeni yüzey | 580 | 528 | 529 | 1 | 0 | +1 |
| Ana, yeni kök ve yüzey | 84 | 70 | 71 | 1 | 0 | +1 |
| Tümü, ek sütun etkin | 757 | 672 | 666 | 2 | 8 | −6 |
| Tümü, ek sütun etkisiz | 6.296 | 6.104 | 6.106 | 4 | 2 | +2 |

Ana grupta iki kol da %96,176. A'nın örnek başına kaybı 0,132815, B'ninki 0,133178. B eksi A için 17 belgeyle yapılan 2.000 eşlenmiş örneklemede %95 aralık doğrulukta −0,077 ile +0,086 yüzde puan, kayıpta −0,000400 ile +0,001344. Bir belge artıda, biri ekside, 15'i eşit. Veriler ana grupta kesin bir üstünlük göstermiyor.

| Ana örnek | A'nın seçimi | B'nin seçimi | B'nin sonucu |
|---|---|---|---|
| Çek | Ad | İkinci tekil emir | Kazanım |
| Düzce | Sıfat | Özel ad | Kazanım |
| başkalarına | Üçüncü çoğul iyelik | Üçüncü tekil iyelik | Kayıp |
| gerçeği | Belirtme | Üçüncü tekil iyelik | Kayıp |

Yeni yüzey ve yeni kök gruplarındaki tek artış aynı “Düzce” konumundan geliyor. Kök ve tür sözlükte vardı. İki ana kazanımda da ek sütunlar etkin değildi. Dolayısıyla bu iki kazanımı doğrudan ek sütunlara bağlayamayız. Ortak özelliklerin ağırlıkları da iki eğitimde ayrı öğrenildi.

Koruma grubundaki dört kazanım “yorumu”, “avantajlarını”, “sahiplenene” ve “görüşü”. Sekiz kayıp iki “aldığı” ile “rakamı”, “kötümser”, “katılacak”, “ettiği”, “bilgilendirilmediği” ve “istedikleri”. P557'nin 146 kontrol adresinde A 132, B 127 eşleşti. Beş kayıp da hem -DIK hem iyelik–belirtme grubuna giriyor. Bu grupların kayıplarını toplamak aynı örnekleri iki kez sayar.

Tüm iç değerlendirmede 6.766 ortak doğru ve aynı çözümlemede 271 ortak uyuşmazlık var. A2'nin bu ortak hatalarda ne sıklıkla kabulden vazgeçtiğini yalnız A2 değerlendirmesine uygun konumlarda izleyelim. A2 seçilen yolu değiştiremez.

## Ayrı çoğul kontrolü ve sıradaki karar

Üç ayrı örnekte (yerel kayıt) iki kol da hem sekiz hem üç adayla “geçememeleri” ve “Vermeleri” biçimlerini eşleştirdi. “almaları” için ikisi de adın çoğulunu buldu, iyeliği üçüncü tekil seçti. Kaynak üçüncü çoğul. Bu üç örnek ana tabloya eklenmedi.

[P560 planına](../p560_iki_a3_ve_a2_plani/A2.md) göre P562'de A3-A ve A3-B sabit tutularak her biri için kendi A2'si kurulabilir. Uygunluk kontrollerinden önce 6.165 etiketli uyarlama, 7.024 eşik ve 4.989 iç değerlendirme konumu var. Uyarlama beş belge grubuyla yapılacak. İki ayrı eşik sabitlendikten sonra önce yanlış ve belirsiz kabulleri, benzer riskte doğru kabulü, gereksiz reddi, BPE'ye dönüşü ve olasılık kalibrasyonunu karşılaştıralım. Doğru adayın olmadığı durumlar ayrıca raporlanmalı.

İnceleme yalnız kayıtlı dosyalara dayanıyor. 14 paket dosyası, 85 kaynak, 24 çıktı, 42 kayıtlı sınama ve 62 doğrulama kaydı kontrol edildi. İki kolun da son kullanıma ayrılan ağırlıkları kendi en iyi kaydıyla aynı. A2, DEV, web, 515 konumluk panel ve BPE bu koşuda ölçülmedi. Eski 489 eşleşme için yeni bir koruma sonucu yok. İç sonuçlar bağımsız başarı ölçüsü değildir.
