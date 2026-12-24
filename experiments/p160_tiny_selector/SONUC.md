# P160-R1 — Kayıtlı modelin değerlendirmesi tamamlandı

Yeniden kullanılan DEV/regresyon sonucu; bağımsız test değildir.

Parametre: 237849; TRAIN: 2048; adım: 512. Kaynak tutarlılığı filtresi insan doğrulaması değildir.

| Ölçüm | P21 | P160 |
|---|---:|---:|
| selected_correct | 21073 | 20978 |
| accepted_correct | 19295 | 18972 |
| accepted_mismatch | 174 | 175 |
| accepted_unknown | 3 | 3 |
| accepted | 19472 | 19150 |

Payda: 23119 çalışma birimi. Tam yol seçim kazancı/kaybı: 45/140.
Eski doğru kabul kaybı: 441. Bilinen ama erişilemeyen doğru aday: 1203.
Yeni A2 eşiği: 0.8912730046400783. Eşik yoksa kabul verilmez; eşik gevşetilmedi.
Bu devam koşusu: 241.09 sn; önceki koşunun eğitim adımları: 28.35 sn. Yeni eğitim adımı: 0.
Bu değerlendirme sürecindeki tepe PyTorch GPU belleği: 35.3 MiB ayrılmış / 106.0 MiB rezerve.

TRAIN tanısı kazanç kanıtı değildir. Doğru aday eksikliği seçici hatası sayılmaz. Sınır dışı girdiler P21 skoruyla değerlendirmede tutuldu; A2 yeniden fit edildiği için onların kabulü de değişebilir.

Ayrıntılar: comparison.json, split-audit.json, cost.json, heldout-diagnostic.json, calibration-support.json, checks.json. P21 korunur; otomatik terfi yok.
