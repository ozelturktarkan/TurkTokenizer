# P115 — 4 MiB referansta aramanın iç maliyeti

**Mühendislik kontrolleri PASS. Ön kayıtlı iki ölçüm yükü koşulu geçti; süre dağılımı bu yerel tanı için kullanılabilir.**
Bu deney arama optimizasyonu değildir; hiçbir kural, aday, skor veya arama sınırı değiştirilmedi.

## Ölçüm ve yük sınırı

P113 kaynaklarına 15 geri alınabilir tanı eki; dokuz yeni kapsam, sabit yığın/RAII ve aynı 4 MiB / 1.024 kayıt sınırı. Aynı güncel kaynak aynı derleyici/optimizasyonla iki kola derlendi: baseline'da candidate_profile kapalı, profile'da açık. P111 indeksi iki kolda aynı SHA ile doğrulanıyor.
Altı taze süreç çifti AB/BA; her süreçte özgün sıradaki 84 metin, ilk geçiş + üç tekrar. OS dosya önbelleği temizlenmedi. Çıktı hashleri, stats/reset/snapshot ve native bellek okumaları zaman aralığı dışında.
Birincil yük koşulu: hem ilk RPC süresinin hem sıcak süreç-içi medyanın eşleştirilmiş bootstrap %95 üst sınırı <=1.05. 50.000 örnek, seed1152026; bütün altı çift korunur.
{
  "first": {
    "paired_ratios": [
      1.0109741456716035,
      1.009279859192888,
      1.0153854272968836,
      1.023251096072194,
      1.0307061138239921,
      1.0267129905138777
    ],
    "geometric_mean_ratio": 1.0193534214458018,
    "bootstrap95": [
      1.013178758396619,
      1.0256518946284616
    ],
    "within_five_percent": true
  },
  "warm": {
    "paired_ratios": [
      1.020020012151562,
      1.022290286661332,
      1.0285115734114647,
      1.0282306134765902,
      1.025726096959459,
      1.013370775151383
    ],
    "geometric_mean_ratio": 1.0230112352341287,
    "bootstrap95": [
      1.018473044816842,
      1.0269511243237017
    ],
    "within_five_percent": true
  }
}

Bir bütün olarak yük sınırının geçmesi, her küçük kapsamın ayrı hata sınırını garanti etmez. Ölçüm defteri maliyeti sürelerde bulunur; tahmini düzeltme çıkarılmaz. Aynı deney içinde kapsamlar seyreltilip kabul sonucu yeniden aranmadı.

## 84 metin süreleri ve native bellek

| Kol | İlk sn | Tekrar sn | Son Rust WS MiB |
|---|---:|---:|---:|
| baseline | 6.9091 | 6.2860 | 75.518 |
| profile | 7.0301 | 6.4360 | 75.645 |
| bpe | 0.0474 | 0.0478 | 7.270 |

Bellek anlık native PID sayacıdır; profiler durum/snapshot tahsisleri dahil olabilir. Sabit thread-local durum 1768 bayt; bu değer toplam RAM maliyeti değildir. Dosya/sayfa bazlı bellek tanısı tekrarlanmadı. Python dış sürücünün belleği Rust PID sayacına dahil değildir.

## Arama kapsamları — sıcak süreç medyanları

| Kapsam | Dahil sn | Arama içindeki dahil pay | Kendi sn | Arama içindeki kendi pay | Çağrı |
|---|---:|---:|---:|---:|---:|
| SEED_FETCH | 0.176808 | 4.68% | 0.176808 | 4.68% | 5642 |
| SEARCH_PREFILTER | 0.323086 | 8.57% | 0.323086 | 8.57% | 5642 |
| SEARCH_SEED_ALLOWED | 0.049239 | 1.31% | 0.049239 | 1.31% | 53063 |
| SEARCH_INITIAL_STATE | 0.034480 | 0.91% | 0.034480 | 0.91% | 25900 |
| SEARCH_STATE_VISIT | 0.388440 | 10.28% | 0.388440 | 10.28% | 183493 |
| SEARCH_FINAL_CHECK | 0.078617 | 2.08% | 0.078617 | 2.08% | 45461 |
| SEARCH_RULE_LOOP | 2.158619 | 57.17% | 1.929333 | 51.12% | 179293 |
| SEARCH_CHILDREN_PUSH | 0.228862 | 6.06% | 0.228862 | 6.06% | 153625 |
| SEARCH_FOUND_INSERT | 0.004438 | 0.12% | 0.004438 | 0.12% | 17288 |
| SEARCH_RESULT_SORT | 0.002086 | 0.06% | 0.002086 | 0.06% | 5642 |
| ANALYSIS_RECORD_BUILD | 0.322503 | 8.55% | 0.322503 | 8.55% | 17288 |
| SEARCH_OUTPUT_JSON | 0.052773 | 1.40% | 0.052773 | 1.40% | 5642 |
| SEARCH_API | 3.774130 | 100.00% | 0.168996 | 4.47% | 5665 |

