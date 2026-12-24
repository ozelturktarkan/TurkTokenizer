# P117 — Hedef başına izinli kural listesi

**Mühendislik PASS. İlk ve sıcak süre için ön kayıtlı yerel kazanç koşulları birlikte geçti.**
P116'nın sabit ek planı iki kolda da açık. Ek müdahale yalnız her arama/hedef içinde izinli kural listeleridir; hedefler arasında cevap veya liste saklanmıyor. 4 MiB/1024 kayıt cache, kurallar, adaylar, bütçe, sıralama, skor/ID/f32 ve temsil korundu.

## Uygulama

Her arama 26 sınıf ve bilinmeyen sınıf için boş slotlarla başlıyor. Liste yalnız sınıfa gerçekten ilk erişildiğinde, değişmeyen surface::classes ve PROPN/quote/NoQuote kontrolünden sonra hazırlanıyor. Üyelik ve sıra donmuş by_class ve ROW.mids üzerinden; tekrarlar korunuyor. Aynı aramadaki sonraki sınıf ziyaretleri listeyi tekrar kullanıyor. Reddedilmiş mid sayısı her gerçek sınıf ziyaretinde eski skipped sayacına ekleniyor.
suffix_oracle derlemesi eski iç içe yürüyüşü ve reddedilen apply kontrollerini aynı sırada kullanıyor. Bu, yeni yolun testi diye sayılmadı: yeni yol ayrıca liste eşitliği oracle'ı ve tam çıktı/sayaç karşılaştırmasıyla doğrulandı.
Sınıf listeleri arama sonunda düşüyor. İlk sınıf kurma, listeye erişme ve bırakma maliyeti ana zamanların içinde.

## Aynı koşullardaki ölçüm

Altı taze AB/BA çift; aynı 84 gelişim metni ilk+3 tekrar; primary baseline ve candidate'da profiler/oracle/audit kapalı. BPE üç taze süreç aynı Rust sürücüsünde. Hash/stats/plan bilgisi/PID bellek zaman aralığı dışında. OS cache boşaltılmadı. Bütün çiftler korundu.
İlk ve sıcak süreç-medyan oranları ayrı; geometrik aday/referans oranı, 50.000 eşleştirilmiş bootstrap seed1172026. İlgili üst %95 sınırı <1 ise yerel kazanım. İki birincil koşul birlikte geçmeden birleşik kazanım sayılmaz.

| Kol | İlk sn | Tekrar sn | Açılış+init+ilk sn | Son Rust WS MiB | Son private MiB |
|---|---:|---:|---:|---:|---:|
| baseline | 7.09256 | 6.66819 | 8.24839 | 75.590 | 18.936 |
| candidate | 7.02264 | 6.49365 | 8.18485 | 75.527 | 18.736 |
| bpe | 0.05155 | 0.05239 | 0.44953 | 7.340 | 4.504 |

Oranlar: {"first": {"paired_ratios": [0.9882347696875501, 0.9960046944822051, 0.9685281109638939, 0.9885351003852365, 0.9833204504694905, 1.0010484626883946], "geometric_mean_ratio": 0.9875581310795187, "bootstrap95": [0.9788068263034599, 0.9951433459266106], "local_gain": true}, "warm": {"paired_ratios": [0.9730197144184651, 0.9624903618571554, 0.966916868998501, 0.9888420726547458, 0.9803657009951335, 0.9667792371877875], "geometric_mean_ratio": 0.9730270661138958, "bootstrap95": [0.966406177680705, 0.9807211956422109], "local_gain": true}, "ready_init_first": {"paired_ratios": [0.99226745959843, 0.9960645883909788, 0.9694629423670762, 0.9915625818191993, 0.9858323185873488, 1.0009951127124221], "geometric_mean_ratio": 0.9893131159486099, "bootstrap95": [0.9803597897486808, 0.9963179750394846], "local_gain": true}}

## Geçici listelerin işi ve belleği

