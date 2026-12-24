# P90 — Ölçümden önceki uygulama seçenekleri

Henüz optimizasyon seçilmedi. `results/warm-profile.json` üretildikten sonra baskın maliyete göre karar verilecek. Profil iç içe zamanlayıcılar içerir; süreler toplanmaz veya doğrudan hız karşılaştırması yapılmaz.

1. CRC32 baskınsa: Aynı standart CRC32 sonucunu koruyan 4 veya 8 baytlık tablo işlemesini ayrı kollarla denemek. UTF-8 baytları ve artımlı önek durumları aynı kalmalı. zlib CRC32 ve eski özellik çıkarıcı ile bağımsız karşılaştırma gerekir. Bu değişiklik ağırlıkların temsilini veya f32 toplamayı değiştirmez.
2. Aday hazırlama baskınsa: Raw sözcük/model için değişmeyen codec uygunluğu, kanonik yol ayrıştırması, tercih metni ve descriptor parçalarını bir kez hazırlamak. Bağlam özellikleri, sıralama, kabul ve nihai karar her istekte yeniden hesaplanmalı. Tam metadata denetimde aynı kalmalı. Önbellek hafıza maliyeti ayrıca ölçülmeli; yeni alanları payload sınırının dışında saklamamak gerekir.
3. Özellik metinleri baskınsa: Descriptor dizeleri, imza ve kök yolları değişmez adaydan hazırlanabilir. Raw sözcükle ilgili yerel CRC/indeks listesi de adayla ilişkilidir. Bağlam indeksleri yeniden hesaplanır.

Sayısal sınır: `numeric::sum` NumPy pairwise f32 sırasını koruyor. Önceden yerel skor hesaplayıp bağlam skoruna eklemek toplam skorun bitlerini değiştirebilir. Tam skor için aynı sıralı indekslerden aynı f32 değer listesi, aynı bölümleme ve aynı toplama sırası korunmalıdır. Yerel ve bağlam indeksleri farklı 524.288'lik alanlarda sıralanır; mod çakışmaları aynı şekilde tekilleşmeli.

Önbellek sınırı: Veri modeli bir süreçte değişmez. Raw sözcük anahtarına bağlanmış aday hazırlığı meşru tekrar kullanımdır; komşu bağlama bağlı sonuç veya cümle kararını saklamak bu deneyin kapsamı değildir. Aynı 4 MiB bütçede ek veri daha çok tahliyeye neden olabilir. Bellek artışı kabul edilirse açık ayrı kol ve byte muhasebesiyle raporlanır; gizli sınırsız cache kullanılmaz.

P89 doğrulanıp makbuzu kapanmadan profil çalıştırılmayacak. Eski sürümler korunacak; ölçümler seri yapılacak. Aynı geliştirme panelindeki hız sonucu bağımsız kalite veya BPE'ye genel üstünlük değildir.
