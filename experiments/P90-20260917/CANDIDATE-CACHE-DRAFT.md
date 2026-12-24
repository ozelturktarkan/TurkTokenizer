# P90 hazırlığı — Aday önbelleği taslak seçenek

Bu bir uygulama kararı değildir; profil sonucu beklenir.

Mevcut sıcak yol: her raw sözcükte önbellekteki JSON yeniden ayrıştırılıyor, her yolun codec uygunluğu ve tercih dizgesi yeniden kuruluyor, kanonik yol yeniden ayrıştırılıp descriptor metinleri çıkarılıyor. Bunlar bağlamdan bağımsız. Komşu sözcük CRC'leri, puanlar, çatışma kanıtı ve kabul kararı bağlama bağlıdır ve yeniden hesaplanmalıdır.

Olası dar kapsam: Mevcut serialized JSON saklanır; yanında boyutu açık hesaplanan Vec/String tabanlı hazırlanmış aday tablosu bulunur. Normal encode yolu bu tablodan okuyabilir, full/audit/public candidates gerektiğinde eski JSON ayrıştırılır. Böylece tam kullanıcı çıktısı korunur ve bağlam sonucu cache'lenmez. Adayların sırası ve duplicate preference karşılaştırması aynı tutulur. Fiziksel Part dizileri ve search_complete saklanabilir. Model, sözlük ve codec süreç boyunca değişmez; yükleme bütünlük kontrolü aynı kalır.

Boyut hesabı: typed tablo için Vec kapasitesi × eleman boyutu, her String kapasitesi ve iç Vec kapasiteleri, Rc kontrol bloğu dahil tutulacak. JSON Value/BTreeMap belleğini tahmini küçümsemekten kaçınmak için tam Value nesnesi cache'de tutulmayabilir. Var olan 4 MiB/1024 giriş sınırı içine hazırlanmış alanlar da dahil edilir. Cache limit 0 ve büyük tek giriş durumları yeniden doğrulanır. Bütçe, payload muhasebesidir; allocator/VecDeque üst giderleri ayrıca gerçek private commit/RSS ölçümünde görünür.

Sayısal seçenek: Sabit aday descriptor'ları, imza, yerel CRC/indeksler bir kez hazırlanabilir. Yerel skorla bağlam skorunu sonradan toplamak yasak; toplam puanın f32 pairwise sırası aynı uzunluk ve aynı indeks sırası üzerinden korunmalıdır. Mod çakışması tekilleştirmesi ve indeks sırası eskiyle birebir aynı olmalı. Yerel/bağlam dağılımı değiştirilmemeli.

Riskler: Public candidates çağrısına codec hatası eklenmemeli; tembel hazırlık yalnız eski kodun da codec uygunluğu hesapladığı process yolunda yapılabilir. Full/audit çıktısında metadata aynı olmalı. Hazırlık cache boyutunu artırarak 84 panelde tahliyeyi büyütebilir; sıcak 14 metin kazancı tek başına kabul için yeterli değildir. Çapraz bağlam, aynı sözcüğün farklı yerdeki puanları, cache clear/limit0/tekrar ve bütün 2.084 wire sonuçları eski motorla denetlenir.
