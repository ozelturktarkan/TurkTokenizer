# P110 — Rust bellek kaynağı tanısı

P109 ölçer fikstüründe Windows venv launcher/yorumlayıcı PID farkı nedeniyle Rust ölçümü başlamadan başarısız oldu. P110 aynı yetkili tanı deneyinin yalnız bu kontrolü düzeltilmiş tekrarıdır. P109 dosyaları/başarısız olay korunur ve doğrulanır; başarısız koşudan bellek sonucu alınmadı.

Önceden yazılan ana hipotez üç süreçte de desteklendi.

P108 fast.exe aynı dosyadan çalıştırıldı; kaynak, binary, modeller, aday/puan/ID/f32 ve kararlı P21 değiştirilmedi. Python gözlemci ayrı süreçtir; aşağıdaki sayaçlar yalnız Rust PID'sine aittir.

## Üç taze süreçte altı ölçüm noktasının medyanı (MiB)

| Aşama | Working set | Private commit | Private working set | MEM_PRIVATE resident | MEM_MAPPED resident | MEM_IMAGE resident | P81 dosya resident |
|---|---:|---:|---:|---:|---:|---:|---:|
| Hazır | 6.473 | 3.363 | 2.801 | 2.609 | 0.301 | 3.531 | 0.004 |
| Model açıldı | 10.945 | 7.613 | 6.863 | 6.672 | 0.355 | 3.887 | 0.059 |
| İlk 84 metin | 77.535 | 18.520 | 16.914 | 16.723 | 56.234 | 4.547 | 55.938 |
| 84 metin tekrar | 77.453 | 18.332 | 16.832 | 16.641 | 56.234 | 4.547 | 55.938 |
| Aday cache temizlendi | 69.664 | 10.367 | 9.043 | 8.852 | 56.234 | 4.547 | 55.938 |
| 84 metin yeniden | 76.711 | 17.461 | 16.090 | 15.898 | 56.234 | 4.547 | 55.938 |

Yıldızlı aşama varsa en az bir snapshot güvenilirlik koşulunu geçmemiştir; medyanı yorum için kesin kabul etmeyin. Süreç bazındaki güvenilirlik summary.json içinde kayıtlıdır.

Working set resident sanal sayfaları sayar. Private commit aynı ölçü değildir; birbirinden çıkarılarak dosya belleği hesaplanmadı. P81 sütunu mapped toplamının alt kümesidir; private working set de ayrı Shared=0 boyutudur. Medyan sütunları ayrı hesaplandı; toplamları tam tutmak zorunda değildir.

## Ön kayıtlı karar

Init→first84 için her süreçte ΔWS en az4MiB, iki snapshot güvenilir olmalı. Hata payı iki snapshot tolerans toplamıdır. Model-mapped delta eksi hata payı, (ΔWS+hata payı)/2 değerini üç süreçte de geçerse destek. MEM_PRIVATE delta aynı koşulu üçünde de geçerse karşı sonuç. İki ölçüt aynı anda geçerse (başka bölgelerdeki küçülmenin net artışı maskelemesi) dahil diğer durumlar belirsiz.

[
  {
    "run": 0,
    "delta_bytes": {
      "working_set": 69865472.0,
      "private_commit": 11051008.0,
      "private_working_set": 10579968.0,
      "scanned_resident": 69865472,
      "shared0_resident": 10579968,
      "private_region_resident": 10579968,
      "mapped_region_resident": 58593280,
      "image_region_resident": 692224,
      "mapped_model_resident": 58593280,
      "unresolved_mapped_resident": 0
    },
    "error_budget_bytes": 2675343.3600000003,
    "eligible": true,
    "cancellation_ambiguity": false,
    "mapped_model_fraction": 0.8386586152312834,
    "support": true,
    "contrary": false
  },
  {
    "run": 1,
    "delta_bytes": {
      "working_set": 69693440.0,
      "private_commit": 11440128.0,
      "private_working_set": 10407936.0,
      "scanned_resident": 69693440,
      "shared0_resident": 10407936,
      "private_region_resident": 10407936,
      "mapped_region_resident": 58593280,
      "image_region_resident": 692224,
      "mapped_model_resident": 58593280,
      "unresolved_mapped_resident": 0
    },
    "error_budget_bytes": 2671984.64,
    "eligible": true,
    "cancellation_ambiguity": false,
    "mapped_model_fraction": 0.8407287687334705,
    "support": true,
    "contrary": false
  },
  {
    "run": 2,
    "delta_bytes": {
      "working_set": 69824512.0,
      "private_commit": 11489280.0,
      "private_working_set": 10539008.0,
      "scanned_resident": 69824512,
      "shared0_resident": 10539008,
      "private_region_resident": 10539008,
      "mapped_region_resident": 58593280,
      "image_region_resident": 692224,
      "mapped_model_resident": 58593280,
      "unresolved_mapped_resident": 0
    },
    "error_budget_bytes": 2674606.08,
    "eligible": true,
    "cancellation_ambiguity": false,
    "mapped_model_fraction": 0.839150583680413,
    "support": true,
    "contrary": false
  }
]

