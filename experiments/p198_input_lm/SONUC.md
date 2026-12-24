# P198 · P185 ve düz BPE ile devam tahmini

Bu pilot iki girdi arasında güvenilir bir üstünlük ayıramadı.

Birincil ölçü, aynı devamın UTF-8 baytı başına bit maliyetidir. Düşük değer daha iyidir.

| Tohum | P185 başlangıç → son | BPE başlangıç → son | Son fark (P185 − BPE) |
|---:|---:|---:|---:|
| 145 | 8.2147 → 3.6295 | 8.1948 → 3.6211 | +0.0084 |
| 146 | 8.3423 → 3.5852 | 8.3426 → 3.6135 | -0.0283 |
| 147 | 8.1834 → 3.5518 | 8.1845 → 3.5817 | -0.0299 |

Üç tohumun ortalama farkı **-0.0166 bit/bayt**. Eşlenmiş belge bootstrap %95 aralığı [-0.0237, -0.0091]. Aralık belge örneklemesindeki belirsizliği gösterir. Karar için üç tohumda da aynı yön aranır.

| Bölüm | Belge | Metin çifti | Ortak girdi baytı | P185 ID | BPE ID | Ortak hedef baytı |
|---|---:|---:|---:|---:|---:|---:|
| train | 271 | 3072 | 147152 | 58705 | 66811 | 40417 |
| dev | 36 | 512 | 24627 | 10122 | 11208 | 6842 |

| Tohum | Kol | Parametre | Adım | Eğitim hedef baytı | İşlenen konum (dolgulu) | İlk bayt (bit) | Eğitim sn | Tepe GPU MiB |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 145 | P185 | 5897552 | 384 | 80834 | 589824 | 5.1527 | 11.9 | 205.2 |
| 145 | BPE | 5897552 | 384 | 80834 | 589824 | 5.1692 | 10.9 | 228.6 |
| 146 | P185 | 5897552 | 384 | 80834 | 589824 | 5.1320 | 10.9 | 228.6 |
| 146 | BPE | 5897552 | 384 | 80834 | 589824 | 5.1635 | 10.8 | 252.0 |
| 147 | P185 | 5897552 | 384 | 80834 | 589824 | 5.2304 | 10.8 | 252.0 |
| 147 | BPE | 5897552 | 384 | 80834 | 589824 | 5.2792 | 10.9 | 252.0 |

İki kol aynı ham başlangıcı görüp aynı kısa devamı üretmeyi öğrendi. İlk bayt sütunu, modelin henüz devamın hiçbir baytını görmediği tahmindir. Ölçüm, daha önce seçici geliştirmede incelenen DEV belgeleriyle ve bu eğitim bütçesiyle sınırlıdır.
