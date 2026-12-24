# P113 — Aday alma aşamasının tanısı

Davranış/eşitlik kontrolleri PASS. Ölçüm yükü koşulu: True. Bu deney optimizasyon değildir.
Süre atfı koşul başarısızsa geçici kabul edilir; sayaçlar ve eşitlik sonuçları geçerlidir.

## Ölçüm yükü

Altı taze süreç çifti, AB/BA dönüşümlü. Her süreçte84metin ilk+3sıcak geçiş; süreç başına sıcak medyan. Profiler reset/snapshot, sayaç doğrulama, çıktı hashleri zaman aralığının dışında. OS sayfa önbelleği temizlenmedi.
Her iki ilk/sıcak ölçümde profiler/referans oranı bootstrap95% üst sınırı <=1.05 koşulu ölçüm öncesi kaydedildi.
{
  "first": {
    "paired_ratios": [
      0.9906957737007834,
      0.993448209803373,
      1.0065699848924003,
      0.9898284827659469,
      1.0183484332559878,
      1.030569720517578
    ],
    "geometric_mean_ratio": 1.004794402478067,
    "bootstrap95": [
      0.9934933250282948,
      1.017725627969411
    ],
    "within_five_percent": true
  },
  "warm": {
    "paired_ratios": [
      1.0035080925207491,
      1.0023876527955693,
      1.0048894419456753,
      1.0009441633303346,
      1.0044469611533657,
      1.01725028991623
    ],
    "geometric_mean_ratio": 1.0055567654100341,
    "bootstrap95": [
      1.00238152522652,
      1.010482660589699
    ],
    "within_five_percent": true
  }
}

## 84 metin — süre ve Rust PID belleği

| Kol | İlk saniye | Sıcak saniye | Son working set MiB |
|---|---:|---:|---:|
| baseline | 6.9604 | 6.4073 | 75.975 |
| profile | 7.0409 | 6.4616 | 75.773 |
| bpe | 0.0481 | 0.0481 | 7.285 |

Bellek anlık süreç sayacıdır; P110/P111 dosya/sayfa muhasebesi burada tekrarlanmadı. Profiler sabit thread-local durum boyutu 1552bayt; JSON snapshot üretiminin geçici bellek etkisi ayrıca ayrıştırılmadı. Python dış sürücü RustPID sayacında değildir.

## Phase1 — sıcak süreç medyanları

| Kapsam | Dahil saniye | Dahil pay | Kendi saniye | Kendi pay | Çağrı |
|---|---:|---:|---:|---:|---:|
| SEARCH_API | 3.743139 | 65.26% | 3.165129 | 55.18% | 5665 |
| REPLAY_API | 0.609743 | 10.62% | 0.529463 | 9.22% | 17229 |
| PROJECT_PATHS | 0.389867 | 6.78% | 0.389867 | 6.78% | 17288 |
| PROVIDER_SEARCH_PARSE | 0.363792 | 6.35% | 0.363792 | 6.35% | 5665 |
| ANALYSIS_RECORD_BUILD | 0.328281 | 5.72% | 0.328281 | 5.72% | 17288 |
| PROVIDER | 5.490563 | 95.74% | 0.244018 | 4.26% | 5665 |
| CACHE_DUMP | 0.210009 | 3.67% | 0.210009 | 3.67% | 5665 |
| SEED_FETCH | 0.179472 | 3.14% | 0.179472 | 3.14% | 5642 |
| PROVIDER_FILTER | 0.688749 | 12.00% | 0.061408 | 1.07% | 5665 |
| ANNOTATION_LOOKUP | 0.056731 | 0.99% | 0.056731 | 0.99% | 35836 |
| SEARCH_OUTPUT_JSON | 0.054304 | 0.94% | 0.054304 | 0.94% | 5642 |
| SEARCH_STATS_JSON | 0.049078 | 0.86% | 0.049078 | 0.86% | 22894 |
| REPLAY_OUTPUT_JSON | 0.045902 | 0.80% | 0.045902 | 0.80% | 17229 |
| REPLAY_PARSE | 0.017722 | 0.31% | 0.017722 | 0.31% | 17229 |
| PREPARED_CACHE | 0.015167 | 0.26% | 0.015167 | 0.26% | 8426 |
| SERIALIZED_SCAN | 0.007731 | 0.13% | 0.007731 | 0.13% | 5665 |
| CACHE_ADMISSION | 0.216638 | 3.79% | 0.006849 | 0.12% | 5665 |
| ANNOTATION | 0.062511 | 1.09% | 0.004180 | 0.07% | 35836 |
| ROOT | 5.734874 | 100.00% | 0.001720 | 0.03% | 8426 |
| CANDIDATE_CACHE | 5.717390 | 99.71% | 0.001627 | 0.03% | 5665 |
| ANNOTATION_PARSE | 0.001370 | 0.02% | 0.001370 | 0.02% | 618 |
| SEARCH_RAW_JSON | 0.000018 | 0.00% | 0.000018 | 0.00% | 23 |
| SERIALIZED_PARSE | 0.000000 | 0.00% | 0.000000 | 0.00% | 0 |

