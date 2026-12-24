# P105 — Kural araması alt aşamalarının maliyeti

Üretim araştırma referansı P103; seçili kararlı sürüm P21. src/engine, referansın hash-identical kopyasıdır. Yalnız src/profile içine 26 kapsayıcı süre/çağrı sayacı eklendi. Bu deney yeni hız kazancı iddiası taşımaz; daha büyük kalan maliyeti somut ölçümle seçmek içindir. Referans seçimi ve P104 ham sonuç incelemesi results/previous-assessment.json içindedir.

26 tam audit ve 86 raw/288 bütçe/86 aday/32 tam edge analizi, arama iş sayaçları dahil referansla aynı. 2772 encode sonucu donmuş wire ile eşit; bütün geçişlerde candidate cache istatistikleri eşit; Send+Sync geçti. Her ölçüm kümesindeki çağrı sayıları tekrarlar arasında aynı. f32/model/kural/ID değerleri değişmedi; kapalı TEST açılmadı.

## İç süreler — ms, ortanca

| Aşama | 14 ilk (3) | 14 son 6 (18) | 84 ilk (3) | 84 tekrar (3) |
|---|---:|---:|---:|---:|
| candidate_provider | 510.822 | 0.000 | 10046.502 | 9949.967 |
| search | 355.748 | 0.000 | 7251.031 | 7189.004 |
| search_expansion | 214.480 | 0.000 | 4741.162 | 4716.149 |
| replay | 58.212 | 0.000 | 1170.005 | 1161.798 |
| provider_json_parse | 36.097 | 0.000 | 546.663 | 538.434 |
| ranking | 18.976 | 14.912 | 345.893 | 344.290 |
| gate | 14.444 | 7.504 | 181.444 | 171.515 |
| rule_apply | 198.915 | 0.000 | 4448.668 | 4427.705 |
| transition | 47.721 | 0.000 | 1057.802 | 1051.170 |
| surface_change | 12.951 | 0.000 | 264.502 | 262.800 |
| surface_prefix | 8.024 | 0.000 | 176.038 | 175.617 |
| next_constraints | 9.146 | 0.000 | 214.554 | 214.059 |
| exact_license | 0.309 | 0.000 | 6.165 | 6.125 |
| context_build | 78.529 | 0.000 | 1797.198 | 1787.619 |
| record_constraints | 7.634 | 0.000 | 165.155 | 164.037 |
| literal_predicate | 4.102 | 0.000 | 88.583 | 87.834 |
| final_constraints | 9.811 | 0.000 | 205.406 | 204.313 |
| state_node | 21.725 | 0.000 | 485.013 | 482.786 |
| state_children | 23.381 | 0.000 | 499.430 | 496.213 |
| state_seen | 1.624 | 0.000 | 33.970 | 33.790 |
| surface_node | 4.420 | 0.000 | 95.692 | 95.450 |
| search_analysis | 25.156 | 0.000 | 460.266 | 457.143 |
| lexicon_seeds | 20.047 | 0.000 | 270.759 | 257.907 |
| context_base | 58.690 | 0.000 | 1315.028 | 1308.051 |
| phonetic_scan | 28.499 | 0.000 | 727.529 | 725.450 |
| phonology | 1.068 | 0.000 | 24.177 | 24.090 |

Süreler iç içedir ve toplanamaz. rule_apply içinde transition, surface_change/prefix, next_constraints, exact_license, context_build ve record_constraints vardır. context_base/phonetic_scan/phonology/literal_predicate bunların içinde tekrar yer alabilir. state_node geçici Node doldurmayı; surface_node onun yüzey kopyasını; state_children history ve çocuk durumlarını; state_seen ziyaret anahtarını ölçer. search_expansion tüm kural/çocuk döngüsünü kapsar.

## Çağrı sayıları — ortanca

