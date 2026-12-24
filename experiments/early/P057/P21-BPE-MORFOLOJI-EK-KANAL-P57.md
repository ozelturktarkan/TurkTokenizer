# P57 — BPE ana akışına P21 morfoloji bilgisi ekleme

Bu geliştirme deneyinde morfoloji ek kanalının standart BPE’ye göre güvenilir bir başarım üstünlüğü gösterilemedi.

**Bu bir geliştirme karşılaştırmasıdır.** P56’daki 400 yorumun sonuçları daha önce görülmüştür. Aynı kümede yeni hipotez denendiği için bağımsız test başarımı iddiası kurulmaz. P21 modeli, A1/A2/A3, eşikler, ID’ler ve seçili P54 beta paketi değişmedi.

## Sonuç

Aynı film bazında ayrılmış 1.600 eğitim yorumu ve 400 değerlendirme yorumu. Duygu etiketleri yorum yazarlarının yıldızlarından türetiliyor (≤2 / ≥4). Aynı 262.145 parametre, aynı 200 Adam güncellemesi, üç hash tohumu; P56 BPE modelleri yüklenerek tahmin aynılığı doğrulandı, iki ek kanal için altı model eğitildi.

| Girdi | Ortalama macro-F1 | Accuracy | Log-loss | Canlı P21 analizi gerekir mi? |
|---|---:|---:|---:|---|
| Yalnız standart BPE | %79,08 | %79,08 | 0,5619 | Hayır |
| BPE + P21 morfoloji | %80,75 | %80,75 | 0,5286 | Evet |
| BPE + küçük BPE | %82,17 | %82,17 | 0,5294 | Hayır |

Morfoloji ek kanalının BPE’ye göre farkı **+1,67 yüzde puan macro-F1**; film-kümeli eşli bootstrap %95 aralığı **[-1,62, +5,05]**.

Morfoloji ek kanalının küçük-BPE ek kanalına göre farkı **-1,42 puan**; aralık **[-4,84, +2,04]**. Küçük BPE kontrolü, farklı parçalama ölçeğinin de benzer katkı sağlayıp sağlamadığını araştırır.

Küçük-BPE ek kanalının yalnız BPE’ye göre farkı +3,08 puan; aralık [-0,01, +6,16]. En yüksek nokta tahmini bu kolda olsa da onun aralığı da sıfırı içeriyor.

Bu aralıklar üç koşunun ortalaması için 2.000 film-kümesi yeniden örneklemesinden geldi. Görülmüş değerlendirme üzerinde betimleyicidir; hipotez seçiminin etkisini düzeltmez. En iyi tohum seçilmedi, kanal ağırlığı veya öğrenme ayarı sonuçlara göre değiştirilmedi.

| Girdi | Üç koşu macro-F1 | Ortalama yeni model eğitim süresi |
|---|---|---:|
| Yalnız standart BPE | %78,75 / %79,50 / %79,00 | P56 ağırlıkları kullanıldı |
| BPE + P21 morfoloji | %80,75 / %80,50 / %81,00 | 2,719 sn |
| BPE + küçük BPE | %81,75 / %82,00 / %82,75 | 2,853 sn |

Bağlam için önceki P56 doğrudan P21 girdisinin macro-F1 değeri %80,75 idi. P57 puanları morfolojik doğruluk yüzdesi veya LLM başarımı değildir.

## Ana tokenlar ve ek özellikler

Bütün kollarda ana BPE akışı aynıdır: eğitimde 66.241, 400 yorumda **16.957 token**. P56’nın 84 metni için aynı BPE modelinin kaydı 18.310 tokendir. Ek özellikler bu token dizisine eklenmez.

P21’in gerçekten yayımladığı ROOT/AFFIX ID’leri, sabit sözlükten lemma+tür ve ek işlevine çevrildi. Kök türü, kök–ek işlev çifti, ardışık ekler ve aynı fiziksel zincirin tamamı özellik olarak kullanıldı. Başka sözcük/BPE aralığı ilişkileri keser; yalnız kesme işareti taşıyan LAYOUT aralıkları zincirde atlanır. Sıfır yüzeyli fakat gerçek ID olarak yayımlanan ekler korunur; ID akışında bulunmayan analizler üretilmez.

2.000 yorumda 44.365 ROOT ve 37.302 AFFIX ID’si işlendi. Bunların 4.466 tanesi sıfır yüzeyli ektir; bağlanamamış ek 0, morfoloji kanalı boş yorum 2.

Ana ve ek kanal ayrı işaretli hash namespace’leriyle aynı 2^18 özellik alanında tutuldu. Her kanal ayrı L2 normalize edildi, sabit 1:1 ağırlıkla toplanıp tekrar normalize edildi. Ek kanal boş olduğunda ana vektör aynı kalır. Hash çakışmaları mümkündür. Ek özellikler aynı parametre alanını paylaşır; parametre sayısı artmadı. Sparse işlem sayıları ve gerçek eğitim süreleri eşit olmak zorunda değildir.

| Ek kanal | 400 yorumda ortalama aktif ek özellik | Birleşik ortalama aktif özellik | Önbellekten ek hash + birleştirme / 2.000 yorum |
|---|---:|---:|---:|
| BPE + P21 morfoloji | 77,5 | 155,3 | 1,219 sn |
| BPE + küçük BPE | 137,9 | 215,7 | 2,104 sn |

## Maliyet yorumu

Kayıtlı P21 ID’lerinden dilsel özellikleri çıkarmak 0,272 sn, sabit sözlük yardımcısını yüklemek 2,365 sn sürdü. **Bu süreler canlı morfolojik analiz süresi değildir.** Önceden hesaplanmış 2.000 yorum kullanıldı.

Yeni bir metinde morfoloji kanalı için P21’in aday üretme/seçme işlemi hâlâ çalışmalıdır. P56’da taze örnekte 14 metnin ilk P21 kodlaması 54,23 sn idi. BPE’yi ana akış yapmak bu maliyeti kendiliğinden kaldırmaz. Önbellek/toplu ön işleme maliyeti istek dışına taşıyabilir; bu tur yeni uçtan uca gecikme veya bellek testi yapılmadı.

Sabit boyutlu bu sınıflandırıcı doğrudan 345.127 satırlı P21 embedding tablosu ayırmıyor. Bununla birlikte P21 analiz motorunun kendi sözlük/model belleği gereksinimi devam eder. Bu düzenin bir Transformer’da aynı bellek veya kalite sonucu vereceği ölçülmedi.

## Karar sınırı

Bu deney, BPE token dizisini koruyarak morfolojik bilgi vermenin teknik olarak uygulanabildiğini gösterir. Görev kazancı yukarıdaki farklar ve kontrol koluyla değerlendirilmelidir. Tek görevden veya görülmüş 400 yorumdan genel üstünlük sonucu çıkarılmaz. P21’i yeniden eğitme, sözlük genişletme, eşik oynatma veya üretim paketine otomatik aktarma yapılmadı.

Dosyalar: `results_architecture_p57/results.json`, `predictions.json`, `feature-audit.json`, `models/`, `experiment-freeze.json`. Özellik tasarımı ve bütçe `training_controls/architecture_p57/PROTOCOL.md` dosyasında eğitimden önce sabitlendi.
