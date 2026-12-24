# P93 — Metin grubu bağlam hazırlığı

P92 araştırma motoru temelidir. Özellik hazırlığında her ham metin grubu için küçük harfli metin, ilk-harf büyük/küçük bilgisi, noktalama ve iki BAG CRC öneki bir kez hesaplanır. Grup, ilk morfolojik birim gerektiğinde tembel oluşturulur ve o istek bitince bırakılır. Kalıcı bağlam veya karar önbelleği yok. Her konum aynı pencere, uzaklık, noktalama durdurması, BOS/EOS, CRC ve sıralamayı kullanır.

features.rs yeni Group/prepare_group_at yolunu ekler; eski prepare/extract korunur. ranking.rs yalnız hazırlık kaynağını seçen ortak gövdeye ayrıldı; aday sırası, bağlayıcı seçim, özellik indeksi, f32 toplama ve kanıt/olasılık işlemleri aynı. runtime.rs bağlamı her grup için tembel hazırlar. A1, A2 gate, numeric ve ağırlıklar hash-identical. P21 seçimi değişmedi.

## Doğrulama

P92 özellik oracle karşılaştırmasında 5037 örnek, 7 hata ve 466439 CRC özelliği birebir aynı. Test yeni group -> prepare_group_at yolunu doğrudan çalıştırır; eski extract eşitliği de kontrol edilir. Unicode, Türkçe I/İ, birleşen işaretler, NUL, emoji, BOS/EOS, noktalama, boş/malformed yollar ve yanlış indeks örnekleri içerir. Önceden dondurulmuş P87 örnekleridir; bağımsız kalite sınaması değildir.

2084 encode-only wire ve fiziksel ID; ayrıca 2084 full ID/wire/kayıpsızlık/P84 açılım, 484 tam aday/skor/karar audit, 48 smoke, 56 cache kontrolü geçti. 444 tekrarlı bağlam/bütçe, 6 clear, 1100 kapasite/ID ve 1024 tahliye kontrolleri geçti. Runtime Send+Sync. Model eğitilmedi; eski olasılıklar 1e-5 içinde aynı; kapalı TEST açılmadı.

## Ölçüm

| Kol (baseline=P92) | İlk 3 sıcak ms | Son 6 sıcak ms | Yükleme + ilk sn |
|---|---:|---:|---:|
| baseline | 71.976 | 68.850 | 1.733 |
| fast | 62.433 | 61.695 | 1.717 |
| bpe | 8.056 | 7.836 | 0.136 |

Her kolda 3 taze süreç; ilk + 20 sıcak tekrar. İlk3 için 9, son6 için 18 örnek ortancası. Ortak Python/NumPy başlangıcı dışarıda; OS dosya önbelleği temizlenmedi; tembel native yükleme ilk encode içindedir. Seri çalışır ve 14-metin kolları dönüşümlüdür.

Sürekli sıcak baseline/P93 hız oranı 1.116; P93/BPE süre oranı 7.873.
84 metin P92 ilk/tekrar 9.529/8.919 sn; P93 9.405/8.797 sn. Tekrar hız oranı 1.014. Wire özetleri aynı: 15940 ana konum, 77913 byte.

4 MiB/1024 aday cache sınırı aynıdır. Group Vec/String geçici tahsisleri aday cache payload hesabının parçası değildir; gerçek native RSS/private JSON'da ölçülür. Host ve native bellek ayrı; RSS toplamı paylaşılan sayfaları iki kez sayabilir ve sistem RAM farkı değildir. Genel BPE üstünlüğü veya yeni bağımsız kalite kanıtlanmadı.

## İzlenebilirlik

scripts/build.py derleyici argümanlarını, effective-protocol.json ölçüm öncesi hipotezi, pre-validation-freeze.json kaynakları ve girdileri kaydeder. P92/P91 makbuzları yeniden doğrulandı. Kullanıcının açık kapsam onayı kayıtlı; aynı onay tekrar istenmez. Önceki sürümler korunur.

Sonraki adım: hız/bellek sonuçlarını birlikte değerlendir; kalan maliyetleri ölçerek aday yol ayrıştırması/deskriptör ve yerel CRC tekrarına bak. Skor/kural/ID ve f32 davranışını koru. Bu henüz bir sonraki deneyin sonucu değildir.
