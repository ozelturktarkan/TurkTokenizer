# P424 · Sayım yöntemi

[P423 incelemesi](../p423_obek_siniri_kisi/KOSU-INCELEMESI.md) · [Tarama](tarama.py) · [Sayım](sayim.py) · [Sınamalar](kontrol.py)

## Verinin sınırı

Ana TRAIN için makbuzlu P15 arşivindeki her satır bir kez sözcük çözümlemesine girer. Karar kodu yalnız ham sözcükleri ve mevcut P21 adaylarını kullanır. Belge ve cümle kimlikleri kayıt, dışlama ve sayım içindir. Kaynak etiketleri, düzeltilmiş altın okumalar, kart başlıkları ve önceki kararlar seçime girmez. P11’in 66.417 aday satırı temel alınır. 6.061 satırlık P21 fark dosyasında aynı TRAIN yazımı varsa eski satırın tamamı değiştirilir. Yeni yazım türetilmez. Önceki P418 önbelleğiyle kesişen kayıtların aday kümeleri doğrulanır.

P21 source_view, arşiv sözcüklerini birer boşlukla birleştirir. Kaynakta kaybolmuş satır düzeni geri getirilemez. Tam aralığı eşleşen, kabul edilen birim türündeki sözcükler kullanılabilir. Aday yokluğu, eksik arama, önbellekte bulunmama, hizalanamama ve morfoloji dışı birimler ayrı sayılır. P417’deki üç yazım önerisi ve 52 eski aday eksikliği adresle dışlanır. TRAIN’de karşılaşılan ve bulunmayan adresler ayrı kaydedilir.

## Genel bağlar

P418 tüm uyumlu çiftleri çıkarır. P419 RF ile rakip baş ve fiilimsi kapsamı incelenir. P420 TK yalnız RF varsayımlarında çalışır. Doğrudan destekli çiftler korunur. Bitişik olmayan veya başka kapsam koşulu taşıyan bağlara P422 ve P423 adına yeni bir karar atanmaz. Açık toplamı destekli ve varsayım durumlarının toplamıdır. Her cümlede birden çok çift olabilir.

## Bitişik çiftlerin izlediği aşamalar

1. Tam ve hizalı birimde sözcükle aynı yalın ad kökü ile farklı kökten üçüncü kişi iyeliğine bağlanabilen ilgi okuması aranır. İlk sayım sol konumları gösterir.
2. Hemen sonraki kaynak konumunda P420’nin kabul ettiği üçüncü kişi iyeliğiyle biten ad yolu aranır. Birden çok uyumlu aday aynı uçları çoğaltmaz.
3. Aynı adres çifti P418’de var mı, P419’da varsayım mı, P420’nin tek askı nedeni yalın ad mı diye bakılır.
4. P422 ZED’in açık tuttuğu bağlar ayrılır. ZED, sağdaki ad zincirinde paralel bir kol ve ilk ara adda yalından üçüncü kişi iyeliğine geçiş arar. İncelenemeyen yerde önceki askıyı korur.
5. P423 için paralel son adlarda aynı üçüncü tekil iyelik ve belirtme yolu, sonrasında ortak yüklem kişisi aranır. Tek bir yalın mastar geçilebilir. İlk öbek ayrı özne olarak zayıfladığında ZED’de açık bağ deneme sütununda askıya alınır. Üretime uygulanmaz.

**Erken engeller ayrıca görünür.** P418’deki eşgüdüm engeli ile P423’teki paralel nesne işareti aynı cümlede oluşabilir. Bu nedenle yerel adaylar için engel korunurken işaret ayrıca gözlenir. RF’den geçmişse P420’nin tuttuğu adaylar kullanılır, geçememişse ham yerel yollarla yalnız gözlem yapılır. Engelli bir bağ olumlu sonuç veya karar değişikliği sayılmaz. Her yerel çiftin bir ilk durma nedeni vardır. Çoklu engel tablosunda bir çift birden fazla satıra girebilir.

## Tekrarlar, geçmiş ve kökler

- Cümle kaydı kaynak kimliğine, farklı içerik P21 signature değerine göre sayılır. İmza yerleşim birimlerini dışarıda tutar, birim türü, özgün yazım ve koruma bilgisini saklar. Belgeler kaynak document alanından gelir.
- Tekil çift aynı imzadaki aynı iki yerleşim dışı birim sırasını bir kez sayar. Tek konum sayımında yalnız sol sıra kullanılır. Aynı cümledeki farklı uçlar korunur.
- Her aşamada olası ilgi kökü, rakip yalın kök ve baş kökü ayrı tutulur. Kök yazımında Türkçe küçük harf kullanılır. Bir konumda aynı kök bir kez sayılır. Kökler adaylara aittir. Kök tablosu bütün kayıtları içerir.
- Tarama yazıldıktan sonra P418’in 97 cümlesi ve P422’nin iki TRAIN kesitinin kaynak cümleleri imzayla ayrılır. Ayrıca P416 kontrol dışı kartlarındaki uç adresleri işaretlenir. Kartlarda veya bu pilotlarda yer almamak bağımsız değerlendirme anlamına gelmez.
- Eski 196 doğal bağın kimlikleri ile TK, ZED ve P423 deneme kararları karşılaştırılır. P421’deki beş kurma bağ TRAIN sayımına eklenmez. P423’te doğal bağlamı bilinen üç adres için tam cümledeki işaretler ve ilk durma noktası raporlanır.

Hiçbir bağ değişmezse ZED sonrası açık çift sayısı, paralel belirtme kapsamı, kişi bilgisinin kullanılabilirliği ve erken engeller birlikte değerlendirilmelidir. Sıfır değişim genel doğruluk hakkında hüküm vermez.
