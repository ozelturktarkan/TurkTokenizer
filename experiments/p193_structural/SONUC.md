# P193 · Sözcükten bağımsız morfolojik seçim

| Kol | Doğru kabul | Uyuşmaz kabul | Belirsiz kabul | BPE | Bölünmüş | Kısmi |
|---|---:|---:|---:|---:|---:|---:|
| P185 | 19522 | 155 | 3 | 3688 | 110 | 2 |
| A2 | 19522 | 155 | 3 | 3688 | 110 | 2 |
| A3_A2 | 19529 | 156 | 3 | 3680 | 110 | 2 |

P185’in kapsam içindeki BPE sözcüklerinin dağılımı {'A1_missing': 369, 'A3_correct_A2_rejected': 975, 'A3_missed': 335, 'hidden_name': 2}.
TRAIN’de 239968 konum ve 17141 desteklenen bağlam–yol çifti.
Her iki kolda denetlenen önceki P185 kazanım ve veto sayısı 4.

| Kol | A3 düzeltti | A3 bozdu | Yeni doğru kabul | Yeni yanlış | Belirsiz/hizasız | Doğru kök / belge | Ölçüt |
|---|---:|---:|---:|---:|---:|---|---|
| A2 | 0 | 0 | 0 | 0 | 0 | 0 / 0 | geçmedi |
| A3_A2 | 34 | 36 | 7 | 1 | 0 | 6 / 5 | geçmedi |

## A2

CALIB öğrenme {'correct': 706, 'wrong': 452}, ayrı eşik belgeleri {'correct': 450, 'wrong': 277}. Öğrenilen eşik None, eşikten geçen CALIB tanığı 0.
DEV’de A3 yolu değişen 0, önceki şüpheli/açık okumalarda yeni kabul 0, gözlenemeyen özel ad referansında değişim 0.

| Son ek ailesi veya eksiz sözcük türü | Doğru | Uyuşmaz | Belirsiz/hizasız | A3 değişti, yine BPE |
|---|---:|---:|---:|---:|

## A3_A2

CALIB öğrenme {'correct': 708, 'wrong': 450}, ayrı eşik belgeleri {'correct': 454, 'wrong': 273}. Öğrenilen eşik 2.05043829853859, eşikten geçen CALIB tanığı 3.
DEV’de A3 yolu değişen 80, önceki şüpheli/açık okumalarda yeni kabul 0, gözlenemeyen özel ad referansında değişim 0.

| Son ek ailesi veya eksiz sözcük türü | Doğru | Uyuşmaz | Belirsiz/hizasız | A3 değişti, yine BPE |
|---|---:|---:|---:|---:|
| A | 0 | 0 | 0 | 2 |
| AGR | 2 | 0 | 0 | 11 |
| BARE/ADJ | 0 | 0 | 0 | 9 |
| BARE/ADP | 0 | 0 | 0 | 2 |
| BARE/ADV | 0 | 0 | 0 | 2 |
| BARE/CONJ | 0 | 0 | 0 | 1 |
| BARE/DET | 0 | 0 | 0 | 3 |
| BARE/INTJ | 0 | 0 | 0 | 1 |
| BARE/NOUN | 0 | 0 | 0 | 2 |
| CASE | 0 | 0 | 0 | 16 |
| CONV | 0 | 0 | 0 | 3 |
| DERIV | 0 | 0 | 0 | 1 |
| NUM | 0 | 0 | 0 | 1 |
| NUMBER | 1 | 0 | 0 | 2 |
| PART | 0 | 0 | 0 | 3 |
| POSS | 4 | 1 | 0 | 18 |
| V | 0 | 0 | 0 | 2 |
| WITH | 0 | 0 | 0 | 1 |

A2 kolunda P185 A3’ü sabittir. A3_A2 kolu komşu sözcüklerin olası türleriyle tam ek zincirlerini yeniden puanlar ve kendi kapısını kullanır. İki kol da yalnız P185’in yumuşak retlerine müdahale eder. Tam DEV geliştirmede kullanılmıştır. Ayrıntılı değişimler ve özgün etiketler changes.json içindedir.
