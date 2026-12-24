# P569 tamamlandı · İki olası ad etiketi hatası ve beş sıklık öbeği

[Sonuç](SONUC.md) · 15 sözcük (yerel kayıt) · 10 öbek (yerel kayıt) · [İnceleme kaydı](kosu_incelemesi.json) · [İnceleme makbuzu](kosu_inceleme_makbuzu.json)

P569, P568’in kararlarını sabit tutarak iki adayın kaynakla uyumunu ve bağlamın desteklediği görevi ayrı ayrı inceledi. 15 konumun tamamında iki aday da P21 kimlikleriyle doğrulandı. Modelin seçmediği bir yolun bulunması tek başına yeni doğru kabul kazandırmaz.

## “Yer alan” beş örnekte de bir adı niteliyor

| Bağlam | Nitelenen baş | Kaynakta “alan” | Kayıtlı çıktı |
|---|---|---|---|
| listenin ilk sırasında yer alan | İsveç’e | ad | ad, kaynakla uyumlu |
| Kitabınızda yer alan … birkaç | sayfa | ad | ad, kaynakla uyumlu |
| kampüsünde yer alan | yurttan | sıfat-fiil | BPE |
| bilgisayarınızda yer alan veya … duran | fotoğraf ve videolarınızı | sıfat-fiil | BPE |
| tarafında yer alan ve sindirimden sorumlu | organdır | sıfat-fiil | BPE |

İki DEV etiketi öncelikli inceleme adayıdır. “Yer almak” bu bağlamlarda “bulunmak” anlamında. “Alan” biçimini **al- + -an** olarak okumak, soldaki bulunma hâlini ve sağdaki adı birlikte açıklıyor.

- `DEV/3.13.7/41:45` konumunda “ilk sırasında bulunan İsveç’e” okuması anlamı korur. “İsveç’e” üzerindeki yönelme eki “hayranlık duyuyor” yüklemiyle ilişkilidir.
- `DEV/3.270.28/16:20` konumunda “yer alan”, “içeren” ve “aşağılayan” aynı “sayfa” başına bağlıdır. Bu kayıt P568’in 14 konumuna eklenen kontroldür.

Bu iki konum, mevcut kaynağa göre 22.021 doğru kabulün içinde. Üç P225 örneği 27 engellemenin içinde. Son üçünde yanlış ad kabulü önlenmiş, sıfat-fiil adayı çıktıya aktarılmamış.

## “Sık sık” için hangi düzeyi etiketlediğimiz önemli

Beş ikileme de sıklık bildiriyor. İkisi “kullanırım” ve “söylüyormuş” çekimli fiillerine, üçü “vurguladıkları”, “tekrarladıkları” ve “geçiren” fiilimsilerine bağlanıyor. “Sık sık Akut faranjit geçiren” örneğinde ikileme “geçiren” eylemini niteliyor.

DEV dört ikilemenin sekiz sözcüğüne sıfat, P225 bir ikilemenin iki sözcüğüne zarf etiketi vermiş. Seçici on sözcüğü de sıfat olarak kabul etmiş. Kaynak ölçümünde sekiz doğru, iki yanlış var. İki yanlış tek öbeğe ait. Sözcük türünü ve öbeğin zarf işlevini ayrı kaydetmeyi öneriyorum. Tek tek hangi etiketin değişeceği için kaynakların etiketleme ölçütü açıklığa kavuşmalı.

## Korumalar ve sınırlar

| Denetim | Sonuç |
|---|---|
| P568 ile aynı adres, durum, kök, yol ve kimlikler | 28.450/28.450 |
| Kaynağa göre doğru kabul | 22.021/22.021 |
| P185’te yanlışken BPE’ye dönenler | 27/27, 17 eski ve 10 yeni |
| Kazanım ve geri alınan doğru | 46/46 ve 42/42 |
| Tarihsel aday eşleşmesi | 489/489, 484 doğru kabul ve 5 BPE |
| Panelin geri kalanı | 26 yanlış kabul |

Genel toplamda 388 yanlış kabul, 1.297 belirsiz kabul, 4.634 BPE ve 110 bölünmüş konum değişmedi. 388 yanlış kabulün 98’inde doğru aday P21’de yok. Öbür 290 konumda doğru aday mevcut. İki olası etiket hatası için toplamlar değiştirilmedi.

## Sonraki adım önerisi

Önceki 51 kaynakla eşleşen alternatifin 42’si yanlış kabulde, 9’u BPE’de. P569’un incelediği beş web konumu bu 51’in içinde. Kalan 46 konumun 40’ı yanlış kabulde, altısı BPE’de.

Kayıtlı aday çiftlerinde kök ve önceki ekler aynı kalıp yalnız son ek üçüncü tekil iyelik ile belirtme arasında değiştiğinde 165 konum bulunuyor. P570 için bu iki yönü birlikte incelemeyi öneriyorum.

| Kayıtlı durum | Konum |
|---|---:|
| Doğru kabul, alternatif kaynakla uyuşmuyor | 140 |
| Yanlış kabul, alternatif kaynakla uyuşuyor | 20 |
| İki aday da kaynakla uyuşmuyor | 1 |
| Kaynak belirsiz | 4 |

20 fırsatın 16’sında mevcut iyelik yerine belirtme, dördünde belirtme yerine iyelik kaynakla uyumlu. “Notları” örneğinde kaynak üçüncü çoğul iyelik istiyor. Bu nedenle iki seçenekten birini zorunlu tutmamak gerekir. Bunlar kayıtlı karşılaştırmalardır. Yeni deney çalıştırılmadı.

## Kayıt denetimi

`20261223T234156162729Z` koşusunun 1.013 kaynak, 13 paket dosyası ve 17 çıktısının özetleri doğrulandı. 48 kayıtlı sınama geçti. 15 kaynak etiketi özgün DEV ve P225 kayıtlarıyla, koruma listeleri P568’le ve tarihsel öneriler P545 ile P563 arşivleriyle karşılaştırıldı.

Bu inceleme ajan taslağıdır. DEV ve P225 geliştirme ve regresyon verisidir. Bağımsız doğruluk artışı ölçülmedi. Eğitim, kalibrasyon, etiket değişikliği, kapalı TEST erişimi ve üretime aktarım yapılmadı.