## Dosya düzeyi (resident sanal sayfalar)

| P81 dosyası | Init MiB | Tekrar84 MiB | View sayısı (üç süreç) |
|---|---:|---:|---|
| codec\lookup.bin | 0.004 | 11.840 | [1, 1, 1] |
| lex\name_readings.bin | 0.004 | 9.141 | [1, 1, 1] |
| lex\lexemes.bin | 0.004 | 8.293 | [1, 1, 1] |
| freq\words.bin | 0.004 | 6.133 | [1, 1, 1] |
| projection.bin | 0.004 | 5.176 | [1, 1, 1] |
| freq\paths.bin | 0.004 | 4.629 | [1, 1, 1] |
| lex\replay_lexemes.bin | 0.004 | 3.633 | [1, 1, 1] |
| codec\surfaces.bin | 0.008 | 2.656 | [2, 2, 2] |
| lex\lex_seed_index.bin | 0.004 | 2.320 | [1, 1, 1] |
| lex\lex_by_stem.bin | 0.004 | 2.051 | [1, 1, 1] |
| surface\compound-ids.bin | 0.004 | 0.051 | [1, 1, 1] |
| surface\surface-licenses.bin | 0.004 | 0.008 | [1, 1, 1] |
| lex\bound_seeds.bin | 0.004 | 0.004 | [1, 1, 1] |
| lex\lex_entries.bin | 0.004 | 0.004 | [1, 1, 1] |

Bir dosyanın birden fazla sanal görünümü aynı fiziksel sayfaları paylaşabilir. Bu tablo tekil fiziksel RAM veya PSS toplamı değildir; iki view iki fiziksel kopya sayılmaz.

## Doğrulama ve kapsam

{
  "input_receipt": "PASS",
  "observer_fixture": "PASS",
  "raw_reaggregation_snapshots": 19,
  "wire_equal_passes": 9,
  "roundtrip_documents": 84,
  "all_18_snapshots_reliable": true,
  "ex2_all_available": true,
  "max_resident_residual_bytes": 32768.0,
  "max_ws_drift_bytes": 0,
  "max_private_ws_residual_bytes": 32768.0
}

Sentetik fixture: dokunulmuş özel tahsis; aynı dosyanın iki dokunulmuş read-only view'ı; dokunulmamış büyük mapping. Gerçek motor belleğini okumadan VirtualQueryEx/QueryWorkingSetEx kullanıldı; Valid/Shared maskeleri ve EX2 desteklendiğinde private working set tutarlılığı sınandı. 19 ham sayfa kaydı tekrar toplandı. 9 panel geçişinde eski wire hash'i korundu; ayrı süreçte84 metin geri çözüldü. Ölçüm süreçlerinde decode yapılmadı.

Aday cache temizliğinin süreç bazında sonuçları summary.json içindedir. Cache temizleme, allocator veya OS working set boşaltma talimatı değildir. Nesne canlılığı/heap analizi yapılmadı. Dış gözlemci taramaları atomik değildir; önce/sonra toleransları bu nedenle kayıtlıdır.

Bu deneyde BPE kolu veya sınıflandırıcı çalıştırılmadı; bellek azaltma uygulanmadı ve hız/kalite kazancı iddia edilmez. Python'un tüm uygulama üzerindeki maliyeti bu Rust PID ölçümüne dahil değildir. Kapalı TEST açılmadı. Sonraki deneyi otomatik başlatma.
