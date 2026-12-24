# P92 — Encode yolunda JSON tekrarları

P91 üzerine yalnız runtime.rs değişti. Encode-only cache isabetinde büyük aday JSON'u yeniden ayrıştırılmaz; hazırlanmış Candidate alanları ve search_complete kullanılır. Kabul edilen tek yolun fiziksel parçaları mevcut Candidate.preference JSON'undan okunur. Full/audit/public candidates eski tam JSON yolunu korur. Bağlam, özellik çıkarma, puanlama, f32 toplama ve kapı her çağrıda aynı kaynakla çalışır. A1/ranking/features/gate/numeric ve ağırlıklar aynı; seçili P21 değişmedi.

İlk fiziksel Part vektörü prototipi hiç derlenmedi veya ölçülmedi; src/prototype_physical altında korundu. Ölçüm öncesinde bu bilgi preference içinde zaten bulunduğu için ikinci depo kaldırıldı. effective-protocol.json ve results/pre-timing-design-refinement.json bu kararı kaydeder. Yeni search_complete/padding ve tüm kapasiteler 4 MiB/1024 payload sınırında sayılır. Gerçek RSS/private ayrıca ölçülür; allocator/VecDeque üst giderleri cache payload ile karıştırılmaz.

## Doğrulama

Her 2084 metin encode-only wire ve encode-only fiziksel ID yolundan geçti. Ayrıca önceki 2084 tam analiz/ID/wire/UTF8/P84 geri açma, 484 tam aday-puan-karar audit, 48 smoke, 56 cache kontrolü geçti. Ek 444 bağlam/bütçe örneğinde raw_encode ve audit eşitliği; 6 clear, 1100 kapasite/ID, cache0/tiny/normal/oversize/1024 tahliye denetimleri geçti. Runtime Send+Sync korunur. Model eğitilmedi; eski olasılıklar 1e-5 toleransı içinde aynı. Yeni bağımsız kalite yok; kapalı TEST kullanılmadı.

## Aynı oturum karşılaştırması

Üç süreç/kol; ilk + 20 sıcak tekrar. İlk üç sıcak 9, son altı 18 örneğin ortancası. OS dosya önbelleği temizlenmedi. Ortak Python/NumPy başlangıcı dışarıda; native tembel yüklemesi ilk encode içinde.

| Kol (baseline=P91) | İlk 3 sıcak ms | Son 6 sıcak ms | Yükleme + ilk sn |
|---|---:|---:|---:|
| baseline | 100.002 | 100.185 | 1.779 |
| fast | 74.571 | 75.517 | 1.809 |
| bpe | 8.579 | 8.437 | 0.142 |

Sürekli sıcak P91/P92 hız oranı 1.327; P92/BPE süre oranı 8.951. Native ve host bellek ayrı JSON alanlarında; toplam RSS paylaşılan sayfaları iki kez sayabilir, sistem RAM farkı değildir.

84 metin: P91 ilk 12.609 / tekrar 12.439 sn; P92 ilk 12.509 / tekrar 12.405 sn. Tekrar hız oranı 1.003. Tekrar cache kaçırmaları 5745/5745. Her geçiş 15940 ana konum, 77913 wire baytı. Daha az konum, daha az byte veya daha yüksek kalite demek değildir. Genel BPE üstünlüğü kanıtlanmadı.

scripts/build.py tam derleyici argümanlarını, scripts/run.py seri akışı, pre-validation-freeze.json kaynak sabitlemesini kaydeder. P91/P90 makbuzları ve kararlı kilit doğrulandı. Kullanıcının açık onayı sürüyor; aynı onay tekrar istenmez.

Sonraki hipotez: aynı ham metin grubu içinde lower/capital/bağlam öneklerini tekrar hazırlamayı azaltmak. A3 özellik/CRC/indeks/f32 skorları bit düzeyinde aynı kalmalı; A1 ve kapı değişmez. Bağlam her istekte yeniden hesaplanır; kalıcı cümle kararı cache'lenmez. Bu henüz sonuç değildir.
