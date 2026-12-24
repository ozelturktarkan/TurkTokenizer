# P103 — Arama içinde geçici Node belleğini yeniden kullanma

P102 temelinde search/search_state değişti: her search/replay çağrısına bir owned Node scratch eklenir; her kullanımda on iki alan mevcut State değerleriyle tamamen yenilenir. String ve dış Vec kapasiteleri çağrı içinde korunur. Arama sırası, sınırlar, filtre, kurallar, adaylar, puanlar, ID ve f32 hesapları değişmez. lib.rs yalnız cfg(node_oracle) tanı girişini ekler; üretim main.rs aynıdır.

Hipotez P101 arama/expansion maliyeti ve kaynakta her ziyaretin yeni Node oluşturmasından gelir. Node oluşturma süresi ayrıca ölçülmemiştir; toplam iç süreler toplanmaz. P102'nin üç eşleşmiş panel tekrarında küçük iyileşme ve tam eşitlik korunmuştur; sıcak farkı belirsizdir. Önceki ham inceleme results/previous-assessment.json içindedir.

Ayrı tanı derlemesi her Node'u değişmeyen State::node ile alan alan assert eder. 2084 metinde 1468061 karşılaştırma, 1319772 gerçek tampon yeniden kullanımı, 850519 büyüme ve 326968 küçülme yolu çalıştı. 86 raw, 288 sınır bütçesi, 86 aday ve 32 tam kenar analizi üç kolda (P102/tanı/P103) aynı; eski donmuş P21 özetleri de korunur. Raw arama iş sayaçları ve canlı history ömürleri de karşılaştırılmıştır. Tanı süreleri performans sonucu değildir; üretim ikilisinde sayaçlar/assert oracle yoktur.

Normal 2084 encode-only ve full ID/wire/UTF8/P84 açılım; 484 tam aday/puan/karar; 48 smoke, 56 cache audit; 444 bağlam/bütçe, 6 clear, 1100 kapasite/tahliye ve Send+Sync geçti. Aynı donmuş sınıflandırıcı olasılıkları 1e-5 içinde. Veriler tekrar kullanılan geliştirme/regresyon verisidir; kapalı TEST açılmadı.

| Kol (baseline=P102) | İlk 3 sıcak ms | Son 6 sıcak ms | Yükleme+ilk sn |
|---|---:|---:|---:|
| baseline | 46.670 | 46.401 | 1.720 |
| fast | 46.907 | 46.429 | 1.671 |
| bpe | 8.210 | 8.009 | 0.141 |

3 taze süreç/kol; ilk+20 sıcak; erken 9 ve son 18 gözlem ortancası. Kollar seri ve dönüşümlü; ortak Python/NumPy başlangıcı dışarıda. OS dosya önbelleği temizlenmedi.
P102/P103 sıcak hız oranı 0.999; P103/BPE süre oranı 5.797.
84 metin ilk/tekrar P102 10.805/10.671s, P103 10.569/10.487s. Tekrar hız oranı 1.018.

14 metin sıcak native RSS/private P102 39.391/11.070MiB; P103 39.426/11.133MiB.
84 metin tekrar native RSS/private P102 77.746/18.703MiB; P103 77.758/18.379MiB.
Scratch en büyük geçici kapasiteyi çağrı sonuna kadar tutabilir; çağrıdan sonra düşer. Kalıcı yeni önbellek yoktur. İşlem/host belleği ayrı ham alanlardadır; daha az tahsis otomatik RAM kazancı sayılmaz.

69 ölçümde candidate cache sayaç/payload eşitliği: True. 4MiB/1024 sınırı ve hesaplama kodu aynıdır. Panel wire hashleri aynı: 15940 konum/77913 byte; 14 metinde 755 konum/3850 byte. BPE 14 metinde 798 konum/3192 byte. Daha az konum, daha az toplam byte veya ücretsiz ek çözümleme anlamına gelmez. BPE'ye genel üstünlük ve bağımsız doğruluk artışı kanıtlanmadı.

Sonraki adım: Assess P103 exact Node reuse and contemporaneous P102/BPE cold/warm/panel/memory tradeoff. Retain only if measured benefit justifies scratch complexity. If useful, investigate the larger remaining rule expansion/transition cost one hypothesis at a time; P101 nested times are diagnostic, not additive. Keep P102 as fallback, frozen candidate/score/ID/f32 contracts and closed TEST. Continue through completion controller.
Gerçek süreç bitişi completion controller ile aynı göreve devam olayı üretir. Teslim kanıtı events/P103-20260917.json içindedir; rapor teslimi varsaymaz. Heartbeat PAUSED; kullanıcı kapsam onayı geçerlidir.
