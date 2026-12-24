# P96 — Deskriptörleri geçici String oluşturmadan hashleme

P95 temelinde yalnız features.rs değişti. Aynı deskriptör dizgileri ödünç alınan parçalar üzerinden artımlı CRC ile hesaplanır; PATH/M/MM ayırıcıları aynıdır. Son sıralama, tekilleştirme, indeksler ve f32 toplama değişmedi. Kalıcı cache veya model değişikliği yok; A1/ranking/runtime/gate/numeric aynı. P21 seçimi korunur.

5037 donmuş örnekte 7 hata ve466439 CRC birebir aynı. Hem eski extract hem grup prepare yolu oracle ile karşılaştırıldı.2084 encode/full/ID/wire/roundtrip,484 fullaudit,48smoke,56cache,444bağlam/bütçe,6clear,1100kapasite ve Send+Sync geçti. Olasılıklar1e-5 içinde aynı; model eğitilmedi,kapalıTEST açılmadı.

| Kol (baseline=P95) | İlk3 sıcak ms | Son6 sıcak ms | Yükleme+ilk sn |
|---|---:|---:|---:|
| baseline | 54.109 | 54.404 | 1.725 |
| fast | 49.056 | 48.604 | 1.729 |
| bpe | 8.043 | 7.724 | 0.138 |

3 taze süreç/kol,ilk+20tekrar; ilk3=9,son6=18 örnek ortancası. Ortak Python/NumPy başlangıcı dışarıda; OS önbelleği temizlenmedi. Sürekli sıcak P95/P96 1.119; P96/BPE süre oranı 6.292.84metin ilk/tekrar: P95 9.265/8.772s; P96 9.190/8.689s. Tekrar hız oranı 1.010.
Bütün wire hashleri aynı;15940ana konum,77913byte. Native RSS/private vehost ölçümleri summary.json içinde ayrı; cachepayload gerçekRSS değildir. Genel BPE üstünlüğü/yeni bağımsız kalite kanıtlanmadı.

## Tamamlanmaya bağlı yürütme

Kullanıcı deney biter bitmez yeni optimizasyon istedi. Eski15dakikalık heartbeat PAUSED. Bu deney completion-controller-v1/controller.py tarafından çalıştırılır. Gerçek çocuk işlem bitişi ve doğrulanmış makbuzdan sonra aynı göreve tek devam mesajı eklenir. Sonucu yorumlayıp sonraki hipotezi hazırlayan yine bu görevdir; yeni ajan/görev yoktur. Teslim kanıtı controller events/P96-20260917.json içindedir. Bu rapor işlem bitmeden yazıldığı için mesajın teslim edildiğini varsaymaz.

Bir sonraki adım: Use P94 diagnostic results and P95 measurements to choose next experiment. Search dominates cold input; descriptor construction/CRC/sort and gate dominate warm input. Investigate one immutable derived preparation or allocation reduction at a time. Maintain exact candidate/score/ID/f32 behavior, charged cache bounds, independent quality discipline and frozen receipts. Kazanç varsa koru, gerileme varsa önceki araştırma referansına dön; kötü sonucu silme. Her yeni scripts/run.py akışını completion-controller-v1/controller.py run <deney> ile başlat. Zamanlayıcı kurma.
