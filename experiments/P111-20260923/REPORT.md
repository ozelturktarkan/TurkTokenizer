# P111 — Exact lookup indeksi

Bellek kazancı üç eşleştirilmiş süreçte ön kayıtlı eşiği geçti.
Sıcak süre kararı: unresolved; ilk açılış+işleme kararı: unresolved. Yeni indeks disk boyutu 4194368 bayt; bellek tablosuna dahil.

P108 üzerinde yalnız codec anahtar→ID araması değişti. Referans/aday aynı derleyici/optimizasyonla aynı kaynak üzerinden cfg ayrımıyla derlendi. P107 araştırma temeli, P108 aday durumu ve kararlı P21 otomatik değiştirilmedi.

32-bit fingerprint +32-bit özgün record offset,524288 yuva,8bayt/yuva. Hash kimlik değildir: NUL dahil bütün UTF8 anahtarı eski dosyadan birebir doğrulanır. Çakışma zinciri devam eder;offset0 boş,hash0 geçerli; arama sınırlıdır. İndeks Rust ile önceden üretildi. Aday üretim açılışı derlemeye sabitlenen indeksSHA'yı mevcut64KiB streaming doğrulayıcıyla kontrol eder; bu maliyet açılışa dahildir. Orijinal bütün model doğrulaması iki kolda aynıdır.

## 84 metin — süre medyanları (saniye)

| Kol | init | İlk geçiş | Süreç başına3tekrar medyanı | Hazır+init+ilk |
|---|---:|---:|---:|---:|
| baseline | 0.6673 | 6.9862 | 6.4318 | 8.0481 |
| fast | 0.7466 | 6.9233 | 6.4330 | 8.0718 |
| bpe | 0.0000 | 0.0484 | 0.0488 | 0.4436 |

6 taze süreç/kol, üç kolun6permutasyonu. Hash kontrolleri süre dışında; aynı seri RPC sınırı. OS dosya önbelleği temizlenmedi. Sıcak fast/baseline süreç oranları: [0.996464412768341, 1.0363974425508535, 1.0213559544200168, 1.0058144326669796, 0.9542435129050275, 0.9887070980601295].
Geometrik ortalama oran: 1.000157; eşleştirilmiş bootstrap95% [0.9789786355944721, 1.0202503969859162].
Bu6süreçli yerel betimleyici aralık, bağımsız genel başarım kanıtı değildir. İlk+açılış sonucu unresolved ise korunmuş olduğu kanıtlanmış sayılmaz; sıcak+bellek kazancı alanı yalnız bu iki ölçüyü ifade eder. İlk+açılış oranları: [1.007131881291127, 0.9538346861984374, 1.0134455132391296, 0.9929521899835715, 1.002350790086345, 1.0001805120673657]; CI [0.9770323843621981, 1.007268541108048].

BPE kolu yerel Rust BPE uygulamasıdır; önceki Python/Hugging Face hız ölçümüyle aynı benchmark değildir. Aynı yerel Rust hostunda op=bpe ile çalışır; morfoloji motoru açılmaz, ortak kinds/surface-header başlangıcı dahil kalır. BPE flatID, TürkTokenizer fusedword/template wire döndürür; bunlar aynı düz LLMvokabül/embedding işi değildir. Sınıflandırıcı/LLM/F1 ölçümü yapılmadı. Çıktı pozisyonları TT15940/BPE18310; baytlar TT77913/BPE73240u32.

## Ayrı süreçlerde resident bellek (MiB, tekrar84 medyanı)

| Kol | NativeWS | Privatecommit | PeakWS | Eski lookup | Yeni indeks | İkisinin toplamı |
|---|---:|---:|---:|---:|---:|---:|
| baseline | 77.434 | 18.312 | 78.113 | 11.840 | 0.000 | 11.840 |
| fast | 74.715 | 18.102 | 76.102 | 5.703 | 3.891 | 9.594 |
| bpe | 6.562 | 3.520 | 6.562 | 0.000 | 0.000 | 0.000 |

