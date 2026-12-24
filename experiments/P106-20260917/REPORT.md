# P106 — Bağlamı sabit alan adlarıyla kurma

Üretim temeli P103. P105 tanısında panel tekrarı context_build yaklaşık1.788s ve içindeki context_base1.308s ile230601 bağlam içeriyordu. Tanı ek yükü yaklaşık%9.3; bu süreler iç içe ve beklenen kazanç değildir. P104'ün küçük/karışık etkisi üretim temeline alınmadı.

Ctx anahtarı String yerine Cow<'static,str> oldu. Taze bağlamın26 benzersiz sabit alan adı statik olarak ödünç alınır; aynı değer ifadeleri aynı sırada doğrudan26 kapasiteli Vec içine yazılır. Artık yeni alan eklerken önceki tüm alanları aramaz. Dinamik binary/JSON/transition-map anahtarları owned kalır; sonraki put işlemleri eski ilk-eşleşme davranışını korur. Başlangıçtaki statik feature anahtarları da otomatik olarak paylaşılabilir. Val, kural koşulları, sayısal hesaplar ve f32 değişmedi. Tip uyarlamaları ve kaynak kapsamı results/source-scope.json içindedir.

P103 rule_context.rs byte-for-byte tanı kopyası ile 1357408 tam bağlam, bütün26 alanı/sırası/değeri dahil eşit. Yeni anahtarların 35292608 adedi borrowed, 0 adedi owned; eski kurucuda 35292608 owned anahtar. Sentetik kontroller: {'value_and_json': 256, 'wire_roundtrip': 256, 'hash': 512, 'order': 256, 'dynamic_lifetime': 256}. Eşitlik, Hash/Ord, tekrar anahtar güncelleme, kaynak String düşürüldükten sonra dinamik anahtar ömrü, JSON ve binary roundtrip kapsanır.

Tanıdaki anahtar kapasitesi toplamı eski 561966912B, yeni 0B; dış Vec kapasite byte toplamı eski 2432475136, yeni 1976386048. Bunlar üretilen her bağlam üzerinden toplamdır; aynı anda yaşayan RAM veya tahsis çağrısı sayısı değildir. Değerlerin belleği bu sayaçlara dahil değildir. Gerçek süreç belleği ayrıca ölçülmüştür.

86 raw/288 bütçe/86 aday/32 edge, arama iş sayaçlarıyla birlikte referansa ve eski gold'a eşit. Normal2084 encode-only/full ID/wire/UTF8/P84 açılım;484 tam aday/puan/karar;48smoke/56cache audit;444bağlam/bütçe/6clear/1100tahliye ve Send+Sync geçti. Donmuş sınıflandırıcı olasılıkları1e-5 içinde. Kapalı TEST kullanılmadı; veri geliştirme/regresyondur.

| Kol (baseline=P103) | İlk 3 sıcak ms | Son 6 sıcak ms | Yükleme+ilk sn |
|---|---:|---:|---:|
| baseline | 47.822 | 46.600 | 1.682 |
| fast | 46.696 | 46.336 | 1.640 |
| bpe | 8.135 | 8.223 | 0.141 |

3 taze süreç/kol, seri/dönüşümlü;ilk+20sıcak;erken9 ve son18 gözlem. Ortak Python/NumPy başlangıcı dışarıda;OS cache temizlenmedi. Tanı ikilisi ölçüme dahil edilmedi.
P103/P106 sıcak hız oranı 1.006;P106/BPE süre oranı 5.635.
84metin ilk/tekrar P103 10.391/10.282s;P106 9.562/9.443s. Tekrar hız oranı 1.089.

14metin native sıcak RSS/private P103 39.426/11.074MiB;P106 39.344/10.930MiB.
84tekrar native RSS/private P103 76.992/17.906MiB;P106 77.988/19.043MiB. Host ölçümleri ayrı ham alanlardadır.

69 ölçümde candidate cache istatistik/payload eşitliği: True; mevcut4MiB/1024 sınırı ve muhasebesi aynı. Panel15940konum/77913byte,14metin755konum/3850byte;BPE14metin798konum/3192byte. Daha az konum daha az byte veya yüksek doğruluk demek değildir. Genel ve bağımsız BPE üstünlüğü kanıtlanmadı; defaultP21 ve eski makbuzlar korundu.

Assess P106 static context keys and direct initialization against P103 on cold/warm/panel/memory, not only allocation totals. Keep only measured useful changes, with P103 fallback. P105 identified context construction and transitions as substantial costs; if context remains dominant, inspect repeated phonetic normalization inside the same context without changing Unicode behavior. Preserve every field/candidate/score/ID/f32 and closed TEST; independent overall BPE superiority unproven. Continue through completion controller.
Gerçek bitiş completion controller ile aynı göreve devam olayı üretir;teslim kanıtı events/P106-20260917.json. Heartbeat PAUSED; yeniden kapsam onayı gerekmez.
