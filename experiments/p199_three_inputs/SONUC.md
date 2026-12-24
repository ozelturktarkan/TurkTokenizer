# P199 · P185, P197 ve düz BPE

Birincil karşılaştırmada P197 ile P185 arasında güvenilir bir üstünlük saptanamadı.

| Tohum | P185 bit/bayt | P197 bit/bayt | BPE bit/bayt | P185 ilk bayt (bit) | P197 ilk bayt (bit) | BPE ilk bayt (bit) |
|---|---:|---:|---:|---:|---:|---:|
| 145 | 3.6295 | 3.6296 | 3.6211 | 5.1527 | 5.1529 | 5.1692 |
| 146 | 3.5852 | 3.5851 | 3.6135 | 5.1320 | 5.1319 | 5.1635 |
| 147 | 3.5518 | 3.5520 | 3.5817 | 5.2304 | 5.2306 | 5.2792 |
| Ortalama | 3.5888 | 3.5889 | 3.6054 | 5.1717 | 5.1718 | 5.2040 |

| Karşılaştırma | Fark (bit/bayt) | %95 belge aralığı | Üç tohum ve aralık ölçütü |
|---|---:|---|---|
| P197 − P185 | +0.0001 | [-0.0001, +0.0002] | Ayırt edilemedi |
| P197 − BPE | -0.0165 | [-0.0236, -0.0089] | Ayırt edilemedi |
| P185 − BPE | -0.0166 | [-0.0237, -0.0091] | Ayırt edilemedi |

Düşük kayıp daha iyidir. Negatif fark soldaki kolu destekler. Belge aralıkları üç sabit tohumun ortalamasıyla, her ikili karşılaştırma için ayrı hesaplandı. BPE karşılaştırmaları ikincildir.

| Bölüm | Örnek | P197 ve P185 girdisi farklı | P185 ID | P197 ID | BPE ID |
|---|---:|---:|---:|---:|---:|
| train | 3072 | 4 | 58705 | 58705 | 66811 |
| dev | 512 | 0 | 10122 | 10122 | 11208 |

Her model 5.897.552 parametreyle aynı sırada 384 adım, 80.834 hedef baytı ve 589.824 dolgulu konum işledi. P185 ve BPE skorları P198 makbuzlarından geldi. İlk bayt ölçümü yalnız görünen başlangıca dayanır. Sonuç, daha önce kullanılmış 36 DEV belgesindeki 512 kısa devam için geçerlidir.
