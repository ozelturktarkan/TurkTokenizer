# P162 — Mikro ID seçici pilotu tamamlandı

Kaynak referansıyla uyum; bağımsız insan doğruluğu değildir.

Model: 285353 parametre. TRAIN: 4081, doğrulama: 477.
Tam epoch: 5; seçilen epoch: 2; durma: RATIO_3.
Seçilen kayıp oranı: 1.1698. Checkpoint: safe-best.pt.

| Ölçüm | P21 | P162 |
|---|---:|---:|
| selected_correct | 21073 | 18941 |
| accepted_correct | 19295 | 16443 |
| accepted_mismatch | 174 | 159 |
| accepted_unknown | 3 | 3 |
| accepted | 19472 | 16605 |

Kazanç/kayıp: 99/2231; payda: 23119.
Süre: 452.2 sn. GPU: 47.5 MiB ayrılmış / 116.0 MiB rezerve.
P21, fiziksel ID’ler, BPE ve eski etiketler korundu. Yeni A2 yalnız seçilen modele bağlı.
Bilinmeyen hedef kök/ek veya sınır aşımı tüm örneği P21 puanına döndürür; A2 nedeniyle kabulü yine değişebilir.
Doğrulama checkpoint seçiminde kullanıldı; bağımsız test değildir. Üç TRAIN görev görünümü tek kaynaktan gelir.
Ayrıntılar: epochs.json, dataset-manifest.json, diagnostics.json, comparison.json, checks.json.
