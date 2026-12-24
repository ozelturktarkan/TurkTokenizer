# P101 — P100 sonrası darboğaz tanısı

P100 üretim kaynak kopyası hash-identical tutuldu. Yalnız src/profile kopyasına31 aşamalı RAII sayaçları eklendi. Bu sürüm davranışı değiştiren veya hız kazancı iddia eden yeni motor değildir; sonraki optimizasyonu seçmek içindir. Araştırma davranış referansı P100, seçili kararlı sürüm P21 olarak kalır.

26tam audit P100 ile aynı;2772encode sonucu donmuş wire ile birebir eşit. Üç taze süreç çifti/ölçüm kümesi:14metin ilk+20sıcak;84metin ilk+tekrar. Cache sayıları tüm eşleştirilmiş geçişlerde aynıdır; instrumented Runtime Send+Sync doğrulandı. F32/model/ID/kural sözleşmesi korunur. Kapalı TEST kullanılmadı.

## İç süreler — ms, ortanca

| Aşama | 14 ilk (3) | 14 son6 (18) | 84 ilk (3) | 84 tekrar (3) |
|---|---:|---:|---:|---:|
| candidate_cache_parse | 0.000 | 0.000 | 0.000 | 0.000 |
| candidate_provider | 488.734 | 0.000 | 9611.457 | 9471.005 |
| candidate_serialization | 16.541 | 0.000 | 281.692 | 278.321 |
| candidate_build | 21.386 | 0.000 | 360.734 | 348.827 |
| codec_encodable | 11.365 | 0.000 | 166.320 | 156.080 |
| ranking | 19.917 | 16.257 | 375.038 | 371.609 |
| context_prepare | 4.124 | 3.171 | 70.215 | 69.655 |
| canonical_path_parse | 2.051 | 1.816 | 41.257 | 40.888 |
| feature_extract | 8.030 | 7.056 | 162.065 | 161.166 |
| signature_build | 0.753 | 0.606 | 14.826 | 14.760 |
| local_crc | 1.371 | 1.103 | 28.629 | 28.455 |
| context_crc | 2.645 | 2.457 | 55.473 | 54.936 |
| feature_sort_unique | 2.747 | 2.358 | 53.041 | 52.798 |
| weight_lookup_sum | 1.218 | 0.833 | 21.423 | 21.221 |
| competition_evidence | 2.918 | 2.115 | 49.907 | 49.267 |
| gate | 14.746 | 7.720 | 187.146 | 176.708 |
| encode_path | 2.930 | 2.364 | 46.300 | 44.132 |
| decode | 1.252 | 0.414 | 12.182 | 10.131 |
| physical_bpe | 1.189 | 0.869 | 18.075 | 17.886 |
| group_prepare | 0.906 | 0.953 | 16.176 | 16.223 |
| search | 325.096 | 0.000 | 6659.106 | 6570.896 |
| replay | 54.337 | 0.000 | 1104.764 | 1088.720 |
| native_paths | 30.343 | 0.000 | 564.940 | 556.998 |
| annotation | 5.830 | 0.000 | 86.082 | 81.377 |
| provider_json_parse | 48.440 | 0.000 | 753.127 | 741.213 |
| replay_json_parse | 1.368 | 0.000 | 27.192 | 26.973 |
| candidate_preference_dump | 6.598 | 0.000 | 129.376 | 127.907 |
| gate_frequency | 7.272 | 2.835 | 65.451 | 56.686 |
| search_expansion | 182.045 | 0.000 | 4063.635 | 4021.742 |
| search_analysis | 24.803 | 0.000 | 461.166 | 456.013 |
| lexicon_seeds | 19.906 | 0.000 | 271.733 | 256.955 |

Süreler iç içedir; satırlar toplanamaz. feature_extract, indeks çıkarma bütününü; signature_build yalnız signature üretimini; feature_sort_unique projeksiyon/sıralama/tekilleştirmeyi içerir. search_expansion kural genişletme döngüsünü içerir, bütün arama maliyeti değildir. gate_frequency iki ayrı değişmez sıklık sorgusunu aynı başlıkta toplar. Her sayaç ek yük getirir.

## Sayaç ek yükü kontrolü

| Küme/geçiş | P100 ms | Tanı ms | Tanı/P100 |
|---|---:|---:|---:|
| 14 first | 580.832 | 586.220 | 1.009 |
| 14 steady | 39.296 | 41.042 | 1.044 |
| panel first | 11069.622 | 11215.342 | 1.013 |
| panel steady | 11081.804 | 11043.598 | 0.997 |

Bu kontrol JSON RPC ve Python tarafı wire doğrulamasını içerir; sınıflandırıcı gecikmesi değildir. Native RSS/private her ham kayıt içinde bulunur. P100 ve tanı kolları seri ve dönüşümlü çalışır;OS dosya önbelleği temizlenmedi.

## Ayrı, zamanlayıcısız P100/BPE ölçümü

| Kol | Son6 sıcak ms | Yükleme+ilk sn | Konum | Wire byte |
|---|---:|---:|---:|---:|
| baseline | 47.051 | 1.700 | 755 | 3850 |
| bpe | 8.312 | 0.149 | 798 | 3192 |

Her kolda3taze süreç/seed ve ilk+20sıcak;son6=18örnek. Aynı donmuş sınıflandırıcı olasılıkları1e-5 içinde korundu. Ortak Python/NumPy başlangıcı dışarıda, lazy native açılışı ilk kodlamadadır. Host ve native bellek summary.json içinde ayrıdır. Bu tablo profiler iç sürelerinden türetilmedi; P100/BPE sıcak toplam süre oranı 5.660. Tekrar kullanılmış geliştirme verisi bağımsız kalite kanıtı değildir; genel BPE üstünlüğü gösterilmedi.

P100'ü araştırma referansı olarak tutma gerekçesi results/previous-assessment.json içinde: aynı davranışla daha düşük tutulmuş kapasite ve bu koşularda daha düşük native bellek; ilk/panel ölçümlerinde iyileşme. Sıcak fark%1altında ve tek başına güçlü kazanım sayılmadı. Panel kazancının bir kısmı değişen cache yoğunluğundan gelebilir.

## Sonraki deney

Use P100 as behavior-preserving production research baseline; P101 src/profile is diagnostic only. Inspect first/steady/panel inclusive stage timings and measured timer overhead, then choose one dominant remaining provider/search or warm feature/gate cost for P102. Preserve candidates/rules/scores/IDs/f32 and frozen receipts; compare uninstrumented BPE fairly. No closed TEST or independent-quality claim from reused data. Continue through completion controller.

Gerçek süreç bitişi completion-controller-v1 ile aynı göreve tek devam olayı üretir. Teslim kanıtı ayrı events/P101-20260917.json içindedir; rapor teslimi varsaymaz. Eski heartbeat PAUSED; yeniden onay gerekmez.
