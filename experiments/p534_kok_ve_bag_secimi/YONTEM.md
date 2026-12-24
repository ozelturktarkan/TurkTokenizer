# P534 · Yöntem ve değerlendirme

## Aynı koşuda üç başvuru seçimi ve dört yeni karşılaştırma

P533’ün `20261222T193832352850Z` koşusu ve inceleme makbuzu başlangıç kaydıdır. P21 sözlüğü, anahtarlar, model ve etiketler korunur. Koşu 27.512 cümledeki 364.498 birimin sırasını doğrular. 295.907 uygun konumun 11.613’ü ana alanda, 284.294’ü dış karşılaştırmadadır. P533 kayıtları tekrar hesaplanır ve önceki izlerle bire bir karşılaştırılır.

K02.2 ve K04.2 dallarında 5.828 tek öneri aynı aday denetiminden geçer. P533’te en az bir rakip önerilen konumlarda ek kanıt aranır. Bu koşula 182 ayrı yazımın 260 konumu uyar. Adresler, önceki isabet bilgisi, seçici tercihi ve kaynak etiketi karar işlevine aktarılmaz. Kararlar kaydedildikten sonra P435 kaynaklarıyla ölçüm yapılır. Yeni koşullar yalnız mevcut özgün adaylara dönebilir.

| Koşul | İşlev |
|---|---|
| `ekli33` | P533 ekli kök seçimi. Tüm farkların temeli |
| `ek32` | P532’nin 6.766 eşleşmeli eski seçimi |
| `ek33` | P533 ortak seçimi. Yalnız bu koşulun kazandığı 46 konum izlenir |
| `kok34` | Yalnız türetme ve kök sınırı denetimi |
| `bag34` | Ekli kök kararlarını koruyarak bağlam önerilerini karşılaştırma |
| `dar34` | İki denetimde yalnız güçlü kanıt |
| `ek34` | İki denetimde güçlü ve orta düzeyde kanıt |

## Kanıtlar

**Yerleşik ad ve türetme.** P525’in ad çekimi çeşitliliğiyle birlikte P508 önbelleğinden yalın türler ve tek fiil köküne bağlanabilen doğrudan çekimli yazımlar kullanılır. Fiil için emir ve geniş zaman dışarıda bırakılır. Aynı yazımın harf büyüklüğü farklı tekrarları bir kez sayılır. Hedef yazım kendi fiil desteğini oluşturamaz. Bu kayıtlar olası çözümlemelerdir. Başka bir fiil çekiminin görülmemesi tek başına bir adın sözlükleştiğini göstermez.

- Eylem adlarında ad çekimi çeşitliliği, bağımsız fiil çekimi, tamlayan, nesne ve yüklem birlikte incelenir. “Düğmeyi” ve “açıklamayı” aynı dış çekimi izlese de kök desteği farklı olabilir. “Başka bir …” yapısında araç hâli ve -ış/-iş türetimi birlikte değerlendirilir.
- Sıfattan -lık türetiminde kısa kökün ad okuması, uzun biçimin ad çekimleri ve derece işaretleri karşılaştırılır. Çoğul ile geniş zaman yarışında doğrudan nesne ve çekimli fiil kanıtı aranır.
- Adın önündeki sıfat, belirtisiz tamlamanın ilk adı ve adlaşmış sıfat için belirleyici, derece, çoğul ve iyelikli başın birlikte bulunması denetlenir.

**Sağdaki rakip baş.** P526 öbek sınırları geçilmez. Fiilimsi türü, iyelik ve dış hâl aynı adayda aranır. “Kamyonu sürmesini” yapısındaki iyelikli eylem adı ve belirtme hâli, sağda ayrı bir ad adayı bulunsa bile güçlü kanıt sayılabilir. “İsteği üzerine” yapısındaki olası geniş zaman sıfat-fiili tek başına yeterli görülmez. Araya zarf girdiğinde değişiklik için gereken doğrudan bağ kurulmaz. Olumsuz -DIK için rakip doğrudan ad yolu ayrıca aranır.

**Birleştirme.** Kök denetimi tek başına P532’deki ad yoluna dönebilir. Kök değişimine karşı yeterli kanıt yoksa farklı bir bağ önerisi ekli kökü geçersiz kılamaz. Kalan rakiplerde en yüksek düzeyde tek seçim aranır. Eşit kanıtta o aşamadaki karar korunur. Düzeyler kural önceliğidir. Puanlara göre koşul seçilmez.

## Koruma ve ölçüm

260 konumun 159’unda iki P533 koşulu P532’den aynı yola geçti, 98’inde farklı yol seçti, üçünde ortak koşul eşit kanıtla eski yolunu korudu. Bu gruplar ile kazanım hedefleri iki ayrı sınıflandırmadır.

- Önceki 52 kayıp ve yalnız ortak koşulun kazandığı 46 seçim ayrı sayılır. Yalnız ekli kökün kazandığı karşılık gelen 46 konum 143 etkin korumanın içindedir. Eski 6.766 eşleşme, her iki 6.812 kümesi ve 28 sağ komşu ayrıca izlenir.
- “Sorumluluğu” konumunda gereken kaynak türü mevcut adaylarda yoktur. Bu konum değişse bile puan dışında tutulur. İki daldaki 18 aday eksiği ayrı tablodadır. Sekiz eski etiket şüphesi puanlamada kalır.
- Ana alandaki toplam, 6.812 üzerine geri kazanılanlar, ek eşleşmeler ve diğer kazanımlar eklenip yeni kayıplar düşülerek denetlenir. 7.632 puanlanabilir tek önerinin sayısı değişmemelidir. Başka bir yanlış yola geçiş kazanım sayılmaz.
- 373 açık gelecek konumu, önceki 100 çelişki ve 284.294 dış karşılaştırmada değişim olmamalıdır. 1.834 kişi, 41 zarf, 257 seçici eşleşmesi ve 17 risk de raporlanır.

Sonuçlar mevcut TRAIN üzerinde geliştirme ve regresyon ölçümüdür. Görülmemiş sözcüklere genelleme ayrıca sınanmalıdır. Eğitim veya üretime aktarım yapılmaz.
