# P523 · Karar ve ölçüm yöntemi

## Ortak karşılaştırma

Önce P21 kilidi ve P522’nin onarılmış raporuyla ilk koşu arasındaki bağ doğrulanır. P501 sınırları, P508 donmuş adayları, P502 dalları ve P514–P519 ipuçları aynı cümle sırasıyla okunur. 27.512 cümlenin 364.498 konumundan 295.907’si uygundur. Önerisiz konumlar da sıra karşılaştırmasına dahildir. P520 E, P521 dar ve P522 yapı ile bağlam kararları yeniden hesaplanır. Kayıtlı P522 izinde fark varsa karşılaştırma durur.

Yeni kurallara giriş koşulu P521 dar yolunun E’den ayrılmasıdır. Bu durum 1.036 konumu kapsar. P522 yapı koşulu farklı bir yola karar vermişse bu önceliği korur. Böylece 44 yapısal kazanım kurgu gereği sabittir. Diğer 947 eşleşme ve 45 uyuşmazlık aynı karar işlevinden geçer. Kurallar konum listesi, doğru yanıt veya model seçimi almaz. Önceki TRAIN sonuçları tasarımda kullanıldı. Bu çalışma bağımsız genelleme ölçümü sağlamaz.

## Karar dayanakları

- K15.3’te eksiz zarf rakibine karşı aynı sıfat kökünün hem CONV_CASINA hem DERIV_MANNER_CA yolu aranır. Eski yolda ilgisiz ad çözümlemesi varsa karar korunur. Ünsüz sonlu saydam gövde veya aynı kökten +lI zinciri ile yakın eylem aranır. Hemen izleyen -mak / -mek adayı ayrıca tanınır. Ünlüyle biten yalın sıfatlarda bir eylemin bulunması tek başına yeterli görülmez. Bu ayrım bir TRAIN varsayımıdır. Büyük harfli özel ad adayı için ardından başka bir özel ad ve iyelikli baş aranır.
- K02.2’de eksiz tür adı, eksiz zarf ve sıfat aynı anahtar içinde kök ve son tür denetlenerek karşılaştırılır. Derece, yakın ad, işaret sözü ve araç hâli, ölçü birimi ayrı ipuçlarıdır. “Bir çok” ve “birden çok” benzeri nicelik öbekleri derece kararından ayrılır.
- K04.2’de tamlayanla yarışan ilgeç, emir nesnesi, iyelikli eylem adı, başlık ve bağımsız isim dizisi incelenir. Belirtme yoluna geçişte iyelikli adayla aynı ad kökü aranır. Eksiz ad, sıfat ve zarf okumaları bir aradaysa çoğul iyelikli baş veya ad zinciri ayrıca aranır. Yalnız ek koşulda, yönelme ve ilgeç ya da bağlaç öncesi başka bir iyelikli baş ek dayanak sayılır. Bu daha belirsiz varsayımın maliyeti ayrıca gösterilir.
- K16.2’de yeni yol seçilmez. Dört eski eşleşme kontrol olarak kalır.

Sınır, noktalama ve bağlaçlar komşu taramasını durdurur. Eylem penceresi en çok beş, diğer ek ipuçları en çok üç sözcüktür. Birden çok aday, yetersiz kanıt veya kişi kısıtı durumunda önceki öneri korunur. P21 dışından aday eklenmez. Örneğin “tüm aktarım işlemi” içindeki ilk tekil iyelik önerisini yalnız eski yol öyleydi diye geri getirecek bir istisna yoktur.

## Kapanış ve gerileme denetimi

İzler kapandıktan sonra P435 kaynakları ve ölçüm grupları okunur. 22 eski doğrunun geri kazanımı için tek önerinin E’nin özgün tam anahtarına eşit olması gerekir. Kaynakla uyuşmayan iki farklı yol arasında geçiş ayrıca sayılır. 991 eşleşmeden kayıp varsa sayı ve adresleri saklanır. Net fark, düzeltme sayısından kayıplar çıkarılarak bulunur. 63 hassas örnek ve 44 kazanım bu 991’e tekrar eklenmez.

Dört dalın 11.613 ana konumunda ve dışarıdaki 284.294 konumda tek, çoklu, sessiz ve çelişkili öneriler ayrı ölçülür. Yeni karar kapsamı dışındaki 10.577 ana konum ve dış alan değişmemelidir. 1.580 sabit yanlış ve 100 eski çelişki açık kalır. Eski 17 risk adresindeki 13 doğru, 1.834 kişi, 41 zarf ve 257 seçici kontrolü ayrıca izlenir. Kaynak yolu eksik adaylar seçici hatası sayılmaz. 26 kaynak inceleme kaydı otomatik düzeltilmez.
