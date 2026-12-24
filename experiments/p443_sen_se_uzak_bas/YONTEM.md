# P443 · “Senin” hangi sözcüğe bağlanıyor?

[P442 incelemesi](../p442_iyelik_hal_obek/KOSU-INCELEMESI.md) · [P441 incelemesi](../p441_ad_zamir_ayrimi/KOSU-INCELEMESI.md) · Girdiler (yerel kayıt) · Ayrı beklentiler (yerel kayıt) · [Baş araması](bas.py)

P441’de “senin” yazımının iki ad yolu vardı. “Se” adının ilgi biçimi ve ikinci tekil iyelikten sonra ilgi eki almış biçimi üçüncü kişi iyelikli bir başla eşleşebiliyor. Aynı yazımın “sen” zamiri ise ikinci tekil iyelik gerektiriyor. Bu inceleme, daha uzakta zamirle uyumlu bir baş olup olmadığını araştırır. Ad yolları kayıtta kalır.

## Üç doğal örneğe ilişkin taslaklar

| Kod | Arşivde etkin baş | İncelenecek olasılık |
|---|---|---|
| N1 | Senin → kendisini | “Senin kendisini çizdiğin portre” içinde “kendisini” nesne, “çizdiğin” ikinci kişili sıfat-fiil olabilir. P424’te bu uzak bağ engellenmişti. “Portre” sağdaki ad tanığıdır. P435 “çizdiğin” için son türü ad olan bir yol kaydetmiş. |
| N2 | Senin → beni | “Senin şu muhteşem kız beni heyecanlandırabilir” içinde “beni”nin belirtmeli zamir yolu var. Açık ikinci kişi iyelikli bir baş beklenmiyor. “Kız” ile olası eksiz ilişki bu sınamanın dışında. |
| N3 | senin → kendi | “Senin kendi iç niyetin önemli” içinde “kendi” pekiştirme işlevi taşıyabilir. “İç” için emir, ad ve sıfat yarışıyor. P424’te engellenmiş “niyetin” sözcüğündeki ikinci kişi iyeliği sınanacak. P435 aynı yazıma ilgi hâli vermiş. |

Beklentiler ajan taslağıdır. N3’te “niyetin” konumuna varmak, ikinci tekil iyelik yoluna varmak ve P435 kaynağıyla uyuşmak üç ayrı bulgudur. N1’de aynı konumda birden çok kanonik yol bulunabilir. N2’de baş bulunmaması, cümlenin bütününün çözüldüğü anlamına gelmez.

## Tasarımlar ve olumlu kontroller

G07 “Senin suç duyurusu”, T08 “Senin Zina’sı” ve T33 “Senin Nadya’sı” örneklerinin önceki yazım ve adayları korunur. Bu üç tasarımda zamir için uygun bir ikinci kişi başı beklenmez. P441’de üç doğal ve üç tasarlanmış örneğin her birinde iki etkin ad çifti bulunuyordu. G07 ve G33’ün son noktası eski sözcük listesinde yoktur. Tam metin karşılaştırma kaydındadır.

P442’nin bitişik beş kaynak çifti “benim elimi”, “senin ismini”, “senin ışığını”, “senin başına” ve “senin yaşında” olarak korunur. Son örnekte kaynak yolu yanında adlaşmış sıfat yolu da izlenir. P441’deki bütün çiftlerin eşitliği ayrıca ölçülür.

| Kod | Olumlu tasarım | Sınanan özellik |
|---|---|---|
| G33 | Senin evini gördüm. | Bitişik kontrol |
| A1 | Senin yeni evini gördüm. | Arada sıfat ve rakip ad okumaları |
| A2 | Senin ev adresini gördüm. | Yalın iç ad |
| A3 | Senin kendi evini gördüm. | Pekiştirme olasılığı |
| A4 | Senin kendi iç sesini dinledim. | Pekiştirme ve emirle yarışan sıfat |
| A5 | Senin beni çizdiğin portre | Arada belirtmeli zamir, sağda yalın ad |

