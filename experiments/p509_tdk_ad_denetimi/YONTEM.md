# P509 · Kaynak ve ölçüm yöntemi

## Örneklem

P508 ad dökümündeki (yerel kayıt) 318 önerinin tamamı sorgu listesine birer kez girer. Liste yalnız madde yazımına göre sıralanır. Başarı beklenen maddelere öncelik verilmez. 807 adres, 201 belge ve 538 yazım P508’in ana grubunda daha önce kullanılan konumlardır. P507 dışlamaları ve P508 tekrar ayıklaması korunur. S04 ve 423 sorguluk önceki yerel kesitle sözcük çakışması yoktur.

P508’in kapatılmış izlerinden 2.377 özgün aday anahtarı ile uygun 1.363 fiziksel iz okunur. Kimlikler [P507 ek çiftleriyle](../p507_lik_yumusamasi/bag.py) doğrulanır. P508’de fiziksel koşulları geçen sınıra kadar olan olaylar ayrılır, ad türü, kalan çekim olayları ve son tür saklanır. [P508’in biçim ve karşılaştırma işlevleri](../p508_train_lik_aktarimi/bag.py) kullanılır. Bu kesitte önceki kanıtla açılmış görünüm yoktur.

## TDK ve karar

[P505 aktarımını](../p505_tdk_toplu_denetim/sorgu.py) ve [GTS yanıt ayrıştırıcısını](../p505_tdk_toplu_denetim/tdk.py) kullanırız. HTTPS ile tek bağlantı ve istekler arasında iki saniye bekleme uygulanır. Yönlendirme, koşu içinde otomatik yeniden deneme veya eşzamanlı sorgu yoktur. Bağlantı, erişim, hız sınırı veya yanıt biçimindeki ilk hatada kalan sorgular beklemeye alınır. Kayıtlı yanıtlar aynı hazırlık kimliği ve özetle korunur. Erişim engeli sürerken sorgu yinelenmez.

Yanıttan madde başı, kimlik, tür işaretleri, özel ad alanı ve istek bilgileri ile yanıt özeti saklanır. Tanım ve örnek kaydedilmez. Açık sonuçsuz yanıt, bekleyen sorgu, yazım farkı, tür eşlemesi bulunmaması, farklı tür ve özel ad incelemesi ayrı sayılır. Karşılaştırmada Türkçe küçük harf ve NFC kullanılır. Aksanlar korunur.

Aynı yazımda açık “isim” etiketi gerekir. Aynı yazımdaki maddelerden birinde özel ad işareti 1 veya “özel isim” etiketi varsa görünüm ertelenir. Eksik özel ad alanı soru işaretiyle saklanır. Bu alan tek başına engel oluşturmaz. Farklı yazımın etiketi aktarılmaz. Çok anlamlı bir maddeye ait tür desteği bağlamdaki anlamı seçmez.

## Karşılaştırma

Tüm yanıtlar ile bekleyen adlar önce `tdk.json` içinde sabitlenir. Kaynak hedeflere ve eski önerilere bakmadan her yazımın kullanılabilen ek görünümleri çıkarılır. Ardından konumlar açılır. Kısmi sonuçta yanıt bekleyen madde ve konumlar destek veya hata sayılmaz.

- 90 hedefte P508’in sözlüksüz biçim karşılaştırması kaynakla örtüşmüştü. 17 adın kaçının TDK kanıtı aldığı, kaç konumda yalnız hedef, kaçında hedef ve rakip çıktığı ölçülür. İnceleme geçmişinin dışındaki sekiz adın 17 konumu ayrıca sayılır.
- 717 kontrolde 301 farklı ad önerisi vardır. Hedef yolu mevcut olanlar ve olmayanlar ayrılır. Bir görünüm hedefle uyuşmuyorsa ve özgün adaylarda yoksa yeni rakiptir. Aynı anahtarı veren çoklu fiziksel izler bir kez sayılır.
- 69 doğru öneride özgün yolun korunması doğrulanır. Herhangi bir kaynaktan ve doğrudan eski seçimden gelen yeni rakipler ayrı tutulur. Eski seçimin kendi görünümleri hedefi taşımıyorsa zorunlu değiştirme riski kaydedilir. Bu risk daha önce bulunan alternatifleri de içerebilir. Hiç görünüm açılmadığında zorunlu değiştirme sayılmaz.
- Adlar farklı konumlarda tekrarlanabilir. Alt kümeler ana gruba geri eklenmez. Yalnız önceden uyumlu örneklerdeki başarı oranından tüm TRAIN veya yeni sözcükler için doğruluk çıkarılmaz.

Kısmi koşu `receipt.partial.json`, tamamlanan koşu `receipt.json` ile denetlenir. Ek görünümler A1 adayı veya eğitim etiketi olarak eklenmez. A3 yeniden puanlanmaz. A2 kararı ölçülmez.
