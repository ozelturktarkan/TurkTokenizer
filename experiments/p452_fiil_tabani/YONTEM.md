# P452 · “Tanımla + ma” ile “tanım + la + ma” nasıl ayrılabilir?

“Tanımlama becerisi” içinde iyelikli baş, “bir tanımlama yapıyor” içinde destek fiili eylem adı okumasını destekler. Bu bağ her iki kök yoluyla da kurulabilir. P452 iki soruyu ayırır. Aynı dış ekin önünde gerçekten iki fiziksel yol var mı? Aynı fiil tabanının başka çekimlerinde yalnız bir yolu destekleyen kanıt var mı?

## Sabit kapsam

[P451](../p451_eylem_adi_emir/KOSU-INCELEMESI.md) ortak koşulunun 33 TRAIN kaydındaki 53 iz alınır. Girdi sözcüğü, bağlantı, dayanak, arama bütünlüğü ve mevcut adaylar saklanır. Hedef karşılıkları ayrı dosyadadır. P451’in K08.1, K08.2 veya destek fiilli nesne bağlantısı, aynı role ait dayanak ve tam arama gereklidir. İşlem adıyla desteklenen yollar karşılaştırılır. Korunan bütün yollar ayrıca saklanır.

| Girdi | Konum | Ayrı tutulacak husus |
|---|---:|---|
| tanımlama / Tanımlama | 6 | P405 ve P415’teki ajan tercihi ile eski emir etiketi ayrı. Büyük harfli özel ad ve nesne bağındaki diğer okumalar korunur. |
| sınama | 2 | Aynı cümlenin 2 ve 20 numaralı konumları. Tek dal kontrolü. |
| engelleme | 1 | İkinci kökte aynı ayrım. Kaynakla karşılaştırılır. |
| koruma | 1 | Kaynaktaki yalın ad P21’de eksik. Seçici hesabının dışında kalır. |

Kalan 43 izin 26’sı K08.3, biri K08.4, 16’sı ertelenmiş. “Sıkmayın” ve “kavramayın” bu 43 izdeki iki ayrı koruma kontrolüdür. Üç eski yazım önerisi ve 52 aday eksikliği P416 adresleriyle ayrı kalır. Tasarım sınamaları hedef sayısına eklenmez.

## İki yol

- **K19.2** ad kökünden MAKE ile fiil, ardından VN_MA ile eylem adı. “tanım + la + ma” ve “engel + le + me” bu yapıya örnektir.
- **K19.3** fiil kökünden doğrudan VN_MA ile eylem adı. “tanımla + ma” ve “engelle + me” bu yapıya örnektir.

P416’ya her hipotez kendi işaretleriyle ayrı sorulur. Bu sorgu koşullu biçim uyumunu ölçer. Aynı adaydan iki farklı kök türünü birden karşılaması istenmez. Kök kimliği, yapım eki, fiziksel parçalar ve ek kayıtları P21 önbelleğinden okunur. Parçalar tam yazımı üretmelidir. Çift oluşturmak için VN_MA öncesindeki yüzey ve VN_MA’dan başlayarak bütün dış ek kayıtları, türleri ve yüzeyleri eşleşmelidir. PROPN yolu K19.2 sayılmaz.

## Aile kanıtı

1. Kökler P451’in desteklediği yollardan alınır. Sabit P21 önbelleğinde aynı fiil kökü veya aynı ad köküyle başlayan adaylar aranır. Addan fiil yolunda ilk MAKE ayrıldıktan sonra kalan ek dizisi ve son tür karşılaştırılır. VN_MA taşıyan bütün adaylar aile kanıtı dışında kalır.
2. P435’te yalnız `ranker_fit` grubunun uygun, eksiksiz ve tam hizalı sözcükleri kullanılır. Hedef konumlar, on konumun tüm yazımları (Türkçe harf dönüşümüyle), P416 kontrol adresleri, hedefle aynı belge ve aynı cümle imzası dışarıda kalır. Eksik önbellek kayıtları tanık olamaz.
3. **Etiketsiz aday kanıtında** tam aday kümesindeki bütün yollar aynı dala ve aynı ek dizisine gitmelidir. Başka okuma varsa oy verilmez. İki kökün ortak ek dizisiyle ürettiği yazımlar ayrıca sayılır. Bağımsız yalın veya yalnız çekim almış ad, ad kökünün varlığına tanıktır. Tek başına türetimi kanıtlamaz.
4. **Kaynak geleneği** ancak aday izleri kapandıktan sonra hesaplanır. Aynı tanık havuzundaki başka TRAIN konumlarının kayıtlı anahtarı adaylar arasında varsa o yol sayılır. Bu ölçüm etiketli tanıdır. Etiketsiz ölçümü değiştirmez. Hedefin kaynak etiketi ve ajan tercihi iki ölçümün de dışında kalır.
5. İki ölçüm için önceden belirlenen temkinli koşul her iki dalda tek birer karşılaştırılabilir yol bulunmasıdır. Bir yönü en az iki farklı yazım, iki belge, iki cümle imzası ve iki ek dizisi desteklemelidir. Karşı yönde tek tanık bile varsa tercih ertelenir. K19.2 için aynı ölçümde bağımsız bir ad kullanımı da aranır. Bu sayılar deney tasarımı tercihidir. İstatistiksel güven sınırı değildir.

## Sonucun sınırları

Etiketsiz ve etiketli eğilimler ayrı gösterilir. Çelişki, az tanık, ortak çekim, eksik yol veya tek dal kesin kök kararı vermez. Önceki altı ajan tercihi ve üç kaynak kaydı ayrı gruplardır. Çiftlerde her zaman K19.2 ve her zaman K19.3 seçimi iki basit karşılaştırmadır. Erteleme ve farklı tercihler açıkça sayılır. Altı tanımlama aynı aileden geldiği ve tanıklar örtüşebildiği için bağımsız genelleme başarısı çıkarılamaz. Anlam devamlılığı ayrıca incelenmelidir.

Çalışma P21’i, kayıtlı yolları, etiketleri, sözlüğü ve 345.127 kimliği değiştirmez. Eğitim, eşik ayarı ve kapalı TEST yoktur.
