# P201 · Ufak Zeka ve P185 girdi katmanı

Yalın girdili Ufak Zeka daha düşük kayıp verdi.

512 haberde hibrit kolun göreli kayıp azalması %-1.135. Hibrit − yalın farkı +0.02602 bit/bayt. Eşlenmiş %95 belge aralığı [+0.02277, +0.02939].

| Panel | Tohum | Yalın | Hibrit | Fark | Aynı hibrit, P185 kapalı |
|---|---:|---:|---:|---:|---:|
| news | 201 | 2.26091 | 2.27826 | +0.01735 | 2.28147 |
| news | 202 | 2.30275 | 2.33239 | +0.02964 | 2.33296 |
| news | 203 | 2.31614 | 2.34722 | +0.03108 | 2.35093 |
| dev | 201 | 2.45587 | 2.47197 | +0.01610 | 2.47218 |
| dev | 202 | 2.50167 | 2.52406 | +0.02239 | 2.52248 |
| dev | 203 | 2.50083 | 2.52270 | +0.02187 | 2.52541 |

Birim hedef UTF-8 baytı başına bittir. Düşük kayıp daha iyidir. Kapatma sütunu aynı eğitilmiş hibritin yalnız P185 katkısı kaldırılınca verdiği kayıptır. Birincil ölçüt üç tohumda aynı yön ve sıfırı dışlayan %95 belge aralığıdır. İki panel de önceki araştırmalarda kullanılmıştır.

Uyarlama öncesi Ufak Zeka haberlerde 2.87538, DEV'de 3.05722 bit/bayt verdi.

| Tohum | Kol | Eğitilebilir parametre | Adım | Hedef bayt | Hedef token | Dolgulu konum | Eğitim sn | Tepe MiB |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 201 | plain | 45056 | 384 | 80834 | 22672 | 107120 | 515.1 | 549 |
| 201 | hybrid | 45056 | 384 | 80834 | 22672 | 107120 | 531.7 | 549 |
| 202 | hybrid | 45056 | 384 | 80834 | 22672 | 107464 | 526.9 | 548 |
| 202 | plain | 45056 | 384 | 80834 | 22672 | 107464 | 532.3 | 548 |
| 203 | plain | 45056 | 384 | 80834 | 22672 | 107804 | 535.1 | 547 |
| 203 | hybrid | 45056 | 384 | 80834 | 22672 | 107804 | 529.9 | 547 |

Başlangıç ve devam ayrı ayrı yerel BPE ile kodlandı. İlk hedef tokenının tahmini yalnız görünen başlangıca dayanır. P200'de iki model de bayt tahmin ediyordu. P201'de iki model de Ufak Zeka'nın özgün çıkış sözlüğünü kullanır.
