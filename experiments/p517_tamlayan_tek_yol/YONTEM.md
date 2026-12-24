# P517 · Aynı adayda kök, tür ve ilgi

## Kararın gördüğü bilgi

P516’daki 19.252 izin tamamında aynı işlev kullanılır. P508’in aday önbelleği, P514’ün özgün kişi çiftleri, P15 TRAIN’in ham sözcükleri ve P516’nın ham işareti ile dayanak anahtarları kullanılır. Cümle sırası, komşu adayları ve daha önce dışarıda tutulan 807 adres doğrulanır.

Varsayılan tamlayan adayı hemen soldaki sözcüktür. Uzaktaki “senin” için P516’nın ara sözcük sayısı kullanılır. O durumda ilgi denetimi zamirin özgün konumunda yapılır. Aradaki sıfatı, adı veya ortak sahip olabilecek bir ögeyi zamir yerine geçirmekten kaçınılır. Zamirin ilgi hâlinde olması tek başına bağın hedefini belirlemez.

İzler yazılıp dosya özetleri kaydedildikten sonra P435’teki sol kaynak çözümü ve P514’teki sağ kaynak çözümü okunur. Adres grubu, etiket ve eski seçici kararı kuralın girdisi değildir. İncelenen örnekler tasarım sırasında bilindiği için sonuç iç geliştirme verisiyle sınırlıdır.

## Yol denetimi

- Her özgün anahtar kökü, başlangıç türünü, sıralı olayları, ara çıktıları ve son türüyle korunur. İlgi taşıyan yolun son olayı `CASE_GEN`, son türü ad, özel ad veya zamir olmalıdır. Daha sonra başka ek gelen iç ilgi yeterli değildir.
- Tamlayanın tek özgün yolu varsa ya da bütün yollar yalnızca dış ilgiden hemen önceki tek iyelik olayının kişi veya sayı değerinde ayrılıyorsa yapısal destek vardır. İkinci durumda her özgün anahtar ayrı saklanır. İç iyelik değeri seçilmez. İyeliğin bulunması ile hiç bulunmaması aynı sayılmaz.
- Aynı yazımdaki farklı kökler, farklı türler, başka türetme ve çekim zincirleri ile ilgi taşımayan rakipler erteleme nedenidir. `reason` ilk ayrımı, `same_identity` ve `other_identity` ilgi dışındaki rakiplerin türünü gösterir. Yüzeyde benzerlikten yeni aday üretilmez.
- P517, P516’nın üçüncü tekil işaretini doğrulamayı dener. Bütün hedef çiftlerinin üçüncü tekil üyeleri o işaretin dayanakları içinde olmalıdır. İlgi yolunun son türü zamirse, uzak zamir bağı açıksa veya P516 işareti yoksa yeni öneri verilmez. Özel ad öbeği tek başına ilgi eki kanıtı sağlamaz.
- `signal` bu koşulları geçen işarettir. `narrow` ayrıca hedefin bütün adaylarının özgün kişi çiftlerine ait olmasını ister. Bu son koşul dar karşılaştırma içindir. `person` eski dolu öneriyi korur, eski karar boşsa `signal` değerini kullanır. Bunların hiçbiri fiziksel seçim veya eğitim etiketi olarak uygulanmaz.

## Ölçüm

P516’da ertelenen 1.059 uygun konumun 1.055’i üçüncü, dördü ikinci tekil etiketlidir. Önceki ham işaretler 1.051 uyum ve sekiz ters yön vermişti. P517 yalnız üçüncü tekil yönünü açabildiğinden verdiği her yeni öneri aynı adresteki sabit üçüncü tekille örtüşür. Asıl soru, kuralın hangi konumları elediği, dört ikinci tekili yanlış yönlendirip yönlendirmediği ve kaç uygun konumu ertelediğidir. Hiç öneri vermeyen yöntem için başarı iddiası kurulmaz.

Ana grup, örtüşmeleri çıkarılmış 995 konum ve sekiz eski ters işaret aynı yöntemlerle karşılaştırılır. Alt gruplar toplanmaz. Her yöntem için aynı öneri adreslerinde sabit üçüncü tekil, sağdaki kişi uyumu, soldaki tam yol desteği ve ikisinin birlikte sağlandığı sayı verilir. “Sol tam yol”, kaynak anahtarının ilgi taşıyan özgün yollar arasında birebir bulunmasıdır. Bu karşılaştırma tek bir tamlayanı seçmiş olmayı ya da doğru sözdizimsel bağı garanti etmez. Kök ve tür tutmasına rağmen çekim farklıysa bu ayrıca belirtilir. P435’teki eksikler, etiket ve sınır sorunları da ayrı kalır.

16.869 kaynak çifti içindeki önceki 1.786 uyumun adresi ve kişisi, 1.805 kayıtlı doğru seçimin anahtarı denetlenir. Ana kümedeki 106 ve dış kümedeki 16 eski doğru seçim ayrıca sayılır. 169 dış konuma düşen öneriler ana kişi başarımına girmez.

Ajan taslağıdır. P21, adaylar, sözlük, eski sonuçlar ve kaynak etiketleri korunur. Ağ, model puanlama, eğitim, kalibrasyon, DEV ve kapalı TEST kullanımı yoktur.
