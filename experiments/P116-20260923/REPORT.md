# P116 — Değişmeyen ek ön filtresi planı

**Mühendislik PASS. İlk ve sıcak süre için birlikte yerel kazanç koşulu sağlanmadı; kısmi veya belirsiz sonucu genel kazanç saymayın.**
Bu deneyde ilk aramada yapılan maske işi değişti; sözcük cevapları için yeni önbellek eklenmedi. P115 kaynaklarında yalnız suffix_filter, yeni suffix_plan ve gözlem RPC'leri değişti. Kurallar, adaylar, sıra, bütçe, puanlar, fiziksel ID, f32, temsil ve 4 MiB/1024 giriş önbelleği korundu.

## Uygulama

Bütün ROW sırası korunuyor. Boş ek/TAM_IMP/COP_PRESENT satırları koşulsuz doğru; diğer satırlar (ek metni, VERB ve sonu a/e koşulu) ile gruplandı. Dört progressive varyantı bir kez hazırlanıyor. Her hedef için yerel grup değerleri hesaplanıp eski uzunluktaki maskeye açılıyor. contains anlamı korunuyor. OnceLock içinde hedef metin veya hedef cevabı tutulmuyor.
Plan ilk gerçek maske çağrısında kuruluyor; önceki init veya gözlem çağrıları onu hazırlamıyor.

## Aynı koşullardaki yerel ölçüm

Altı taze baseline/candidate çifti AB/BA; aynı 84 gelişim metni ilk+3 tekrar. Aynı compiler/flags, primary iki kolda profiler/oracle kapalı. Üç taze BPE süreci aynı Rust sürücüsünde. Hash, stats, plan inceleme, bellek okumaları süre dışında. OS cache boşaltılmadı; ilk panel kendi içinde tekrar sözcüklerden faydalanabilir. Tüm çiftler korundu.
Birincil karar: ilk ve sıcak süreç medyanında eşleştirilmiş aday/referans geometrik oranı; 50.000 bootstrap seed1162026; ilgili üst %95 sınırı <1 ise yalnız o ölçümde yerel kazanım. Açılış+init+ilk ayrıca raporlanır.

| Kol | İlk sn | Tekrar sn | Açılış+init+ilk sn | Son Rust WS MiB | Son private MiB |
|---|---:|---:|---:|---:|---:|
| baseline | 7.03116 | 6.49543 | 8.18053 | 75.891 | 18.924 |
| candidate | 6.90491 | 6.34989 | 8.04244 | 75.680 | 19.025 |
| bpe | 0.04840 | 0.04786 | 0.44387 | 7.344 | 4.504 |

Eşleştirilmiş oranlar: {"first": {"paired_ratios": [0.9765564463088877, 1.035080671682582, 0.9716922892704195, 0.9915746720676103, 0.9780563962749799, 0.9867405434299262], "geometric_mean_ratio": 0.989727035566648, "bootstrap95": [0.9768521211192199, 1.0088578057030284], "local_gain": false}, "warm": {"paired_ratios": [0.9640291121059413, 0.9949821266361283, 0.9671442858828334, 0.9979908962887398, 0.9730330584239482, 0.9789585173741207], "geometric_mean_ratio": 0.9792701738976888, "bootstrap95": [0.9695627296055366, 0.9901047647942507], "local_gain": true}, "ready_init_first": {"paired_ratios": [0.9784663992785165, 1.029449247162162, 0.9749314717288752, 0.991332723120243, 0.98035547462487, 0.9866277198959779], "geometric_mean_ratio": 0.9900266381245635, "bootstrap95": [0.9789551996074806, 1.0066077684367443], "local_gain": false}}

## Bellek ve ilk plan kurma maliyeti

