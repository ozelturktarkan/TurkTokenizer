# P187 · Doğrudan çoğul tamlayan

| P185 başlangıcı | Hedef | A3 tam yol doğru | A2 doğru kabul | A2 uyuşmaz kabul | BPE |
|---|---:|---:|---:|---:|---:|
| Yanlış kabul | 13 | 9 | 0 | 4 | 9 |
| BPE | 5 | 5 | 0 | 0 | 5 |

13 eski yanlış kabulün **0** tanesi doğru fiziksel ek ID’siyle yayımlandı. 9 tanesi BPE’ye döndü. Bunlar doğru kabul sayımının dışında.

| A2 kolu | TRAIN doğru / toplam | CALIB-fit | CALIB-eşik | Karar |
|---|---:|---:|---:|---|
| pronoun/adjacent | 0/0 | 0/0 | 0/0 | NO_FIT_SUPPORT |
| nominal/adjacent | 0/33 | 2/9 | 0/2 | FIT_CONFLICT |
| pronoun/clitic | 0/0 | 0/0 | 0/0 | NO_FIT_SUPPORT |
| nominal/clitic | 0/0 | 0/0 | 0/0 | NO_FIT_SUPPORT |

Üç kazanımda aynı kabul ve ID dizisi **3/3**, CALIB kontrolleri **4/4**. 18 hedefte kaynakla uyuşmayan tamlayan bağlantısı **0**. 53 şüpheli yolda 0, 25 açık okumada 0 kabul.

| DEV | Doğru | Uyuşmaz | Belirsiz | BPE | Bölünmüş | Kısmi |
|---|---:|---:|---:|---:|---:|---:|
| P185 | 19522 | 155 | 3 | 3688 | 110 | 2 |
| P187 | 19518 | 155 | 3 | 3692 | 110 | 2 |

Pilot ölçütü **karşılanmadı**. 18 TRAIN hedefi tasarım örneğidir. DEV daha önce incelenmiştir.
