# P114 — Aynı Rust ikilisiyle 4 ve 8 MiB aday önbelleği

**Mühendislik kontrolleri PASS. Yerel kapasite etkisi desteklendi: False.**
Arama algoritması değişmedi. Bu deney, önbellek kapasitesinin yeniden hesaplanan iş miktarına ve süreye etkisini ölçtü.

## Müdahale ve yöntem

P113 referans ikilisi iki kolda bit düzeyinde aynı. Yalnız mevcut çalışma zamanı argümanı 4.194.304 → 8.388.608 bayt. 1.024 kayıt sınırı, kayıt çıkarma politikası, P111 lookup indeksi, sözlük/model, arama sınırları, puanlar, ID ve f32 işlemleri aynı.
Altı taze süreç çifti AB/BA sırasıyla; her süreçte özgün sıradaki aynı 84 metin, ilk geçiş ve üç tekrar. İlk geçiş boş aday önbelleğiyle başlar, ancak geçişin içinde önbellek kullanabilir. Sıcak geçiş de bütün isteklerin önbelleğe isabet ettiği anlamına gelmez.
Süre ve miss için önce süreç içindeki üç tekrarın medyanı, sonra süreçler arası özet alındı. Her geçiş ham sonuçlarda saklandı; tekrar sayaçlarının aynı olması şart koşulmadı. İşletim sistemi dosya önbelleği temizlenmedi. Hash, sayaç ve bellek okuma işlemleri zaman aralığı dışında.

## Süre ve bellek medyanları

| Kol | İlk 84 sn | Tekrar 84 sn | Tekrar provider miss | Son Rust WS MiB | Son private commit MiB |
|---|---:|---:|---:|---:|---:|
| 4 | 6.9728 | 6.3618 | 5665.0 | 76.230 | 19.402 |
| 8 | 6.7474 | 6.1983 | 5266.0 | 79.652 | 22.816 |
| bpe | 0.0476 | 0.0494 | None | 7.273 | 4.430 |

BPE aynı yerel Rust hostunda morfoloji açılmadan üç taze süreçte ölçüldü. ID/geri dönüş eşitliği donmuş BPE32k ile doğrulandı.
TürkTokenizer 15.940 konum / 77.913 bayt birleşik sözcük-şablon çıktısı; BPE 18.310 ID / 73.240 bayt u32 çıktısı üretir. Bunlar eşit düz LLM sözlüğü/embedding işi değildir. Yeni F1 veya LLM ölçümü yok.

## Ön kayıtlı karar

Yerel kapasite etkisi için altı çiftin tamamında sıcak miss medyanı azalmalı ve sıcak süre oranı bootstrap %95 üst sınırı 1'in altında olmalıydı. Bu koşul: False.
Sıcak 8/4 oranı: {"paired_ratios": [0.9616263286183422, 0.9714127968411722, 0.9872330446804302, 1.0955867891043929, 0.9163021610725816, 0.973551084841414], "geometric_mean_ratio": 0.9828313824833389, "bootstrap95": [0.9459987796001011, 1.0323895782589032], "classification": "unresolved"}
İlk geçiş oranı: {"paired_ratios": [0.9763311913445346, 0.9682281896259003, 0.9635851462443419, 0.7602518604205855, 1.009794059765235, 0.9799281094539757], "geometric_mean_ratio": 0.9389480919669234, "bootstrap95": [0.8601859115018972, 0.9897839662990565], "classification": "improved"}
Hazır olma + init + ilk geçiş oranı: {"paired_ratios": [0.9802267198464676, 0.9739595547910044, 0.9698244964652406, 0.7885449561959347, 1.009558426387937, 0.982743471073163], "geometric_mean_ratio": 0.9476757814266352, "bootstrap95": [0.8779906102957128, 0.9919562020953399], "classification": "improved"}
50.000 eşleştirilmiş bootstrap örneği, seed1142026. Bu altı yerel çifte ait betimleyici aralıklar bağımsız genel hız kanıtı değildir.

| Çift | 4 MiB miss medyanı | 8 MiB miss medyanı | Azalma |
|---|---:|---:|---:|
| 0 | 5665 | 5266 | 7.04% |
| 1 | 5665 | 5266 | 7.04% |
| 2 | 5665 | 5266 | 7.04% |
| 3 | 5665 | 5266 | 7.04% |
| 4 | 5665 | 5266 | 7.04% |
| 5 | 5665 | 5266 | 7.04% |

