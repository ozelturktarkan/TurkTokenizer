# P194 · Rakip kök denetimi

Kalbur sözlük kuralı ayrı TRAIN belgelerinde ölçütü karşılamadı.
Ölçülen değer, P185’e göre doğru kök seçimindeki değişimdir. A2 kabulü ve yayımlanan ID bu pilotta ölçülmez.

| Veri | Tanık | Konum | Puanlanabilir | P185 doğru | Tanıkla doğru | Düzeltti | Bozdu | Net | Farklı köke geçti | Çekimser | Kazanç kök / belge |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| IMST TRAIN | Kök ve ek sözlüğü | 5634 | 5540 | 4836 | 4743 | 91 | 184 | -93 | 284 | 4099 | 28 / 20 |
| IMST TRAIN | Tam yazım kaydı | 5634 | 5540 | 4836 | 4390 | 145 | 591 | -446 | 741 | 3072 | 44 / 21 |
| Belge A | Kök ve ek sözlüğü | 1887 | 1862 | 1613 | 1591 | 37 | 59 | -22 | 98 | 1393 | 17 / 7 |
| Belge A | Tam yazım kaydı | 1887 | 1862 | 1613 | 1438 | 53 | 228 | -175 | 281 | 1019 | 28 / 6 |
| Belge B | Kök ve ek sözlüğü | 3747 | 3678 | 3223 | 3152 | 54 | 125 | -71 | 186 | 2706 | 20 / 13 |
| Belge B | Tam yazım kaydı | 3747 | 3678 | 3223 | 2952 | 92 | 363 | -271 | 460 | 2053 | 35 / 15 |
| Hazır kayıtta bulunmayan yazım | Kök ve ek sözlüğü | 2937 | 2857 | 2394 | 2385 | 64 | 73 | -9 | 145 | 2139 | 21 / 19 |
| Hazır kayıtta bulunmayan yazım | Tam yazım kaydı | 2937 | 2857 | 2394 | 2394 | 0 | 0 | 0 | 0 | 2937 | 0 / 0 |
| P185 yumuşak BPE retleri | Kök ve ek sözlüğü | 615 | 559 | 412 | 406 | 16 | 22 | -6 | 44 | 441 | 13 / 12 |
| P185 yumuşak BPE retleri | Tam yazım kaydı | 615 | 559 | 412 | 407 | 10 | 15 | -5 | 27 | 538 | 7 / 8 |
| P193 arşivi · rakip kök | Kök ve ek sözlüğü | 31 | 31 | 16 | 19 | 4 | 1 | 3 | 5 | 24 | 4 / 3 |
| P193 arşivi · rakip kök | Tam yazım kaydı | 31 | 31 | 16 | 19 | 3 | 0 | 3 | 3 | 26 | 1 / 3 |
| P193 arşivi · aynı kök | Kök ve ek sözlüğü | 49 | 49 | 47 | 47 | 0 | 0 | 0 | 0 | 49 | 0 / 0 |
| P193 arşivi · aynı kök | Tam yazım kaydı | 49 | 49 | 47 | 47 | 0 | 0 | 0 | 0 | 49 | 0 / 0 |

## Çekimserlik ve kapsam

| TRAIN tanığı | Tabanı destekledi | Kanıt yok | Birden çok kök | Aday dışı | Puanlanamayan referans |
|---|---:|---:|---:|---:|---:|
| Kök ve ek sözlüğü | 1251 | 6 | 4092 | 1 | 94 |
| Tam yazım kaydı | 1821 | 2937 | 0 | 135 | 94 |

Arşivde aynı köklü 49 konumun tamamında tanık çekimser kaldı. 31 rakip kök konumu tekrar incelenmiş DEV tanısıdır. İki tablonun paydaları birleştirilmez.

TRAIN’de özgün UD lemmasıyla kodlanabilir yerel aday kök bire bir örtüştüğünde doğru/yanlış sayıldı. Kalbur hazır kayıtlarının yüzey kapsamı ayrıca gösterildi. Her iki TRAIN yarısında ve hazır kayıtsız yazımlarda pozitif net kazanç ve en az iki farklı kökte düzeltme arandı. Bu sonuç önceki pilotlarda kullanılmış olabilen TRAIN kaynaklarında tanısal ölçümdür.

train-decisions.json ve p193-decisions.json her konumda dış kökleri, seçimi, gerekçeyi ve özgün referansı içerir.