Yeni indeks P81 klasörü dışında diye toplamdan çıkarılmadı. Bu resident sanal sayfa hesabıdır; benzersiz fiziksel RAM/PSS değildir. Python dış sürücü/ölçer belleği RustPID değerine dahil değildir. Özel commit ve WS farklı sayaçlardır. Tarama ayrı bellek süreçlerinde yapıldı; hız ölçümüne dahil edilmedi. Medyanlar ayrı hesaplandı.
Eşleştirilmiş farklar (fast−baseline, bayt): [{"run": 0, "delta_bytes_fast_minus_baseline": {"working_set": -2957312.0, "private_commit": -487424.0, "private_working_set": -606208.0, "peak_working_set": -1613824, "lookup": -6434816, "index": 4079616, "lookup_plus_index": -2355200, "p81_model": -6434816, "all_mapped": -2355200, "unresolved_mapped": 0}, "reliable": true, "observed_accounting_allowance_bytes": 73728.0, "support": true}, {"run": 1, "delta_bytes_fast_minus_baseline": {"working_set": -3178496.0, "private_commit": -851968.0, "private_working_set": -827392.0, "peak_working_set": -2908160, "lookup": -6434816, "index": 4079616, "lookup_plus_index": -2355200, "p81_model": -6434816, "all_mapped": -2355200, "unresolved_mapped": 0}, "reliable": true, "observed_accounting_allowance_bytes": 69632.0, "support": true}, {"run": 2, "delta_bytes_fast_minus_baseline": {"working_set": -2527232.0, "private_commit": -221184.0, "private_working_set": -192512.0, "peak_working_set": -2412544, "lookup": -6434816, "index": 4079616, "lookup_plus_index": -2355200, "p81_model": -6434816, "all_mapped": -2355200, "unresolved_mapped": 0}, "reliable": true, "observed_accounting_allowance_bytes": 73728.0, "support": true}]

## Doğrulama

Lookup: {"status": "PASS", "all_keys": 342815, "negative_keys": 127641, "negative_fingerprint_collisions": 8, "stored_fingerprint_collisions": 13, "adversarial": 60000, "synthetic_checks": 36, "hash_vectors": [1553988978, 756388166, 3221739411, 3597489663], "seconds": 1.3274816, "peak_ws_bytes": 94281728, "production_wrong_index_rejected": true}
Davranış: {'encode_only_wire_checks': 2084, 'encode_only_id_checks': 2084, 'exact_full_audits': 484, 'exact_physical_id_documents': 2084, 'exact_wire_documents': 2084, 'utf8_roundtrips': 2084, 'exact_unfuse_documents': 2084, 'full_smoke_analysis_checks': 48, 'extra_cache_audits': 56}. Audit akış özeti P108 ile aynı.
24hız cacheistatistik eşitliği;37ham snapshot yeniden toplama; bütün bellek snapshotları güvenilir: True.
Tanı probe sayaçları ayrı profile ikilisinde; hız/bellek için kullanılmadı: [{"label": "first84", "calls": 78266, "slot_probes": 110311, "full_key_checks": 78260, "hits": 78260, "misses": 6, "cumulative_max_probes": 71, "output_sha256": "419b4613a3332b159a17cbda2d3ea887bde18c945875d51f34aa3934685a7353"}, {"label": "repeat84", "calls": 78052, "slot_probes": 109979, "full_key_checks": 78046, "hits": 78046, "misses": 6, "cumulative_max_probes": 71, "output_sha256": "419b4613a3332b159a17cbda2d3ea887bde18c945875d51f34aa3934685a7353"}].
Eski makbuzlar ve dış veriler tekrar doğrulandı. Kapalı TEST açılmadı; bağımsız doğruluk veya BPE genel üstünlük iddiası yok.

Tek yetkili deney tamamlandı. Otomatik devam kapalı; P112 başlatma.