Plan ayrıntıları: {"rows": 876, "predicates": 531, "estimated_reserved_heap_bytes": 58784, "static_cell_bytes": 56, "variant_string_capacity_bytes": 704, "extra_query_bool_elements": 531, "original_output_bool_elements": 876, "estimate_excludes_allocator_overhead": true}.
Heap sayısı Vec/String kapasite hesabıdır; allocator metadata/padding dahil toplam süreç maliyeti iddiası değildir. Query başına grup bool dizisi ek iş; ROW çıktısı zaten vardı. Kurucunun geçici tahsisleri kalıcı hesapta değil, ilk çağrı süresine dahildir. Süreç peak ölçümünün kapsamındadır fakat ayrıca izole edilmedi; init aşamasındaki daha büyük önceki tepe bunları örtebilir.
Altı süreç çiftinde son native sayaç farklarının medyanı: {"rss_mib": -0.306640625, "peak_rss_mib": 0.134765625, "private_commit_mib": -0.267578125, "peak_private_commit_mib": 0.107421875, "page_faults": 3078.0}.
Exe dosya boyutları: {"baseline": 1388544, "candidate": 1389568, "profile": 1404416, "baseline_profile": 1403392, "oracle": 1392640}. Exe farkı yalnız plan verisinin boyutu değildir.
Altı ek taze süreç çiftiyle tek evlerimizden çağrısı ilk planı içererek results/first-query.json içinde tutuldu; tek sözcük ölçümü genel hızlanma kanıtı değildir. Hazır/init/ilk/son/peak PID okumaları ham kayıtlarda; Python sürücü belleği native PID'ye dahil değil.

## Eşitlik

2.084 fiziksel ID/wire/UTF8/unfuse; 484 tam audit ve P115 audit özeti eşit. Oracle ayrı binary'de 2.084 encode akışının gerçek normalize edilmiş hedeflerindeki her maske bitini değişmemiş possible() ile karşılaştırdı: 39642 çağrı, 34726392 satır eşitliği.
Ayrıca doğrudan ve Rust-normalize Unicode/NUL/birleşen/astral/ek/progressive testleri; aynı ekin farklı bayrakları, TAM_IMP/COP_PRESENT/None/boş ve prefix-implication testi geçti. 396 ham çıktı/sınır durumu, cache kenarları ve profiler erken dönüş/ağaç testleri geçti.
24 primary geçişte cache durumu P115 ve iki güncel kol arasında eşit. Ayrı birer tanı sürecinde 4 geçişin bütün iş sayaçları/cache P115 ile eşit; süre ağaçları geçerli. Kapsam zamanları yalnız betimleyici, yeni bir alt-süre güven aralığı veya ölçüm yükü kabulü değildir: {"baseline": {"SEARCH_PREFILTER": {"inclusive_seconds": 0.3278621, "calls": 5642}, "SEARCH_API": {"inclusive_seconds": 3.8333946, "calls": 5665}, "SEARCH_RULE_LOOP": {"inclusive_seconds": 2.1971471, "calls": 179293}}, "candidate": {"SEARCH_PREFILTER": {"inclusive_seconds": 0.1339132, "calls": 5642}, "SEARCH_API": {"inclusive_seconds": 3.6301119, "calls": 5665}, "SEARCH_RULE_LOOP": {"inclusive_seconds": 2.1941776, "calls": 179293}}}

## Sınırlar

84 metin yeniden kullanılan geliştirme verisidir. Bağımsız doğruluk/F1/LLM iddiası yok; kapalı TEST kullanılmadı. TT15940 konum/77913 wire bayt, BPE18310 ID/73240 u32 bayt; bunlar eşit düz LLM sözlüğü/embedding işi değildir. BPE genel üstünlüğü gösterilmedi.
P21 kararlı seçim, P107 araştırma temeli, P111 bellek adayı ve eski makbuzlar değişmedi. P116 yerel adaydır; varsayılan değiştirilmedi. Tek deney tamamlandı; Muhalif ve kullanıcı değerlendirmesinden sonra bekle. P117 otomatik başlatma.
