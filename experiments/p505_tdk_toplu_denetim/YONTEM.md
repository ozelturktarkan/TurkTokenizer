# P505 · Kaynak ve ölçüm yöntemi

## Örneklem

[P504](../p504_tdk_on_sozluk_istem/SONUC.md) çıktısındaki 635 konumdan 18’i iki isim maddesi, 10’u Melami sıfat kontrolü, 573’ü önceki yerel kayıtlarda sorgusu olmayan çiftlerdir. Diğer 34 konum ayrı kalır. Önceki 132 yol kontrolü ve dışarıda tutulan 78 adres bu 635 konuma eklenmez. Aynı madde birden fazla türle aranabildiği için 416 çift 409 sorguya iner. Çiftlerin 88’i kaynakta özel ad olup 149 konum içerir.

## İki isim ve bağlamları

[Mevlevihane](https://sozluk.gov.tr/gts?ara=mevlevihane) ve [Melami](https://sozluk.gov.tr/gts?ara=melami) için 21 Aralık 2026’da gözlenen madde kimlikleri, isim etiketi ve `ozel_mi` alanı inceleme dosyasında (yerel kayıt) kayıtlı. Kimlikler ve türler P504 ile karşılaştırılır. İki maddenin baş harfi büyük, alan değerleri sırasıyla 0 ve 1. Alanı P21 PROPN ile otomatik özdeşleştirmiyoruz. “Onlar da Melamiydi” için ek fiil çözümü ile mensubiyet bildiren kökün türü ayrı sorular.

P21 aday sağlayıcısı ham yazımı, Türkçe küçük harfi, ilk harfi büyük biçimi, tümü büyük biçimi ve sınırlı çekimlerde kökten sonraki yapay kesmeyi ayrı ayrı okur. Aynı yüzey bir kez hesaplanır. Etiketli denemelerin bir kısmı aynı yazımı verir. Kesme denemesi yazım düzeltmesi önermez. Önceki yolların yeniden görünürlüğü ham aday anahtarlarında ölçülür. Bu karşılaştırma seçici, kodlayıcı veya kabul kapısı kullanmaz. Araması tamamlanmamış biçimler ayrıca sayılır.

Sınırlı isim taslağı, iki sözlük maddesindeki e veya i ile biten değişmeyen gövdelerde yalın biçim, -ler, -de, -ye, -si, -yi, -leri ve -ydi olasılıklarını karşılaştırır. -leri için çoğul + iyelik, çoğul + belirtme ve çoğul kişi iyeliği seçenekleri açık tutulur. “Mevlevihaneleri keşfedebilirler” için nesne okumasını ayrıca incele. Eşleşme tüm kök, tür, olay dizisi ve son türü gerektirir. Taslaktaki eşleşme P21 adayı üretmez. Sıfat kontrolleri ve aksanlı yazımlar olduğu gibi kalır.

Örnek seçimi ve kapsam daha önce okunmuş kaynaklara dayanır. Ajan bağlam yorumları ölçümde eklenir. P21 adaylarını ve taslak yolları çıkaran kod hedef anahtarını kullanmaz. İki kökün her biri yalnız bir belgede geçtiği için sonuçlar betimleyicidir. Başka belgelerdeki başarıya veya bağımsız değerlendirmeye genellenemez.

## Toplu denetim

1. P436 ile aynı P21 sözlük girdilerini ve bağlı gövdeleri oku. 416 çiftte kök eksikliği ile aynı kökte başka tür bulunmasını P504 ile karşılaştır. Uyuşmazlıkta dur.
2. Yalnız çevrim içi seçimde, [TDK](https://sozluk.gov.tr/) tekil madde sorgularını önceki tablonun sırasıyla ve tek bağlantıyla yap. Biçim NFC ve Türkçeye özgü küçük harf ile karşılaştırılır. Aksanlar korunur. Yönlendirme, otomatik tekrar ve eşzamanlı istek yok. İlk bağlantı, erişim, hız sınırı veya yanıt biçimi hatasında ağ taraması durur. Yalnız açık “Sonuç bulunamadı” yanıtı sonuçsuz sayılır. Erişim engeli sürerken tekrar deneme.
3. Kimlik, madde başı, etiketler, özel ad alanı, zaman, bağlantı ve yanıt özeti saklanır. Her yanıt atomik olarak kaydedilir. Sözcük anlamı seçilmez. Tam yazıma ait açık türlerden herhangi biri kaynaktaki türü destekliyorsa çift destekli sayılır. `ozel_mi` ayrıca raporlanır. Özel ad işareti varsa tür desteği tek başına öneriye dönüşmez. Eşleme bulunmayan türler ayrı kalır.
4. Yerel ve TDK sayımlarını hem çift hem konum düzeyinde doğrula. `PARTIAL` aşamasında `receipt.partial.json` o anki raporu doğrular. Yeni bir denemede ara rapor güncellenir. `COMPLETE` sonrasında `receipt.json` ve `LATEST_COMPLETE.txt` geçerlidir. Tekrar başlatma tamamlanmış sorguları yenilemez.

Bu paket çevrim içi sözlüğe çalışma zamanı bağımlılığı eklemez. Sözlük, kök, ek, 345.127 kimlik, A1 sözleşmesi, A2 ve A3, kaynak etiketleri ve üretim değişmez. Eğitim, kalibrasyon ve kapalı TEST kullanımı yok.
