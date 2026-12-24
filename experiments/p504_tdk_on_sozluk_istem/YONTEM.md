# P504 · Kaynaklar, sınırlar ve ölçüm

## Yerel sözlük kanıtı

[TDK Güncel Türkçe Sözlük](https://sozluk.gov.tr/) tekil madde sorgularından önceki incelemede altı madde başı ve dokuz fiil, P504 hazırlığında sekiz madde başı ve altı fiil için gözlemlenen asgari alanlar tdk.json (yerel kayıt) içinde. Kaynak URL’leri, madde kimlikleri ve türler veya açık istem etiketlerinin anlam sıraları saklandı. Sorgu sonucu alınamayan iki madde işaretlendi. Tanım, yazar ve örnek cümle kopyalanmadı. Kayıtlar elle derlenmiş sınırlı bir kesittir. Gelişmiş filtrelerin toplu çıktısı değildir. S04 (yerel kayıt) arşivindeki 83 eski sorgu ayrıca kullanılır. Tekrar eden kanıtlar aynı çifti çoğaltmaz.

P503 iç geliştirmesinde yeni yüzeyli, karşılaştırılabilir ve kaynak yolu adaylarda bulunmayan 767 konum kullanılır. 430 konumda kök yazımı, 205 konumda istenen tür eksik. Kalan 132 konum ayrı yol incelemesidir. Karşılaştırma anahtarı Türkçe küçük harfe ve NFC’ye dönüştürülmüş kaynak madde başı ve başlangıç türüdür. Sözlük türü, türemiş sözcüğün son türüyle otomatik eşleştirilmez.

- Yalnız sorgu ve dönen madde başı aynı yazıma sahipse açık tür kanıtı sayılır. Farklı yazım, tür farkı, eşleme bulunmaması, sorgu sonucu olmaması ve sorgulanmamış olma ayrı tutulur. Büyük harf özel ad için tek başına yeterli değildir. İsim ve özel isim ayrıdır.
- 423 madde başı, 431 madde ve tür çifti, 48 belge vardır. Sıralamada önce özel ad dışı kayıtlar, sonra çok belgeli ve çok konumlu kayıtlar gelir. “Tür destekli” yalnız bu taslakta inceleme önceliğidir. Örneğin “bankacı” ile “banka + cı” arasında temsil kararı verilmez.
- Örnekler geçmiş geliştirme sonuçları görülerek seçildi. Aynı adresler bağımsız değerlendirme için kullanılamaz. Kapsam tüm TDK maddelerine genellenemez. Çevrim dışı envanterde bulunmayan sorgunun sonucu bilinmiyor.

## Fiil istemleri

[Bağlam yordamı](bag.py) P21’in mevcut yollarını inceler. Tekil madde sorgusunda açıkça gözlemlenen “-e”, “-i”, “-de”, “-den”, “-le” işaretleri sırasıyla CASE_DAT, CASE_ACC, CASE_LOC, CASE_ABL ve CASE_INS ile ilişkilendirilir. Nesnesizlik ayrıca kaydedilir. Etiketin yazılmadığı anlamları önceki anlamdan doldurmuyoruz. Anlam sırası korunur. Fiil anlamı seçilmez.

P501’de arama tamlığı ve sınırlar açısından uygun iki bitişik konum arasında, yalnız aynı grupta ve yatay boşlukla ayrılmışsa inceleme yapılır. 78 kontrol her iki tarafta da devre dışıdır. 55 P416 dışlamasının yanında altı açık bağ, yedi rakip ve on çoklu konum vardır. P435’te örtüşme nedeniyle dışlanan cümleler yalnız “dışlanan” satırında gösterilir.

Sağda 15 kökten biri için VERB başlangıç ve sonuç türü, TAM ve AGR olayları gerekir. Emir, çatı değişimi, türetme ve fiilimsi yolları doğrudan fiil dayanağı sayılmaz. Bu nedenle örneğin “bulun-” ile “bul + edilgen” otomatik olarak birleşmez. Solda ad, özel ad veya zamirle sonuçlanan yolların en dış hâli dikkate alınır.

| Koşul | Dayanak |
|---|---|
| Geniş | Sağdaki olası fiil köklerinden herhangi birinin açıkça işaretli bir anlamı sol hâli destekler. |
| Ortak | Sağdaki bütün adaylar aynı çekimli fiil kökünü verir. Açıkça işaretlenen anlamların kesişiminde bulunan hâller kullanılır. Bir nesnesiz etiketi varsa bu kol erteler. |

Örneğin “istemek” fiilinde bir anlamda belirtme, diğerinde belirtme ve ayrılma bulunur. Geniş kol ikisini, ortak kol belirtmeyi destekleyebilir. “Yarışmak” için nesnesizlik ve birliktelik aynı anlamda görülür. Ortak kolun ertelemesi bir dil bilgisi yasağı sayılmaz. Her iki koşulda da uygun yol yoksa öneri verilmez. Bu ölçüm cümle çözümlemesi veya bütün fiilleri kapsayan bir istem sözlüğü oluşturmaz.

## Ölçüm ve kayıt

[Tarama](izler.py) yalnız ham yazım, uygunluk ve aday yollarından destek indislerini kaydeder. P435 ve P503 tercihleri [ölçümde](olcum.py), iz dosyasının özeti kaydedildikten sonra okunur. P435 ile adres, yazım, belge ve imza eşleştirilir. Aynı komşu çifti her koşulda bir kez sayılır. Fiil başına olası kullanım sayıları örtüşebilir.

- Bir alt küme desteklenmişse “active”, bazı adaylar dışarıda kalıyorsa “discriminating” sayılır. Karşılaştırma varsayımsaldır. Gerçek aday listesi değişmez.
- “hit” sol kaynak yolunun destekte olmasını, “joint” her iki kaynak yoluyla uyumlu aynı fiil kökünün sol hâli desteklemesini gösterir. İki uç uyumu gerçek bir sözdizimsel bağı kanıtlamaz. “sağ_doğrulandı” yalnız ölçümdeki alt gruptur.
- “belirtme_iyelik” sol adaylarda hem dış belirtme hem de dış hâlsiz iyelik bulunan konumlardır. “iç_yeni” soldaki yazımı P503’te yeni olan alt gruptur. Bu satırlar genel toplama tekrar eklenmez.
- Zorunlu seçimin olası etkisi yalnız eski iç seçimi kayıtlı, kaynak yolu erişilebilir, solda birden fazla yol ve tam bir destekli aday bulunan konumlarda hesaplanır. Eski hatadan doğruya geçiş düzeltme, doğrudan yanlışa geçiş bozulmadır. Kaynak yolunun adaylarda olmaması bu hesaba girmez.
- Geliştirme verisindeki olası etkiler model kazanımı sayılmaz. A2 kabulü, A3 puanı ve üretim gecikmesi ölçülmez. Aday veya sözlük değişikliği ayrı sürüm kararı gerektirir.
