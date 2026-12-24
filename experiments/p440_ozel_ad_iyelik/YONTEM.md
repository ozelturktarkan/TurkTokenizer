# P440 · Özel adlarda iyelik uyumunun sınanması

[P439 incelemesi](../p439_iyelik_kisi/KOSU-INCELEMESI.md) · [Kişi koşulu](ozel.py) · Yeni öbekler (yerel kayıt) · Beklentiler (yerel kayıt)

## Önceki kayıtlardaki beş bağ

Tablo P439’dan okundu. P440’ın etkisi ancak yeni koşu tamamlanınca ölçülebilir. P439’da K04.2 öncesinde bu beş bağda yedi farklı aday çiftinin sağ ucu özel ad türündeydi. Bazı bağlarda ayrıca ortak ad yolları vardı.

| Kaynak konumları | Kısa bağlam | P439’daki bulgu | P440’ta denetlenecek nokta |
|---|---|---|---|
| 1.2.401/8 → 9 | benim Zina’m gibi güzel | Kaynakta ilgi hâlli zamir ve birinci tekil iyelikli özel ad var. K04.2’den sonra çift kalmadı. | Aynı çiftin korunması |
| 3.8.27/4 → 5 | Turizmin BM’si olabiliriz | Baş kısaltma, üçüncü tekil iyelikli özel ad. Kaynakla aynı tek çift var. | Mevcut üçüncü kişinin korunması |
| 3.274.1/1 → 3 | Ali’nin güzel Nadya’sı | Arada sıfat var. Baş tek adaylı, sol uçta iki farklı yol var. | İki yolun ve kaynak çiftinin korunması |
| 3.109.41/7 → 8 | dönemin Cumhurbaşkanı Süleyman Demirel | Ortak ad ve özel ad rakip. Kaynak ortak ad. | Baş harfe göre özel ad dayatılmaması |
| 2.1.3042/4 → 5 | kişinin Soyadı hücresi | Kaynak kökü “soyad”, kayıtlı adayların kökü “soyadı”. Uyumlu görünen dört çift var. | Aday eksikliğinin seçici kaybına veya kazanıma yazılmaması |

“Ali’nin güzel Nadya’sı” aynı cümlede yeniden geçiyor. İzlenen bağ ilk kullanım. Arşivde etkin K04.2 bağlarına ait adresler korunur. Yazımdaki kesmeler kaynakta olduğu gibi saklanır.

## Tek değişiklik

P439’da `NOUN` ile sınırlı ek izin, aynı kişi ve sayı koşulları sağlandığında `PROPN` yolları için de sınanır. P439’dan geçen her aday çifti korunur. Yeni bir çifti eklemek için aşağıdaki koşullar birlikte aranır.

1. Önceki bağlantı kararı açık ve K04.2 etkin olmalı. Bağ engelleri veya ertelemeler kaldırılmaz. Önceki dış hâl yokluğu işareti korunur.
2. İki yol, kişi kısıtından önce aynı uyumlu çiftte bulunmalı. Ayrı adayların özellikleri birleştirilmez.
3. Tamlayan doğrudan ilgi çekimli `PRON` olmalı. Birinci ve ikinci kişi tekil veya çoğul uyumu P418’in kişi eşlemesinden gelir.
4. Başın kök ve son türü `PROPN` olmalı. Olay dizisinde uyumlu iyelik veya ad çoğulu ardından uyumlu iyelik bulunmalı. Üçüncü kişi, türetim, hâl eki, salt büyük harf veya kesme işareti yeni izin sağlamaz.

Kural metin, sözcük listesi, örnek kimliği veya kaynak etiketi almaz. P21’e yeni aday eklenmez. Koşullu bir çiftin varlığı doğru bağlantı veya otomatik seçim garantisi vermez.

## Kayıtlar ve karşılaştırma

P439 koşusunun 18.376 TRAIN bağlantısı üzerinden önceki çiftler okunur. 3.532 açık bağın 184’ünde K04.2 etkindi. Beş adres bu toplamın içindedir. Üç yazım ve 52 eski aday eksikliği kontrolü ayrı tutulur. P439’un 44 metninde 45 ilişki beklentisi bulunur. Bu kayıtlardaki bütün kenarlarda çift kümeleri karşılaştırılır. Önceki 10 geri kazanımın ve P419’daki 22 baş anahtarının korunması ayrıca denetlenir.

Yeni tasarımlar iki sözcüklü geliştirme öbekleridir. “Zina” ve “Nadya” için beş zamir ve beş çekim biçimi çaprazlanır. 10 uyumlu, 40 kasıtlı uyumsuz örnek vardır. Beş kıvrımlı kesme örneği, beş iyelik üstüne belirtme hâli örneği ve “İzmir” ile beş aktarım örneği daha bulunur. Böylece 65 öbeğin 25’i olumlu, 40’ı olumsuzdur. Doğal bağlarla veya eski kontrollerle toplanmazlar.

P21’in sağladığı konumlar ile iki ham sözcüğün sınırları karşılaştırılır. Kesme işaretinde bölünmüş birimler elle birleştirilmez. İki adayın varlığı, bağlantının durumu, K04.2’nin etkinleşmesi, kaynak çiftinin korunması ve kalan rakipler ayrı kaydedilir. Önce P418–P420 bağ kararları ve P439 çiftleri, sonra P440 farkı kaydedilir. İki kol aynı aday kümesini kullanır. Yeni öbeklerde dış hâl veya rakip okuma K04.2’yi durdurabilir. Böyle bir örnek yeni izin için olumlu kanıt sayılmaz.

İz dosyaları kapatıldıktan sonra P435 kaynak anahtarları ve tasarım beklentileri açılır. Olumsuz örnekte aynı iki adreste kalan herhangi bir çift risk olarak sayılır. Hatalı ek çiftler, adres zaten riskli olsa bile ayrıca sayılır. Kaynak yolu olmayan kayıtların sayıları ayrı gösterilir. Denetim [koşu kaydını](kosu_denetimi.py) okuyarak çiftlerin önceki küme içinde kaldığını ve eklenenlerin kesin kişi koşuluna uyduğunu karşılaştırır.

P21 kilidi, önceki deneyler ve etiketler korunur. A1, A2, A3 veya BPE eğitimi ve kalibrasyon yoktur. Kapalı TEST açılmaz. Sonuçlar geliştirme verisine ve ajan tarafından tasarlanan örneklere aittir.
