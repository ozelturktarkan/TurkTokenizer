# P94 — Kalan sürenin tanısı

P93 motorunun izole kopyasına yalnız RAII zamanlayıcılar eklendi. P93/P21 kaynakları ve çalışma seçimi değişmedi. Tanı, gelecek optimizasyonu seçmek içindir; model eğitimi ve yeni kalite iddiası içermez.

26 tam audit P93 ile aynı. Üçer taze süreç çiftiyle 14 metin ilk+20 tekrar, 84 metin ilk+tekrar ölçüldü. Her 2772 encode sonucu önceden donmuş wire ile eşit; baseline/profile cache sayıları da aynı. Kollar dönüşümlü ve seri çalıştırıldı. Kapalı TEST kullanılmadı.

## İç süreler — ms, ortanca

| Aşama | 14 ilk (3) | 14 son6 (18) | 84 ilk (3) | 84 tekrar (3) |
|---|---:|---:|---:|---:|
| candidate_cache_parse | 0.000 | 0.000 | 0.000 | 0.000 |
| candidate_provider | 480.768 | 0.000 | 7527.304 | 7099.582 |
| candidate_serialization | 35.351 | 0.000 | 543.460 | 515.411 |
| candidate_build | 26.480 | 0.000 | 376.613 | 350.487 |
| codec_encodable | 11.210 | 0.000 | 136.180 | 122.502 |
| ranking | 29.350 | 25.084 | 413.616 | 389.314 |
| context_prepare | 4.129 | 3.193 | 51.962 | 48.458 |
| canonical_path_parse | 2.091 | 1.833 | 30.371 | 28.489 |
| feature_extract | 17.404 | 15.788 | 256.120 | 240.278 |
| descriptor_build | 5.538 | 4.773 | 86.435 | 81.125 |
| local_crc | 1.909 | 1.756 | 26.419 | 24.872 |
| context_crc | 4.257 | 3.982 | 65.694 | 61.721 |
| feature_sort_unique | 4.481 | 4.103 | 59.164 | 54.205 |
| weight_lookup_sum | 1.151 | 0.852 | 17.863 | 17.551 |
| competition_evidence | 2.908 | 2.140 | 35.194 | 32.861 |
| gate | 14.040 | 7.441 | 135.406 | 119.160 |
| encode_path | 2.864 | 2.204 | 34.826 | 31.450 |
| decode | 1.179 | 0.393 | 10.011 | 8.142 |
| physical_bpe | 1.104 | 0.825 | 13.596 | 12.736 |
| group_prepare | 0.890 | 0.897 | 12.556 | 12.064 |
| search | 318.175 | 0.000 | 5166.358 | 4884.243 |
| replay | 53.546 | 0.000 | 892.224 | 845.245 |
| native_paths | 32.599 | 0.000 | 469.539 | 437.553 |
| annotation | 5.681 | 0.000 | 67.216 | 59.549 |

Bu süreler ölçüm eklenmiş motordandır. Üst-alt fonksiyonlar iç içe geçer; satırlar toplanamaz. Timer overhead vardır. paired_wall_controls, aynı oturumdaki değişmemiş P93 ile tanı sürümünü karşılaştırır; wire doğrulama/Python/RPC maliyetini içerir ve sınıflandırıcı gecikmesi değildir. Bellek native RSS/private olarak ayrı tutulur. Aday cache 4 MiB/1024; grup hazırlığı geçicidir.

## Sonraki deney

P94 stages identify remaining work. Inspect search/provider allocation and descriptor/feature-sort costs. Implement one measured hypothesis in P95; preserve every candidate, score, gate and ID. Reuse exact oracles. Do not modify P93/P94.

BPE karşısında genel üstünlük hâlâ gösterilmedi. P93 önceki oturumunda P92'ye göre sürekli sıcak oranı 1.116, panel tekrar 1.014; P93/BPE süre oranı 7.873. Bu sayılar P93 oturumuna aittir; P94 profiler sürelerinden üretilmedi. Tekrar kullanılan geliştirme verisinin küçük F1 farkı bağımsız doğruluk üstünlüğü değildir.

Makbuz P93 hashlerini, protokol ve tanı kaynaklarını doğrular. Eski deneyler korundu; kullanıcı aynı kapsam için açık onay verdi.