Dahil süre bütün alt çağrıları içerir. Dahil yüzdeleri TOPLANMAZ. Her ham geçişte kendi süreleri toplamı kök süreye tam eşittir. Tablodaki medyanlar ayrı hesaplandığı için birebir toplamsal olmayabilir.
SEARCH_API arama+çıktı oluşturmayı içerir; saf morfoloji CPU süresi değildir. SEARCH_API kendi süresi normalleştirme/kurallar/graf dolaşımı/sıralama/ara bellek işi ve ölçüm defteri maliyetini kapsar; alt işlevlere ayrı atfedilemez. ANNOTATION_LOOKUP key-format dahil çağrı aralığıdır. Hiçbir süreye tahmini yük düzeltmesi uygulanmadı.
Ön kayıtlı yerel çoğunluk koşulunu sağlayan kapsayıcı düğümler: ['CANDIDATE_CACHE', 'PROVIDER', 'SEARCH_API']. Bunlar iç içedir, birbirinden bağımsız kazançlar değildir.

## İş sayaçları

{
  "cache_evictions": 3220,
  "cache_insertions": 5665,
  "final_paths": 19795,
  "hypotheses_before_filter": 20893,
  "native_analyses": 17288,
  "oversize_skips": 0,
  "prepared_fast_hits": 2761,
  "provider_misses": 5665,
  "replay_allowed_entries": 0,
  "replay_analyses": 20031,
  "replay_expansions": 0,
  "replay_replay_steps": 41947,
  "replay_rule_attempts": 41947,
  "replay_rule_passes": 40806,
  "replay_seed_entries": 0,
  "replay_visited": 0,
  "search_allowed_entries": 25900,
  "search_analyses": 17288,
  "search_expansions": 179293,
  "search_replay_steps": 0,
  "search_rule_attempts": 1301854,
  "search_rule_passes": 153625,
  "search_seed_entries": 53063,
  "search_visited": 179293,
  "serialized_hits": 0
}

Phase1 istekleri=hazır önbellek hit+serializedJSONhit+gerçek provider miss.
cache_insertions/cache_evictions yalnız faz1 serialized admission bölümünü sayar; faz2 prepared admission evictionları bu sayaca dahil değildir.
Hazır önbellekte bulunmama doğrudan provider miss sayılmaz. Phase2 prepared_misses bu denkleme katılmaz. Arama/replay work sayaçları mevcut Stats alanlarından sadece birer kez alınır, hiçbir kural koşuluna yeni saat konulmadı.

## Eşitlik ve kapsam

2084doküman ID/wire/UTF8,484tam audit; audit hashP111ile eşit. 396ham arama/limit çıktısı ve tüm mevcut iş sayaçları eşit. Cache sınırları/oversize/LRU kontrolleri;24ölçüm geçişinde önbellek sayaçları referansla eşit.
Sabit yığın için deterministik iç içe/tekrarlı kapsam, erken None/Err, yanlış kapanış/negatif kendi süresi/aktif reset testleri geçti. 33geri alınabilir kaynak eki çıkarılınca P111kaynaklarına birebir dönüldü; kalan kaynaklar aynıdır.
Aynı kaynak cfg ile iki ikili: referansta tanı ifadeleri tamamen derleme dışı, iki kolda P111lookupindex ve aynı derleyici/bayraklar. Referans84wire özgünP111ile doğrulandı. Eski makbuzlar/veriler yeniden doğrulandı.
BPE kolu aynı yerel Rust hostunda morfoloji açılmadan3taze süreçte ölçüldü ve frozen tokenizersBPE ile ID/decode eşitliği kontrol edildi. TT15940pozisyon/77913bayt fusedword-template wire; BPE18310ID/73240u32bayt. Bu eşit LLMvokabül/embedding işi değildir. Sınıflandırıcı/F1 ölçümü yok; yeni bağımsız doğruluk, BPE genel üstünlük veya CPU zamanı iddiası yok.
Kapalı TEST kullanılmadı. P21/P107/P108/P111durumları değiştirilmedi. Tek yetkili P113 tamamlandı; Muhalif incelemesi ve kullanıcı değerlendirmesi sonrası yönlendirme bekle. P114otomatik başlatma.
