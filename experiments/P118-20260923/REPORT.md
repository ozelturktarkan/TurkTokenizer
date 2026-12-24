# P118 — Kural uygulamasının örneklemeli maliyet tanısı
Mühendislik PASS. Ölçüm yükü kabulü: True. Sağlam yerel lider: TRANSITION; örneklem toplamının çoğunluğu: False.
P117 iki kolda aynı. Tek fark rule_sample tanı kodu; bu bir üretim hızlandırması değildir.
Altı taze AB/BA süreç çifti,84gelişim metni ilk+3tekrar;3taze BPE. Cache4MiB/1024. Python dış sürücü; yalnız RustPID belleği. Saat/RPC/snapshot kapsamı protokolde.
| Kol | İlk sn | Tekrar sn | Son WS MiB | Son private MiB |
|---|---:|---:|---:|---:|
| baseline | 6.81187 | 6.36506 | 75.213 | 18.342 |
| candidate | 6.87252 | 6.42193 | 75.488 | 18.566 |
| bpe | 0.04961 | 0.04859 | 7.336 | 4.512 |

Ölçüm yükü oranları: {"first": {"paired_ratios": [1.0112669077602672, 1.0036000711814652, 1.0197274708984194, 0.967465098141796, 1.0010216562861185, 1.0305430887684834], "geometric_mean_ratio": 1.0054085840709621, "bootstrap95": [0.9879885260072409, 1.0195654811671004], "local_gain": false}, "warm": {"paired_ratios": [1.0127513475690415, 1.0214439707161274, 1.010033410137133, 1.0113640499078, 1.0260085849077962, 1.00154454614871], "geometric_mean_ratio": 1.0138265243228597, "bootstrap95": [1.0076649207142319, 1.0202912337178838], "local_gain": false}, "ready_init_first": {"paired_ratios": [1.0101169610604168, 0.9919540443105495, 1.0167654223034512, 0.9735372131211869, 1.0008490241041659, 1.0259105169393887], "geometric_mean_ratio": 1.0030419548197305, "bootstrap95": [0.9886640860258348, 1.016019566579816], "local_gain": false}}.
Ön kayıtlı kabul: ilk ve sıcak örneklem/referans üst95<=1.05;50.000 eşleştirilmiş bootstrap seed1182026. Başarısız kabulde aşama süreleri geçicidir, ölçüm tekrarlanıp eşik kovalanmaz.
## Örneklenen apply maliyeti
Aşağıdaki paylar seçilmiş apply çağrılarının toplam süresi içindedir; tüm SEARCH veya tüm tokenize süresinin payı değildir. Sıfırla sonuçlanan denemeler ve erken dönüşler toplamda kalır. İşlem başına üç sıcak geçiş toplanıp altı sürecin medyanı verilir.
| Aşama | Örneklem toplamındaki payın medyanı | Süreç başına en az çağrı |
|---|---:|---:|
| TRANSITION | 32.14% | 30476 |
| CONTEXT | 13.34% | 4397 |
| CHANGED | 7.91% | 17547 |
| TEXT | 5.69% | 17547 |
| NEXT_OK | 4.78% | 4662 |
| LOCAL_CHECK | 3.41% | 4397 |
| PREFIX | 2.62% | 17547 |
| ROW_SURFACE | 2.09% | 17547 |
| LICENSE_GUARD | 0.59% | 4609 |
| STEP_BUILD | 0.59% | 3535 |

Örneklem paydası dışına ekstrapolasyon veya eski profil ağacına ekleme yapılmadı. Kalıntı payı işlem bazında summary.json içindedir; destructor/diğer iş/ölçüm muhasebesi içerir. Küçük aşamalar saat maliyetinden etkilenebilir; toplam5% kabul aşama hassasiyet sınırı değildir. Hiçbir tahmini saat düzeltmesi uygulanmadı.
Örnek seçimi ordinalhash1/128; tüm aşamalar aynı örneği takip eder. Seedler önceden sabit.24ana+4ayrı tanı geçişinde attempt/workcount,terminal,erken dönüş,hata,stage çağrıları ve bağımsız NumPy seçim/xor doğrulaması geçti. Gerçek veri aborted0.
2084fizikselID/wire/UTF8/unfuse,484audit,396raw/bütçe/cache,mask/list/suffixoracle,48samplervakası veRustbirimtestleri PASS. Aday/kurallar/sıra/bütçe/skor/ID/f32 değişmedi.
BPE ile ölçüm aynı paneldedir; TT15940konum/77913wirebayt,BPE18310düzID/73240u32bayt eşit LLM işi değildir. Genel BPE üstünlüğü veya yeni bağımsız doğruluk iddiası yok; kapalı TEST kullanılmadı.
Sonraki adım: Muhalif incelemesi ve kullanıcının bu turdaki açık optimizasyon isteği kapsamında yeni klasörde tek somut değişiklik.