| Aşama | 14 ilk | 14 son 6 | 84 ilk | 84 tekrar |
|---|---:|---:|---:|---:|
| candidate_provider | 382 | 0.0 | 5704 | 5665 |
| search | 382 | 0.0 | 5704 | 5665 |
| search_expansion | 8783 | 0.0 | 180031 | 179293 |
| replay | 1014 | 0.0 | 17345 | 17229 |
| provider_json_parse | 382 | 0.0 | 5704 | 5665 |
| ranking | 519 | 519.0 | 8426 | 8426 |
| gate | 519 | 519.0 | 8426 | 8426 |
| rule_apply | 60972 | 0.0 | 1347503 | 1343801 |
| transition | 60972 | 0.0 | 1347503 | 1343801 |
| surface_change | 36242 | 0.0 | 796296 | 794192 |
| surface_prefix | 36242 | 0.0 | 796296 | 794192 |
| next_constraints | 11246 | 0.0 | 242710 | 241898 |
| exact_license | 476 | 0.0 | 9363 | 9339 |
| context_build | 10688 | 0.0 | 231378 | 230601 |
| record_constraints | 10688 | 0.0 | 231378 | 230601 |
| literal_predicate | 18875 | 0.0 | 425951 | 424602 |
| final_constraints | 3832 | 0.0 | 68798 | 68380 |
| state_node | 12084 | 0.0 | 245125 | 244159 |
| state_children | 9016 | 0.0 | 195093 | 194431 |
| state_seen | 8973 | 0.0 | 184235 | 183493 |
| surface_node | 10768 | 0.0 | 222078 | 221240 |
| search_analysis | 1014 | 0.0 | 17404 | 17288 |
| lexicon_seeds | 382 | 0.0 | 5681 | 5642 |
| context_base | 10688 | 0.0 | 231378 | 230601 |
| phonetic_scan | 24598 | 0.0 | 529190 | 527444 |
| phonology | 5306 | 0.0 | 118681 | 118364 |

Yüksek çağrı sayısına sahip kısa fonksiyonlarda timer maliyeti oranı daha büyük olabilir. Yeni profiler her olayda bütün sayaç dizisini kopyalamaz; yalnız ilgili thread-local Cell değerlerini günceller. Bu da sıfır maliyetli değildir. Üst aşama süreleri alt timer ek yükünü içerir; doğrudan üretim maliyetine çevrilmez.

## Eşleşmiş profiler ek yükü

| Küme/geçiş | P103 ms | Tanı ms | Tanı/referans |
|---|---:|---:|---:|
| 14 first | 571.997 | 606.365 | 1.060 |
| 14 steady | 38.910 | 39.199 | 1.007 |
| panel first | 10657.322 | 11600.548 | 1.089 |
| panel steady | 10497.910 | 11473.287 | 1.093 |

Üç taze süreç çifti/ölçüm kümesi; kollar seri ve dönüşümlü. 14 metin ilk+20 sıcak;84 metin ilk+tekrar. JSON RPC ve Python wire doğrulaması dahildir, sınıflandırıcı gecikmesi değildir. Native RSS/private her ham kayıtta vardır. OS dosya önbelleği temizlenmedi.

## Ayrı, profiler içermeyen P103/BPE ölçümü

| Kol | Son 6 sıcak ms | Yükleme+ilk sn | Konum | Wire byte |
|---|---:|---:|---:|---:|
| baseline | 46.353 | 1.666 | 755 | 3850 |
| bpe | 8.369 | 0.139 | 798 | 3192 |

Üç taze süreç/kol ve ilk+20 sıcak; son 6=18 gözlem. Aynı donmuş sınıflandırıcı olasılıkları 1e-5 içinde; ortak Python/NumPy başlangıcı dışarıda, lazy native açılışı ilk kodlamada. Host/native bellek ayrı summary alanlarında. Sonuç profiler sürelerinden türetilmedi: referans/BPE sıcak toplam süre oranı 5.538.

Mevcut veriler tekrar kullanılan geliştirme/regresyon verileridir. Daha az konum daha az byte veya kalite üstünlüğü anlamına gelmez. Genel ve bağımsız BPE üstünlüğü kanıtlanmadı.

Keep P103 as unchanged production research baseline; P105 src/profile is diagnostic only. Compare paired wall overhead and rule sub-stage durations/calls; choose one dominant cost in transition, surface feasibility, context construction or constraints for the next behavior-preserving experiment. Avoid stacking speculative tiny optimizations. Preserve all candidate/rule/score/ID/f32 semantics and closed TEST, with production BPE controls. General independent superiority remains unproven; continue through completion controller.
Gerçek bitiş completion controller ile aynı göreve devam olayı üretir; teslim kanıtı events/P105-20260917.json içindedir. Heartbeat PAUSED; aynı kullanıcı yetkisi tekrar sorulmaz.