Miss azalması ve süre azalması birlikte kapasitenin bu panelde tekrar işi azaltma etkisini destekler. Sabit 4 MiB'de sıkıştırılmış adayların aynı kazancı sağlayacağı kanıtlanmaz; temsil/çözme maliyeti ve 1.024 kayıt sınırı ayrıca kalır. Destek çıkmazsa yalnız bu 4→8 MiB müdahalesi, ortak 1.024 sınırı altında desteklenmemiş olur.

## Gerçek native bellek bedeli

8 MiB bir önbellek yük bütçesidir; gerçek RAM farkı 4 MiB varsayılmadı. Rust PID working set, private commit ve süreç tepe sayaçları ayrı okunur. Python dış sürücünün belleği bu PID'ye dahil değildir. Sayfa bazlı resident dosya muhasebesi burada tekrarlanmadı.

| Çift | ΔWS MiB | ΔPrivate commit MiB | ΔPeak WS MiB | ΔPeak private commit MiB |
|---|---:|---:|---:|---:|
| 0 | +1.605 | +1.051 | +3.910 | +3.684 |
| 1 | +5.066 | +5.152 | +4.387 | +4.652 |
| 2 | +3.684 | +4.004 | +3.848 | +4.016 |
| 3 | +4.477 | +4.734 | +4.336 | +4.254 |
| 4 | +2.582 | +2.367 | +3.777 | +3.926 |
| 5 | +4.039 | +3.965 | +4.039 | +3.965 |

Δ = 8−4, üçüncü tekrar sonu. Eşleştirilmiş farkların medyanı: {"rss_mib": 3.861328125, "private_commit_mib": 3.984375, "peak_rss_mib": 3.974609375, "peak_private_commit_mib": 3.990234375}.
Tek tek kol medyanlarının farkı, bu eşleştirilmiş medyanla karıştırılmamalı. Ready/init/ilk/her tekrar bellek değerleri ham dosyalarda.

## Ayrı tanı süreçleri

Üç taze tanı süreci/kapasite, aynı P113 profile ikilisi. Süreleri ana hız kararına dahil edilmedi. 24 tanı geçişinde sayaç ağacı ve önbellek denklemleri geçti; aynı kapasite ve geçiş sırasında ana süreçlerle tam önbellek/çıktı eşitliği doğrulandı.
Sıcak iş sayaçları:
{
  "4": {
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
  },
  "8": {
    "cache_evictions": 5266,
    "cache_insertions": 5266,
    "final_paths": 18458,
    "hypotheses_before_filter": 19531,
    "native_analyses": 16036,
    "oversize_skips": 0,
    "prepared_fast_hits": 3160,
    "provider_misses": 5266,
    "replay_allowed_entries": 0,
    "replay_analyses": 18690,
    "replay_expansions": 0,
    "replay_replay_steps": 40166,
    "replay_rule_attempts": 40166,
    "replay_rule_passes": 39063,
    "replay_seed_entries": 0,
    "replay_visited": 0,
    "search_allowed_entries": 24020,
    "search_analyses": 16036,
    "search_expansions": 169750,
    "search_replay_steps": 0,
    "search_rule_attempts": 1243195,
    "search_rule_passes": 145976,
    "search_seed_entries": 49239,
    "search_visited": 169750,
    "serialized_hits": 0
  }
}

Tanı kayıtlarındaki phase1 çıkarma sayısı doğrudan sayaçtır. Toplam çıkarma = eklenen + başlangıç kayıtları − son kayıtlar; phase2 sayısı toplamdan phase1 çıkarılarak kaynak akışıyla hesaplanmıştır.
İki kapasitede miss olan sözcük kümeleri değişebilir. Ortalama arama süresi/miss kıyası, aynı aramanın veya arama algoritmasının hızlandığı kanıtı olarak kullanılmaz. Bu deney hiçbir arama kodunu değiştirmedi.

## Koruma ve doğrulama

8 MiB adayında 2.084 dokümanda fiziksel ID/wire/UTF-8/geri açma eşitliği; 484 tam audit 4 MiB aynı ikiliyle eşit, audit özeti P113 ile aynı. Cache sınırı/bağlam/oversize/1024 kayıt kontrollerine 8 MiB eklendi. Referans 84 çıktı akışı özgün P113 ile aynı.
Ön kayıtlı dosyalar, iki eski makbuz ve model/indeks özetleri tekrar doğrulandı. Kapalı TEST açılmadı; yeni bağımsız doğruluk iddiası yok. Kararlı P21, araştırma temeli P107, aday P108 ve bellek adayı P111 korunuyor.
Tek P114 tamamlandı. Muhalif incelemesi ve kullanıcı değerlendirmesi sonrası yönlendirme bekle; P115 otomatik başlatma.
