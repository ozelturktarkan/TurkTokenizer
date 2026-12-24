# P95 — Encode-only rapor nesneleri

P93 temelinde yalnız runtime.rs değişti. Yalnız token isteyen encode çağrısında kullanılmayan ayrıntılı karar/evidence/conflict/admission/boundary JSON nesneleri oluşturulmaz. Kabul kararı gate sonucundaki bool ve aynı boundary veto ile taşınır. ranked.evidence sahipliği gate isteğine aktarılır; gereksiz Vec/String klonu kaldırıldı. Gate kendi eski hesabını aynen yapar.

Full analyze/audit/public candidates içerikleri korunur. A1/ranking/features/gate/numeric kaynakları ve f32 ağırlıklar aynı. Kural/eşik/aday/ID/karar cache değişikliği yok; P21 seçimi aynı. P94 iç ölçümleri bu dış JSON maliyetini sınamak için kullanıldı, kesin kazanç varsayılmadı.

## Doğrulama

2084 encode-only wire ve fiziksel ID; 2084 full ID/wire/kayıpsızlık/P84 açılım, 484 tam aday/skor/karar audit, 48 smoke, 56 cache kontrolü geçti. Ayrıca 444 bağlam/bütçe, 6 clear, 1100 kapasite/ID ve1024 tahliye kontrolü geçti. Runtime Send+Sync; cache payload 4 MiB/1024 sınırında. Model eğitilmedi; aynı sınıflandırıcı olasılıkları 1e-5 içinde korundu. Bunlar geliştirme/regresyon kontrolleridir; yeni bağımsız kalite veya kapalı TEST kullanılmadı.

## Aynı oturum ölçümü

| Kol (baseline=P93) | İlk 3 sıcak ms | Son 6 sıcak ms | Yükleme + ilk sn |
|---|---:|---:|---:|
| baseline | 62.653 | 61.796 | 1.728 |
| fast | 54.491 | 53.439 | 1.712 |
| bpe | 8.039 | 7.933 | 0.136 |

Her kolda3 taze süreç, ilk+20 sıcak; ilk3 için9 ve son6 için18 örnek ortancası. 14-metin kolları dönüşümlü ve seri. Ortak Python/NumPy başlangıcı dışarıda; OS filecache temizlenmedi. Tembel native yükleme ilk encode içindedir.

Sürekli sıcak P93/P95 hız oranı 1.156. P95/BPE süre oranı 6.736.
84 metin P93 ilk/tekrar 9.410/8.793 sn; P95 9.265/8.650 sn. Tekrar hız oranı 1.017. Her geçiş15940 ana konum,77913 wire byte; hashler aynı. Native RSS/private ve host belleği summary.json içinde ayrı; RSS toplamı sistem RAM farkı sayılmaz.

Genel BPE üstünlüğü kanıtlanmadı. Daha az ana konum gerçek wire/model maliyeti veya bağımsız doğruluk üstünlüğü demek değildir. P94/P93 makbuzları ve kararlı kilit doğrulandı. Önceki sürümler korunur; açık kapsam onayı geçerli.

## Sonraki adım

Use P94 diagnostic results and P95 measurements to choose next experiment. Search dominates cold input; descriptor construction/CRC/sort and gate dominate warm input. Investigate one immutable derived preparation or allocation reduction at a time. Maintain exact candidate/score/ID/f32 behavior, charged cache bounds, independent quality discipline and frozen receipts.
