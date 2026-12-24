# P97 — Bağlam hedeflerinin geçici dizgileri

P96 temelinde yalnız features.rs değişti. Her aday için P=/SIG=/R=/M= hedeflerini formatlayıp Vec<String> içine koymak yerine aynı UTF8 parçaları doğrudan CRC'ye verilir. Yerel deskriptör, signature, BAG/capital/pencere/noktalama, sıralama, tekilleştirme ve indeks sırası aynıdır. A1/ranking/runtime/gate/numeric ve f32 ağırlıkları hash-identical; yeni cache yoktur. P21 seçimi korunur.

5037 örnek/7 hata/466439 CRC birebir aynı.2084 encode-only wire/ID ve full ID/wire/kayıpsızlık/P84 açılım,484tam audit,48smoke,56cache,444bağlam/bütçe,6clear,1100kapasite/tahliye ve Send+Sync geçti. Aynı model olasılıkları1e-5 içinde korunur. Donmuş geliştirme/regresyon örnekleridir; bağımsız kalite kanıtı veya kapalı TEST yok.

| Kol (baseline=P96) | İlk3 sıcak ms | Son6 sıcak ms | Yükleme+ilk sn |
|---|---:|---:|---:|
| baseline | 48.875 | 48.525 | 1.700 |
| fast | 47.260 | 45.849 | 1.695 |
| bpe | 7.940 | 7.679 | 0.136 |

3taze süreç/kol,ilk+20sıcak;ilk3=9/son6=18örnek ortancası. Kollar seri ve dönüşümlü;ortak Python/NumPy başlangıcı dışarıda,OSfilecache temizlenmedi. Sürekli sıcak P96/P97 hız 1.058;P97/BPE süre 5.971.84metin P96 ilk/tekrar 9.073/8.628s;P97 9.019/8.375s. Tekrar hız 1.030.
Bütün wire hashleri aynı:15940konum/77913byte. Gerçek native RSS/private ve host ayrı JSON alanlarında; cache4MiB/1024 aynı. Daha az ana konum daha az toplam byte veya daha yüksek doğruluk anlamına gelmez. Genel BPE üstünlüğü kanıtlanmadı.

P96 önceki kararının ham süreç ölçümleri ve makbuz doğrulaması results/previous-assessment.json içinde. P96'nın sıcak kazancı araştırma referansına alındı; yaklaşık%1panel ve küçük bellek farkı istatistiksel üstünlük diye sunulmadı. Bütün önceki sürümler korunur.

Deney completion-controller-v1 üzerinden çalışır; makbuzdan sonra gerçek süreç bitişi aynı göreve devam mesajı ekler. Teslim kanıtı ayrı events/P97-20260917.json içindedir; rapor teslimi varsaymaz. Eski heartbeat PAUSED. Kullanıcı açık kapsam onayını verdi, yeni onay akışı yok.

Sonraki adım: Assess P97 against contemporaneous P96 on first, steady and panel timing and memory. Retain only measured useful changes. Then investigate one dominant remaining cost: cold search/provider or repeated feature sorting/path parsing/gate preparation, keeping exact candidates, scores, IDs and f32. Follow completion-driven continuation, no periodic wakeup.
