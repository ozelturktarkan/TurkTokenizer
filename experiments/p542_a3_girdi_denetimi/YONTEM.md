# P542 · Denetim yöntemi

## A3’ün gördüğü girdi

`a23.runtime.checked_ranker` aynı sözcük grubunun ham dizisini, yerel sırayı ve hedefin kanonik anahtarlarını gözlemciye verir. P424 önbelleğinin P11 ana kayıtları P21 farkıyla birleştirilir. P21 sırasındaki gibi anahtarlar tekilleştirilip sıralanır. Gözlemci sabit sıfırlar döndürür. Karar, fiziksel yol seçimi, kabul ve BPE çağrısı yapılmaz. Kaynak sözcükler `source_view` ile tek boşluk kullanılarak planlanır. Özgün kayıtta kaybolan boşluk çeşitleri geri kurulmaz.

İlk geçiş yalnız sözcükleri ve kontrol ayrımı için kimlikleri okur. Konum, rol, etiket, seçici önerisi, P541 tercihi ve A2 sonucu `Probe.score` girdileri arasında yoktur. İkinci geçiş ilk kayıt kapandıktan sonra P501, P435 ve P541 adreslerini karşılaştırır. P435 hedefi yalnız veri tutarlılığı ve aday desteği denetimi içindir. Sözlük ve model öğrenmesi yoktur.

## 98 satırın yorumu

- **B** grubunda üç yüzey koşulu bulunur. Türkçe büyük harf ve NFC kuralları P417 ile aynı. Bir son harf dizisi tek başına ek sınırını kanıtlamaz.
- **A** grubunda altı koşul görülen hedef adaylarının tamamında aranır. P501 ile farklar aramanın tam olduğu ölçüm alanına aittir. A3 eksik ve tam aramanın aynı anahtarları döndürdüğü iki durumu ayıramaz. Bu işaretler ilk öneri listesinden çıkarılır.
- **C** grubunun üç tanımı komşu adaylarını ve aralığı gerektirir. Sıfır olumlu P501 gözlemi yeni bir A3 ölçümü gibi yazılmaz.
- **Y** grubundaki 44 bağ ve **S** grubundaki 42 anlam tanımı için mevcut gerekçe, ilgili dallar ve başvuru dosyaları saklanır. P542 bunlara otomatik etiket üretmez.

`fit_examples` iç A3 öğrenme rolüne ayrılmış, P21 örnekleriyle tam hizalı P501 konumlarında olumlu işaret sayısıdır. `fit_varied` bu örneklerde en az iki farklı (başlangıç türü, olay adları dizisi, son tür) bulunanların sayısıdır. Yalnız kök yazımının değişmesi yeterli sayılmaz. Sözcük başına sabit bir değeri her adaya aynı biçimde eklemek sıralamayı değiştirmez. Adaya özgü etkileşimlerin ek katkısı sonraki bir karşılaştırmanın konusudur. P21 hâlihazırda 2–4 harf sonlarını, adayın ek dizisini ve yakın bağlamı kullanır.

## Eğitim girdileri

Doğal P21 örneklerinde cümle, belge, birim, yerel sıra, hedef, adaylar ve rol P435 ile denetlenir. 210.010 tam sözcük ve 86 tek çekirdekli örnek ayrı tutulur. Eski matrisin her satırı dondurulmuş P21 özellik fonksiyonuyla yeniden hesaplanır. Etiket başlangıçları, tek olumlu hedef, sütun aralığı ve değerleri doğrulanır. 576 P17 yardımcı örneğinde hedef dizisi, matris yapısı ve iç rollerle içerik örtüşmesi araştırılır. 288 çift satırının yalnız matris yapısı denetlenir.

`ranker_fit`, `fit`, `threshold` ve `assessment` rollerinin altı çiftinde belge, bağlam imzası, ham sözcük dizisi ve küçük harfe çevrilmiş birim dizisi karşılaştırılır. Ayrılan 11 cümle ve 55 kontrol ayrı sayılır. Bu veriler daha önce incelenmiştir. Bağımsız başarım, görülmemiş metne genelleme veya etiket doğruluğu iddiası yoktur.

P541’in 6.982 eşleşmesi, 36 tarihsel kaybı, 650 uyuşmazlığı, 100 çelişkisi, 100 niteleme ve 152 kaynak incelemesiyle 908 eski seçici karşılaştırması yalnız kontrol tablolarına girer. Paneller örtüşebilir. Hiçbiri eğitim örneği seçmek için kullanılmaz.

## Karar

Yalnız doğrudan hesaplanan, P501 ile aynı kalan ve aday türü veya olay dizisi ayrışan öğrenme örneği bulunan işaretler önerilebilir. Rol örtüşmesi, matris veya yüzey farkı gibi sorunlar `sozlesme.json` içinde kaydedilir. Veri bütünlüğü ihlalinde başlatıcı durur. Koşunun bitmesi herhangi bir işareti etkinleştirmez. A1 ve BPE sabit kalır. Sonraki A3 için ayrı A2 ve kullanıcı onayı gerekir. CALIB, DEV ve kapalı TEST bu denetimin veri kaynakları arasında yoktur.

## Cümle içinde farklı kayıt sırası

İlk koşuda `1.3.256/12` adresinde kaynak “artık.”, P21’in tek çekirdeği “artık” idi. P21 bu örneği aynı cümlenin 13–17. konumlarına ait örneklerden sonra kaydetmiş. Bu yüzden P435’in artan sözcük sırası ile P21 matrisinin satır sırası ayrı izlenir. Cümle kimliği ve sözcük konumu birlikte eşleştirilir. Özellikler, hedefler ve adaylar P21’in fiziksel sırasıyla doğrulanır. Aday sayıları P435’teki konumlarına geri bağlanır. Eksik, fazla, yinelenen veya başka cümleye ait satırlar kabul edilmez.

İlk koşunun 38 sınaması ve sekiz yeni sınama hazırlanan sürümde birlikte çalışır. Taramanın kodu, girdileri, konum kapsamı ve dosya özetleri sabit tutuldu. Önceki koşu matrisi tamamlamadığı için matris denetimi baştan yürütülür.
