# P100 — JSON kapsayıcılarını tek çıktı tamponunda birleştirme

P99 yalnız karşılaştırma aracının derleme hatasıyla başarısız oldu; P100 aynı hipotezi düzeltilmiş araçla P98'e karşı sınar. P99 başarısızlık makbuzu korunur. P98 temelinde yalnız json.rs çıktı yazma yöntemleri değişti. İç içe diziler ve nesnelerde her alt dizgeyi Vec içinde biriktirip join/format ile tekrar kopyalamak yerine aynı çıktı tamponuna eklenir. Yaprak dizgilerin kaçış fonksiyonu, sayı metni, BTree anahtar sırası, virgül/iki nokta boşlukları ve parser aynıdır. A1/ranking/features/runtime/gate/numeric kaynakları ve f32 ağırlıkları hash-identical; P21 seçimi korunur.

7062 JSON değerinde kompakt ve boşluklu olmak üzere14124 bayt eşitliği ve14124 parse dönüş kontrolü geçti. Donmuş5037 özellik kaydı yanında sentetik Unicode/kontrol karakterleri, boş ve derin kapsayıcılar, uzun değerler ve sayı yazımı örnekleri vardır. Bu doğruluk kontrolü morfolojik kalite ölçümü değildir.

2084 encode-only wire/ID ve full ID/wire/kayıpsızlık/P84 açılım;484tam aday/puan/karar;48smoke,56cache,444bağlam/bütçe,6clear,1100kapasite/tahliye ve Send+Sync geçti. Aynı dondurulmuş sınıflandırıcı olasılıkları1e-5 içinde korunur. Kapalı TEST açılmadı; yeni bağımsız kalite iddiası yoktur.

| Kol (baseline=P98) | İlk3 sıcak ms | Son6 sıcak ms | Yükleme+ilk sn |
|---|---:|---:|---:|
| baseline | 47.484 | 46.775 | 1.772 |
| fast | 46.578 | 46.413 | 1.687 |
| bpe | 8.253 | 8.170 | 0.138 |

3taze süreç/kol;ilk+20sıcak;ilk3=9 ve son6=18 ölçüm ortancası. Kollar seri ve dönüşümlü; ortak Python/NumPy başlangıcı dışarıda; OS dosya önbelleği temizlenmedi.
P98/P100 sürekli sıcak hız oranı 1.008;P100/BPE süre oranı 5.681.
84metin P98 ilk/tekrar 11.722/11.554s;P100 11.051/10.868s. Tekrar hız oranı 1.063.

14metin sıcak native RSS/private: P98 39.988/11.852MiB;P100 39.465/11.117MiB.
84metin tekrar native RSS/private: P98 77.984/18.770MiB;P100 76.727/17.480MiB.
Host bellekleri ayrı JSON alanlarında.

Önemli ölçüm sınırı: çıktı baytları aynı olsa da dönen String kapasitesi değişebilir. Mevcut runtime gerçek kapasiteyi saymaya devam eder; 4MiB/1024 sınırları aynıdır. Dolayısıyla toplam süre farkı daha ucuz birleştirme yanında önbellek yoğunluğundan da etkilenebilir; saf serileştirme kazancı diye sunulmaz.
84tekrarda P98 hit/miss 2681/5745;P100 2761/5665. Tam payload/prepared/serialized/entry verileri summary.json ve ham kayıtlardadır. Sentetik JSON kapasite toplamları gerçek süreç RAM ölçümü değildir.

Bütün panel wire hashleri aynı:15940konum/77913byte. Daha az konum daha az toplam byte veya daha yüksek doğruluk anlamına gelmez. Genel BPE üstünlüğü kanıtlanmadı.

P98 değerlendirmesi results/previous-assessment.json içinde: bütün süreç sıcak ortancaları iyileştiği ve tam eşitlik korunduğu için araştırma referansı olarak alındı; panelde bir eşleştirilmiş koşu geriledi ve zamanlar kaydı. Bu nedenle küçük panel/ilk/bellek farklarından genel üstünlük çıkarılmadı.

Deney completion-controller-v1 ile çalışır. Gerçek süreç bitişi aynı göreve devam mesajı üretir; teslim kanıtı ayrı events/P100-20260917.json içindedir. Bu rapor teslimi varsaymaz. Eski heartbeat PAUSED; yeni onay akışı yok.
Sonraki adım: Assess P100 against contemporaneous P98 on cold, warm, diverse-text timing, memory and cache density. Retain only useful measured changes. Refresh dominant-stage profile or remove another measured provider serialization/parsing cost without changing candidates, scores, IDs or f32. Do not infer overall BPE superiority from reused development measurements. Completion-driven continuation only.