Ayrı aday tanı sürecinin üç sıcak geçiş medyanları: {"search_plans_created": 5642, "classes_built": 128725, "class_uses": 765230, "source_rows_scanned": 3735299, "pair_elements_built": 162142, "logical_skipped_mids": 27056068, "peak_retained_list_capacity_bytes": 2976, "build_ns": 32278600, "oracle_class_checks": 0, "allowed_pair_visits": 1301854, "primary_stack_estimate_bytes": 880, "pair_element_bytes": 24}.
classes_built: ilk kullanımda gerçekten kurulan listeler; class_uses: önceden kontrol edilmiş gerçek sınıf ziyaretleri. logical_skipped_mids eski mantıksal sayaçtır; bu kadar mid yeni yolda tek tek dolaşılmadı. allowed_pair_visits gerçek apply denemelerine eşit olmalı.
peak_retained_list_capacity_bytes tek aramada tutulan Vec kapasitelerinin en yüksek toplamıdır; allocator ek yükü ve realloc anındaki geçici çift tahsis dahil toplam RAM değildir. Primary stack hesaplaması audit-only alanı dışlar. build_ns liste kurma ve bu aradaki tanı muhasebesini içerir; saf kurucu zamanı değildir. Erişim/son bırakma ayrıca izole edilmedi. Tanı sayaçları ana binary'de yoktur.
İki kolda değişmeden tutulan P116 ek planı: {"rows": 876, "predicates": 531, "estimated_reserved_heap_bytes": 58784, "static_cell_bytes": 56, "variant_string_capacity_bytes": 704, "extra_query_bool_elements": 531, "original_output_bool_elements": 876, "estimate_excludes_allocator_overhead": true}.
Eşleştirilmiş son native sayaç farkları medyanı: {"rss_mib": 0.55078125, "peak_rss_mib": 0.220703125, "private_commit_mib": 0.375, "peak_private_commit_mib": 0.1875, "page_faults": -426.5}.
Exe boyutları: {"baseline": 1389568, "candidate": 1392640, "profile": 1408512, "baseline_profile": 1404928, "oracle": 1397760, "suffix_oracle": 1390592}.
Native tepe sayaçları kurulumun küçük tahsislerini ayrı ayrı ayırmaz; önceki büyük init tepesi bunları örtebilir. Python sürücüsü native PID ölçümüne dahil değil. Tek sözcük ilk çağrı ölçümü results/first-query.json içinde ayrı; panelin önbelleksiz olduğu anlamına gelmez.

## Eşitlik

2.084 metin ID/wire/UTF8/unfuse;484tam audit ve P116 audit özeti eşit.396ham arama/bütçe ve cache kenarları geçti.
Yeni yolun gerçek hedeflerinde, kurulan her sınıfın izinli çift dizisi ve skipped adedi bağımsız eski iç içe döngüyle eşleşti. Gerçek2084encode allowed-info: [39642, 902102, 4722039, 26287342, 1098514, 165495829, 3264, 171538600, 902102, 7571747, 880, 24].
Eski maskenin bağımsız possible oracle'ı da korundu; 34726392 gerçek metin satır karşılaştırması. Sentetik maskeler/alltrue/allfalse/bilinmeyen sınıf/tekrar erişim/yeni arama/boş ve yinelenen mids testleri geçti.
Eski suffix_oracle yolu 48 ham arama/limit vakasında çalıştırıldı; elenen adımların eski kontrol sayısı doğrulandı.
24primary cache/filter karşılaştırması; ayrı tanı çiftinin4geçişinde tüm çalışma sayaçları P116 ile aynı. Sekiz profil ağacı tutarlı.

## Tanı süreleri

{"baseline": {"SEARCH_PREFILTER": {"inclusive_seconds": 0.1401661, "calls": 5642}, "SEARCH_API": {"inclusive_seconds": 3.8818142, "calls": 5665}, "SEARCH_RULE_LOOP": {"inclusive_seconds": 2.339614, "calls": 179293}}, "candidate": {"SEARCH_PREFILTER": {"inclusive_seconds": 0.1419738, "calls": 5642}, "SEARCH_API": {"inclusive_seconds": 3.7948209, "calls": 5665}, "SEARCH_RULE_LOOP": {"inclusive_seconds": 2.2609456, "calls": 179293}}}
Bunlar yalnız birer ayrı tanı sürecinin betimleyici medyanlarıdır. Yeni bir alt-kapsam güven aralığı veya profil yükü kabulü yapılmadı. Ana hız sonucu araçsız altı çift karşılaştırmasıdır. Kural döngüsü süresi saf apply değildir; liste hazırlama/erişim de bu kapsamda bulunur.

## Sınırlar

Kapalı TEST kullanılmadı; yeni bağımsız morfoloji/F1/LLM başarısı veya genel BPE üstünlüğü yok. TT15940konum/77913wirebayt, BPE18310düzID/73240u32bayt; eşit LLM sözlüğü/embedding işi değiller. P21/P107/P111 konumları ve eski makbuzlar korundu; varsayılan değiştirilmedi.
P117 tek deney olarak tamamlandı. Muhalif ve kullanıcı değerlendirmesi; P118 otomatik başlatma.
