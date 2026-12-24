# P454 · K19.1 için ad sınırı ve ek bağlam

## Başlangıç ve koruma

[P453’ün](../p453_arac_adi/KOSU-INCELEMESI.md) aynı 37 ana konumunda 13 erteleme ve bir ad sınırı farkı var. Önceki 23 tam eşleşmenin 16’sında tek öneri bulunuyor. Yeni bir eşleşme, önceki bir kaybı gizlememeli. Her aşamada kazanılan ve kaybedilen adresler, kaybedilen tek öneriler ve 23 konumda aday listesi ile ad sınırının bire bir korunup korunmadığı kaydedilir.

47 boş liste ile iki “Okuyucusu’nun” kök eksikliği puanlamanın dışında. “Görev Zamanlayıcısı” ve “sürücüler” ayrıca izlenir. Komşu yazım değiştirilmez. Üç eski yazım önerisi ile 52 eski aday eksikliği 86 hedefe eklenmez.

## Verinin ayrılması

Karar geçişi ham metni ve P453 izlerini (yerel kayıt) kullanır. Etiketlere, hedef adres listesine ve grup bilgisine bu geçişte bakılmaz. Adın aday başlangıçları ile aynı yolda fiil kökü, V_AGENT ve üçüncü tekil iyeliği taşıyan seçenekler P453’ten gelir. Yeni çözümleme üretilmez. Hedefler ancak izler kapandıktan sonra karşılaştırılır.

Tanıklar yalnız P453’te zaten teknik dayanak almış adlardan seçilir. Yeni öneriler başka bir karara dayanak olarak geri beslenmez. İki kullanımın en az bir ortak fiil kökü bulunmalıdır. Türkçe küçük harfe çevrilmiş tam cümle metni aynı olan kayıtlar tek tanıktır. Hedefin kendi metni bütün kopyalarıyla dışarıda kalır. Bütün örnekler aynı TRAIN belgesindedir. Farklı metinler bağımsız belge kanıtı sağlamaz.

## Birikimli koşullar

1. **P453.** Kayıtlı teknik bağlam önerileri ve ad sınırları başlangıç değeridir.
2. **Ad sınırı.** İlk sözcükte yalın sıfat adayı olmalı, ortak ad okuması bulunmamalı. Uzun ad başka metinde destekleniyorsa kısaltma yapılmaz. Sonraki başlangıcın verdiği kısa ad, aynı fiil köküyle en az iki başka metinde kayıtlı olmalıdır. Yalnız sol sınır değişebilir. Böylece “Geçerli” gibi bir sıfatın dışarıda kalması sınanırken “Kapanma Olayı …” ve “Grup İlkesi Nesne …” örnekleri korunabilir. Sıfatın hangi başı nitelediği ayrı bir sorudur.
3. **Fiil tabanı ve çatı.** Hemen sağdaki adayı ve hedefin dış hâlini birlikte denetle. Belirtme ekli nesne için “başla + t” veya “çalış + tır” yolunda ettirgen emir ara. Dış hâl almamış araç adında “etkin” veya “pasif” tabanının fiilleşme, ettirgenlik ve edilgenlik dizisini koşul veya zaman yapısıyla karşılaştır. “Açılır” gibi edilgen geniş zaman için adın içinde ek bir iyelikli öğe de aranır.
4. **Virgül sonrası.** Başın hemen sağındaki tek virgülden sonra en fazla üç sözcük incelenir. Aynı adın en az bir diğer metinde teknik tanığı ve sağda teknik ad adayı bulunmalıdır. Yeni bir büyük harfli öğe, kişi, özne zamiri, bağlaç, noktalama, grup sınırı veya yalnız fiil okumalı birim geçişi durdurur. Bu koşulu geçemeyen virgüllü örnek, genel tekrar kuralıyla geri alınmaz.
5. **Aynı adın tekrarı.** Yerel ipucu eksikse aynı adın en az iki farklı metinde teknik bağlamda bulunması öneriye destek verebilir. Bu son ana koşuldur. Başka araç adlarının yalnız son sözcüğü paylaşıyor olması yeterli değildir.
6. **Ayrı başvuru önerisi.** “Hakkında … bilgi … bkz.” yapısında önceki ad kökü, daha uzun araç adının iç iyeliği ve fiil kökü birlikte karşılaştırılır. En az iki farklı metin gerekir. Kısa ve uzun adın aynı varlığa gönderdiği kesinleşmediğinden bu ek öneri ana başarı hesabına katılmaz.

[Kurallardaki](bag.py) sınırlı fiil, kişi ve bağlam listeleri geliştirme varsayımlarıdır. Önceki kişi engeli ve yakındaki kişi işaretleri yeni öneriyi durdurur. Kişi, araç, farklı özne, yanlış dış hâl, tekrarlı kanıt ve türetimi olmayan hazır ad gibi yapay örnekler [sözleşme sınamalarında](kontrol.py) ayrı tutulur.

## Yorum

Tam uyum için arşivdeki iki sınır ve öneriler arasında kaynak anahtarı birlikte gerekir. Tek uyumlu öneri ayrıca sayılır. Aynı cümle imzası ve başlangıç konumu yinelenirse ek sayımda bir kez yer alır. Mevcut adayların korunması ile kök seçimi farklı ölçümlerdir. Bu çalışma doğal karşı örneklerde yanlış kabul oranı veya bağımsız doğruluk iddiası taşımaz. Kararlar uygulanmaz. P21, eğitim verileri ve modeller korunur.
