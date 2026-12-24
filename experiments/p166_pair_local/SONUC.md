# P166 Dar ADJ–NOUN pilotu

Durum: COMPLETE
P21 korunur. Tek kural, yeni A2; tekrar kullanılan DEV bağımsız test değildir.

| Ölçüm | P21 | P166 + yeni A2 |
|---|---:|---:|
| selected_correct | 21073 | 21076 |
| accepted_correct | 19295 | 19290 |
| accepted_mismatch | 174 | 174 |
| accepted_unknown | 3 | 3 |
| accepted | 19472 | 19467 |

| Kontrol | Doğru seçim P21 → P166 | Doğru kabul P21 → P166 |
|---|---:|---:|
| radikal2 | 0 → 2 / 2 | 0 → 2 |
| adj59 | 59 → 59 / 59 | 58 → 58 |
| noun45 | 45 → 45 / 45 | 45 → 45 |
| remaining2 | 0 → 0 / 2 | 0 → 0 |

Gözlenen sonuç: REGRESSION_REVIEW_REQUIRED
Toplam süre: 59.4 saniye. CPU; nöral eğitim yok.
Seçim kazanç/kayıp: 10 / 7
Kaybedilen doğru kabul: 8
Yeni yanlış kabul: 0
Kuralın değiştiği CALIB desteği: {"fit": {"units": 4, "documents": 4, "source_correct": 1, "source_mismatch": 3, "source_unknown": 0}, "threshold": {"units": 4, "documents": 4, "source_correct": 0, "source_mismatch": 4, "source_unknown": 0}}
Referans şüpheleri ve ek karşı örnekler controls.json içinde ayrı korunur.
COMPLETE yalnız koşunun bitmesidir; otomatik başarı veya kararlı sürüme geçiş değildir.
