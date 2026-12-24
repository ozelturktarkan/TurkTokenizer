# P153 — Tek pilot tamamlandı

Yeniden kullanılan DEV/regresyon sonucu; bağımsız test değildir.

| Ölçüm | P21 | P153 |
|---|---:|---:|
| selected_correct | 21073 | 21057 |
| accepted_correct | 19295 | 19197 |
| accepted_mismatch | 174 | 171 |
| accepted_unknown | 3 | 3 |
| accepted | 19472 | 19371 |

Payda: 23119 çalışma birimi. Tam yol seçim kazancı/kaybı: 32/48.
Eski doğru kabul kaybı: 151. Bilinen ama erişilemeyen doğru aday: 1203.
Yeni A2 eşiği: 0.8867598125557876. Eşik yoksa kabul verilmez; eşik gevşetilmedi.
Toplam süre: 313.84 sn; eğitim adımları: 9.14 sn.
Tepe PyTorch GPU belleği: 121.6 MiB ayrılmış / 284.0 MiB rezerve.

TRAIN tanısı kazanç kanıtı değildir. Doğru aday eksikliği seçici hatası sayılmaz. Sınır dışı girdiler P21 skoruyla değerlendirmede tutuldu; A2 yeniden fit edildiği için onların kabulü de değişebilir.

Ayrıntılar: comparison.json, split-audit.json, mining.json, calibration-support.json, checks.json. P21 korunur; otomatik terfi yok.
