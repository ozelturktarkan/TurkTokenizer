# P434 · Birleşik kayıt incelemesi

[Koşu](runs/20261218T020848015142Z/receipt.json) · [Özet](SONUC.md) · Tablo (yerel kayıt) · Adaylar ve kanıtlar (yerel kayıt) · Kontroller (yerel kayıt)

## Karar

**Sağ başı ve tamlayan bağlantısını ayrı değerlendirelim.** Bir adın iyelikli olması, incelenen sol sözcüğün o adın tamlayanı olduğunu göstermiyor. Sağda başka bir yorumun bulunması da iyelik yolunu elemeye yetmiyor. Bu aşamada hiçbir işareti otomatik kabule veya redde çevirmedim.

Ana TRAIN tablosunda P430’un 3.526 varsayımı ve altı destekli bağı korundu. 3.532 bağ, 3.491 farklı imza ve sıra çiftine karşılık geliyor. 69 bağda metin birimi sırası ile ham dizin farklı. Örneğin “Yolun ortasında” için adresler 1.3.3/14 ile 1.3.3/15, birim sıraları 16 ile 17. Sonraki veri denetimi adres, imza ve birim sırasını ayrı alanlarda doğrulamalı.

### 34 uyarıdan öğrenilenler

- Sekiz bağda iyelikten sonra ortak dış hâl veya çoğul tamlayan ile adıl uyumu var. Üç bağda daha P433 yerel iyeliğe destek buldu. “İşinin ehli firmalarla” yerel iyelikle bütün öbeğin niteleyici görevini birlikte gösteriyor.
- Altı adıl örneğinde daha sağda kişi uyumlu fiilimsi, “kardeşimin yeni yıl hediyesiydi” örneğinde daha sağda iyelik ve ek fiil var. Bunlar, birden çok başın karşılaştırılması için gerekçe sunuyor.
- Sekiz bağda sol sözcüğün ilgeç veya zarf okuması öne çıkıyor. Bunlar altı tekrarsız örnek. Aynı metinler iki kez bağımsız kanıt sayılamaz.
- İki adıl ve altı niteleyicide bu ayrımlardan hiçbiri yeterli ipucu vermedi. “İnanın bunu hiç düşünmüyorum” kesitinde ilk sözcüğün fiil okuması, “sertifikanın aynı anahtarla yenilenmesi” kesitinde araya başka öbek girmesi ayrıca incelenebilir. Sekiz açık durum, diğer 26 bağlantının doğrulandığı anlamına gelmiyor.

### Uyarı dışında görülen karşı örnek

Ana kayıtların 222 uyarısız satırında sol sözcük için ilgeç veya zarf olasılığı var. Bunların **86’sında sağdaki iyelik yollarının tamamı dış hâl taşıyor**. 86 farklı imza ve sıra çiftinin 76’sında sol sözcük “için”. Örneğin “için aklını kaybediyor” biçiminde “aklını” için iyelik ve nesne okumak mümkünken “için”i ona tamlayan olarak bağlamak kuşkulu. Ayrı 29 kontrolde de “için zaman açısından” ile “için ayrı günlük dosyalarında” aynı işaretleri birlikte taşıyor.

Bu sayım tablodaki (yerel kayıt) uyarı sütunu yanlış, sol rakip sütunu doğru olan satırların karşı kanıt sütunuyla kesişimidir. Aday kaydında (yerel kayıt) bu 86 satırın tamamında case_all doğru, quantifier yanlış. Sol rakip bulundu diye sağdaki adayı silmek veya dış hâl bulundu diye bağı kabul etmek iki ayrı hataya yol açabilir. Benzer şekilde uyarısız “Mavi'nin hayatı zaten zor” ve “Caminin dış cephesi çok sade” yerel iyeliği destekleyen yapılardır.

### Çekimli fiil neden tek başına yetmiyor

19 adıl adayında kişi uyumu ve P432’nin geniş geçiş koşulu 10 fiilimsi olasılığı verdi. Çekimli aday zorunlu olunca “kameraların bunu tespit ettiğini” dahil dört aday görünmez oluyor. Kalan altının dördü yalnız bir çekimli konuma dayanıyor. “Geçmesi için”de bu tek dayanak “için”in emir yolu. “Yıkmaması için”de ilave “neler” ve “yapmam” okumaları tümcenin yüklemini kesinleştirmiyor. “Gittiği … ise” kesitinde tek dayanak “ise”. “Her yere gitti”de “yere”nin istek kipi okuması ile “gitti” aynı düzeyde yorumlanmamalı. Bu gözlemler kipleri topluca silmek için kullanılamaz.

## Denetim ve devir

P428’in 20 askısı ve dokuz açık varsayımı P429’un ayrı 29 kaydında korundu. P417’nin üç yazım önerisi ve 52 eski aday eksikliği, “Bunu için” kaynak kaydı ve diğer kontroller kendi gruplarında kaldı. [Denetim](kosu_denetimi.py) 405 kaynak, 13 paket dosyası, altı çıktı ve 23 sınamayı doğruladı. [İnceleme kaydı](kosu_incelemesi.json) ve [makbuz](kosu_inceleme_makbuzu.json) hazır.

P435’te mevcut TRAIN referansını donmuş P21 adayları ve kayıtlı eğitim örneklerinin anahtarlarıyla karşılaştıralım. Kaynak etiketi, geçerli kanonik karşılık, adayda bulunma ve seçici sonucu ayrı sayılmalı. Adayda bulunmayan yol seçiciye yüklenemez. Geçmişte eğitim için seçilmiş örneklerden tüm TRAIN kapsamı çıkarılamaz. Buradaki ajan incelemesi bağımsız doğruluk ölçümü sağlamıyor. Veri, etiket ve model değiştirilmedi. Eğitim, kalibrasyon ve kapalı TEST kullanılmadı.
