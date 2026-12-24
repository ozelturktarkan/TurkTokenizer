# P527 · Yöntem ve sayım

## Başlangıç ve kapsam

Karşılaştırma temeli P526’nın 20261222T170702129090Z koşusundaki dar öneridir. Hazırlıkta inceleme makbuzu, P526’nın 19 çıktısı, kaynak ve paket özetleri ve TSV grupları denetlenir. Başlatıcı kararlı P21 kilidini doğrular. Mevcut TRAIN, P501 gözlemleri ve P508 adaylarıyla önceki kararlar yeniden hesaplanır. Her cümlede uygun konum sırası ve P526 kayıtlarının bütün alanları karşılaştırılır.

P527 yalnız K16.2 dalında tek önerisi fiil kökünden sıfata giden ve PART_FUT içeren konumlarda devreye girer. Böylece P526’da doğru veya yanlış olduğuna bakılmaksızın 1.014 konum aynı kurallardan geçer. Kurala konum adresleri, kaynak yolları, değerlendirme listeleri veya seçicinin kararı verilmez. Kaynak karşılaştırması izler kapandıktan sonra yapılır.

| Ayrık etkin gruplar | Konum |
|---|---:|
| Daha önce değişmeyen 982 yanlış içindeki gelecek örnekleri | 530 |
| P526 dar ile eşleşen ve aynı yapıyı taşıyanlar | 475 |
| P526 dar koşulunun kaybettiği yedi çoğul baş | 7 |
| Kaynak kökü bulunmayan iki konum | 2 |
| **Toplam** | **1.014** |

## Rakip yollar

- Çekimli gelecek için fiil kökü ve PART_FUT öncesi ek zinciri korunur. İyelik işareti varsa karşılık gelen kişi, yoksa üçüncü tekil kişi aranır. Çekim yolu TAM_FUT ile ilgili kişi ekini aynı adayda taşımalıdır.
- Adlaşmada aynı fiil kökü ve aynı ek adlarıyla NOUN sonucuna ulaşan yol aranır. Üçüncü çoğul iyelikte sayı ve belirtme veya iyelik ayrışması da rakip listesine alınır. Fazladan ayrışmalar tek başına karar nedeni değildir.
- Başka kökten gelen ad ve sıfat yolları ayrıca kaydedilir. Eksiz bir sözlük adı için tam yüzey uyumu, ilgi ekli ad için sağda iyelikli baş veya destekleyen öbek aranır. P525’in aday çeşitliliği sayacı bir kullanım sıklığı ölçüsü değildir.
- Karar yalnız P21’in özgün adayları üzerinde verilir. Aynı gerekçeye birden fazla rakip uyduğunda veya kişi kısıtı seçime izin vermediğinde P526 yolu saklanır.

## Üç koşul

**dar26** P526 temelidir. **dar27** kişi uyumlu soru veya aktarım, bağımsız söylem, ilgi ve iyelik ilişkisi, içerik adı, ilgeç veya yeterli çekim çeşitliliği gibi güçlü sayılan bağlamlarla kararı değiştirir. **ek27** bunlara daha belirsiz tekil kişi, adlaşma, sağdaki yeni öbek ve eksiz ad okumalarını ekler. Bu nedenle dar değişiklikler ek koşulun içinde kalır.

İki yönde en fazla dört komşu incelenir. P502 komşuluğu ve P526 penceresi noktalama, kopuk öbek veya tanımlı bağlaçta durur. Hemen sağdaki “ise” sınır işareti olarak okunabilir. Sınır ötesine bağ kurulmaz. Zaman ve tarz başları, çoğul ad okuması ve belirleyiciyle genişleyen ad öbeği korunma kanıtı sağlar. Soru ve aktarım gibi güçlü işaretler önce değerlendirilir. Bu öncelikler araştırma varsayımıdır.

## Ölçüm

1. 530 hedefin kaynak dağılımı 312 çekimli gelecek, 183 adlaşma ve 35 başka köktür. Her alt grupta kaynak yolunun P21 adaylarında, rakip listesinde ve izinli rakipler arasında bulunması ayrı sayılır. Sonra o yolu seçen koşullar raporlanır. Rakibin olmaması ile bağlamın farklı bir öneriyi seçmesi ayrılır.
2. 14 tartışmalı çoğul başta yedi önceki kazanımın korunması ve yedi eski kaybın geri alınması ayrı ölçülür. P525’in son türü fiil sayan işareti ve P526’nın ayrıca fiil kökü isteyen işareti saklanan karşılıklarıyla karşılaştırılır. Bu 14 konum ikinci kez toplama girmez.
3. Net değişim 530 hedefteki düzeltmeler ve eski yedi kayıptan geri gelenlerin toplamından 6.602 eski doğrudaki kayıpların çıkarılmasıdır. Korumanın 475’i etkin, 6.127’si sabittir. İki etkin kök eksikliği puan dışında tutulur. Başka bir yanlış yola geçiş düzeltme sayılmaz.
4. 11.613 ana konumda 530 hedef, 6.602 koruma, yedi eski kayıp, iki etkin eksik ve 4.472 diğer konum vardır. 284.294 dış konumda değişim olmamalıdır. Önerisiz konumlar taramaya dahildir. 100 çelişki, 17 eski risk, 1.834 kişi, 41 zarf, 257 seçici konumu, dokuz kaynak örneği, sekiz eski etiket farkı, beş önceki eksik, 33 açık ve 452 diğer eski yanlış ayrıca denetlenir. Bu kontroller örtüşebilir.
5. 21 çıktının özetleri makbuza yazılır. Denetim kayıtlı izleri, rakip yolları, grupları ve sayaçları yeni karar üretmeden doğrular. Gerçek koruma kayıpları raporda gösterilir. Veri veya kapsam tutarsızlığında koşu durur.

Sonuçlar daha önce incelenmiş TRAIN üzerindeki kaynak uyumunu gösterir. Bağımsız doğruluk, üretime aktarım veya etiket düzeltmesi iddiası yoktur. Eğitim, kalibrasyon, DEV ve kapalı TEST kullanımı yoktur.
