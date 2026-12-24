# P98 — Puanlayıcı için doğrudan özellik indeksleri

P97 temelinde features.rs ve ranking.rs değişti. Puanlayıcı kullanmadan attığı tam CRC dizilerini sıralatmak yerine aynı ham CRC değerlerinden doğrudan sıralı, tekil model indekslerini ister. Yerel ve bağlam indeksleri kendi aralıklarında kalır; f32 toplamının işlem sırası değişmez. Tam CRC listesi isteyen eski API aynı ortak ham üretimi kullanır ve aynı listeleri döndürür. Yeni önbellek yoktur.

Küme üzerinde aynı projeksiyonu uygulamak, projeksiyondan önce tekrarları silmekle aynı sonuç kümesini verir. Projeksiyon sonrası tekilleştirme, farklı CRC değerlerinin aynı model indeksine düşmesini de korur. 10005 sentetik kontrol boş listeler, tam tekrarlar, modulo çakışmaları ve yerel/bağlam ayrımını sınar. 5037 donmuş özellik örneğinde 7 hata,466439CRC ve10060 indeks karşılaştırması birebir eşittir.

2084 encode-only wire/ID ve full ID/wire/kayıpsızlık/P84 açılım;484 tam aday/puan/karar denetimi;48smoke,56cache,444bağlam/bütçe,6clear,1100kapasite/tahliye ve Send+Sync geçti. Ranking değişikliği yalnız özellik API çağrısıdır. A1/runtime/gate/numeric kaynakları ve f32 ağırlıkları hash-identical. Aynı dondurulmuş sınıflandırıcı olasılıkları1e-5 içinde korunur. P21 seçimi değişmedi. Bunlar geliştirme/regresyon kontrolleridir; bağımsız doğruluk iddiası değildir, kapalı TEST kullanılmadı.

| Kol (baseline=P97) | İlk3 sıcak ms | Son6 sıcak ms | Yükleme+ilk sn |
|---|---:|---:|---:|
| baseline | 51.661 | 52.107 | 1.889 |
| fast | 48.619 | 46.910 | 1.883 |
| bpe | 8.433 | 8.493 | 0.145 |

3taze süreç/kol;ilk+20sıcak;ilk3=9 ve son6=18 ölçüm ortancası. Kollar seri ve dönüşümlü; ortak Python/NumPy başlangıcı dışarıda; OS dosya önbelleği temizlenmedi. P97/P98 sürekli sıcak hız oranı 1.111;P98/BPE süre oranı 5.524.
84metin P97 ilk/tekrar 11.379/11.033s;P98 11.307/10.511s. Tekrar hız oranı 1.050.

14metin sürekli sıcak native RSS/private: P97 39.965/11.734MiB;P98 40.037/11.750MiB.
84metin tekrar native RSS/private: P97 77.945/19.094MiB;P98 77.598/18.574MiB.
Host bellekleri ayrı JSON alanlarında. Tek ölçüm farkı bellek üstünlüğü değildir. 4MiB/1024cache sınırları aynıdır; panel tekrarı hâlâ önbellek kaçırır.

Bütün panel wire hashleri aynı:15940konum/77913byte. Daha az ana konum daha az toplam byte veya daha yüksek doğruluk anlamına gelmez. Genel BPE üstünlüğü kanıtlanmadı.

Önceki P97 kararı, ham süreç ortancaları/panel/bellek ve makbuz doğrulaması results/previous-assessment.json içinde: eşitlik geçti ve üç süreçte sıcak iyileşme görüldüğü için araştırma referansı olarak alındı; küçük panel kazancı veya bellek farkı genel üstünlük diye sayılmadı.

Deney completion-controller-v1 ile çalışır. Gerçek süreç bitişinden sonra aynı göreve devam mesajı eklenir; teslim kanıtı ayrı events/P98-20260917.json içindedir. Bu rapor teslimi varsaymaz. Eski heartbeat PAUSED. Yeni onay akışı yok.

Sonraki adım: Assess P98 against contemporaneous P97 across first, steady, panel and memory; retain only useful measured changes. Refresh diagnostic profile if needed, then target a remaining dominant cost such as cold provider serialization/parsing or canonical path/gate preparation. Preserve exact candidates, scores, IDs and f32. Completion-driven continuation only.