Tablodaki A1–A5 yerel örnek kodlarıdır. Eğitim aşamalarını göstermez. Yeni örneklerin beklenen kök ve ek dizileri çalıştırma öncesinde sabitlenir. Bu beklentilerin P21’de bulunup bulunmadığı ayrıca sayılır. Bulunmayan yol seçim hatası sayılmaz.

## Ortak algoritma

İlk geçiş yalnız sıralı aday kümelerini alır. Örnek kimliği, beklenen baş, eski çifti oluşturan anahtarlar, kaynak etiketleri ve ham yazım listesi karar fonksiyonuna verilmez. Arama, incelenecek tamlayanın konumundan başlar. Tamlayanı cümlede kendiliğinden bulma başarısı ölçülmez. Arşivde yalnız kesintisiz ve kullanılabilir fiziksel sözcükler alınır. P417’nin üç yazım ve 52 eksik aday kontrolü geçilmez. Yeni metinlerde P21’in sözcük sınırları denetlenir. P11 TRAIN önbelleğine P21 fark kayıtları uygulanır. Önceki tasarımların kendi adayları saklıdır.

Solda doğrudan ilgi hâlli tek bir kişi olasılığı aranır. Her uzaklıktaki başın iyeliği aynı kanonik yolun son katmanında olmalı. Üçüncü kişiyle eşleşen ad rakipleri ayrı izlenir. Dört koşul birikimlidir.

1. **Bitişik ad.** Fiilimsi içermeyen ad veya özel ad, tamlayanın hemen ardından gelir.
2. **Niteleyici veya iç ad.** Her ara sözcükte yalın sıfat, belirleyici, sayı veya ad olasılığı aranır. Çekimli fiil, emir, bağlaç, ilgeç ve ünlem olasılığı bu geçişi durdurur. Bir niteleyici yolu yeterli olduğu için “yeni”nin diğer yolları iz dosyasında korunur.
3. **Pekiştirme olasılığı.** İlk ara sözcükte aynı zamir kökünün yalın ve üçüncü tekil iyelikli yolları birlikte aranır. Sonraki her ara sözcükte niteleyici olasılığı gerekir. Bu koşulda yalnız ikinci tekil emir okumasıyla yarışan niteleyici geçilebilir. Diğer çekimli fiiller ve sınır işaretleri engel olarak kalır.
4. **Nesne ve sıfat-fiil.** Tamlayan ile kişi uyumlu sıfat-fiil arasında tek bir belirtmeli zamir olasılığı, hemen sağda da yalın ad aranır. -DIK veya -AcAk ve kişi ekini taşıyan ad, adlaşmış sıfat veya sıfat yolları ayrı tutulur. Bu dar koşul bütün fiilimsilere uygulanmaz.

[İkinci geçiş](olcum.py), izler kapandıktan sonra beklentileri ve P435 kaynaklarını açar. Tek bir uyumlu baş konumu bulunduğunda eski iki ad çifti için bekletme önerisi sayılır. Aynı konumdaki farklı çözümlemeler korunur. Baş bulunmadığında veya birden çok baş yarıştığında eski ad rakipleri etkin sayılır. Böylece yalnızca karar vermeyerek elde edilecek bir düşüş kazanım sayılmaz. Fazladan baş, beklenen yolun yokluğu ve uyumsuz kaynak kaydı ayrı raporlanır.

Bu küçük grup P441 sonuçlarından ve tasarlanmış örneklerden seçildi. Bağımsız değerlendirme sağlamaz. Gerçekte “se” adının doğru olduğu bağlamlarda yanlış erteleme riski bu örneklerle ölçülemez. P424’ün kapalı bağlantıları açılmaz. P21, etiketler ve üretim kararları değişmez. Eğitim, kalibrasyon ve kapalı TEST kullanılmaz.