Yüzdelerin paydası SEARCH_API süresidir; bütün program veya faz1 değildir. SEARCH_CHILDREN_PUSH, SEARCH_RULE_LOOP'un içindedir; dahil payları TOPLANMAZ. SEARCH_API satırı bütün kapsamı içerir. Ayrı medyanlar tabloda tam toplamsal olmayabilir; her ham geçişte kendi süreleri toplamı kök süreye ve kaydedilen ebeveyn-çocuk denklemlerine tam eşittir.

- PREFILTER: mevcut suffix maskesi çağrısı.
- SEED_ALLOWED / INITIAL_STATE: bir sözlük başlangıcının uygunluk kontrolü / ilk arama durumunun kurulması.
- STATE_VISIT: stack.pop sonrasında seen anahtarı/ekleme, yinelenen durum kontrolü, ziyaret/bütçe kontrolü, node_reuse. Pop işlemi ve döngü sonundaki durum yıkımı bu kapsama dahil değil.
- FINAL_CHECK: mevcut final_ok çağrısı.
- RULE_LOOP: surface_node, sınıf/kural yönlendirmesi, mevcut ön filtre ve rules::apply çağrıları, children ve max_stack güncellemesi. **Kendi süresi de saf rules::apply değildir.**
- CHILDREN_PUSH: children oluşturma ve stack.extend; RULE_LOOP'un çocuğu.
- FOUND_INSERT: sonuç haritasına ekleme çağrısı; benzersiz nihai analiz sayısıyla aynı sayaç değildir.
- RESULT_SORT: sort_by; önceki toplama ve sonraki yıkım başka kapsamda kalır.

Ön kayıtlı yerel çoğunluk: yalnız yeni eklenen doğrudan SEARCH_API alt kapsamlarından biri, altı sürecin hepsinde sıcak dahil süre payı >%50 ise ve yük koşulu geçtiyse ilan edilir. Sağlayan kapsamlar: ['SEARCH_RULE_LOOP']. Bu bir optimizasyon kazancı veya nedenleri ayrıştırılmış CPU profili değildir.

## Doğrulama

2.084 dokümanda fiziksel ID/wire/UTF-8/geri açma; 484 tam audit ve P113 audit özeti eşit. 396 normal ham arama/limit çıktısı ve iş sayaçları referansla eşit.
32 küçük rawsearch testi tanı sürümündeki explicit ROOT altında çalıştı; boş/raw/normal/sıfır/tiny-budget/step-limit yolları kontrol edildi. Üst sınırı aşan limit reddedildi ve açık guard kalmadı. Bu sentetik kökte ROOT→SEARCH_API ağacı kullanıldı; encode cache çağrı denklemleri uygulanmadı. Aynı yardımcı ölçülen encode akışında hiç kullanılmadı.
Altı profiler testi: deterministik yığın muhasebesi, erken None/Err, yanlış sıralama/negatif self/aktif reset ve continue/break/child kapanışı.
24 ana profil geçişinde bütün ağaç ve çağrı denklemleri; mevcut baseline ile cache eşitliği; P113'ün aynı geçiş konumundaki iş sayaçları ve cache durumuyla eşitlik geçti. SEED_ALLOWED sayısı bütçe erken keserse seed_entries'den küçük olabilir; STATE_VISIT yinelenen durumları içerir; bulunan kayıt ekleme sayısı nihai benzersiz analiz sayısıyla karıştırılmaz.

## Korunan sınırlar

P21 kararlı sürüm, P107 araştırma temeli, P111 bellek adayı ve bütün eski makbuzlar korundu. Kapalı TEST açılmadı. Yeni bağımsız morfoloji/F1/LLM başarısı veya intrinsik arama hızlanması iddiası yok.
BPE aynı yerel Rust hostunda morfoloji açılmadan üç taze süreçte ölçüldü ve frozen BPE32k ID/decode eşitliği doğrulandı. TT15.940 konum/77.913 bayt birleşik sözcük-şablon; BPE18.310 ID/73.240 bayt u32. Bunlar eşit düz LLM sözlüğü/embedding işi değildir; genel BPE üstünlüğü gösterilmedi.
Tek P115 tamamlandı; Muhalif incelemesi ve kullanıcı değerlendirmesi sonrası bekle. P116 otomatik başlatma.
