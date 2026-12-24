# P605 · P571 ortak kabul motorunun Rust karşılaştırması

**Tüm kararlar ve kimlikler eşleşti. A2 puanlarında küçük sayısal fark var.**

Konum kararları 28.450/28.450. Aynı sıralı ID dizisini veren cümleler 2.497/2.497. Rust 99.685, P571 99.685 kimlik üretti. Cümle içinde farklı ID sayısı 0.

## Koruma grupları

| Grup | Aynı kalan | Hedef |
|---|---:|---:|
| Doğru kabul | 22.021 | 22.021 |
| Engellenen yanlış | 27 | 27 |
| Tarihsel eşleşme | 489 | 489 |
| ↳ Doğru kabul | 484 | 484 |
| ↳ Doğru aday mevcut, BPE korundu | 5 | 5 |
| Panelin tamamı | 515 | 515 |
| P185’e göre kazanım | 46 | 46 |
| Geri alınan doğru | 42 | 42 |

Gruplar kesişir. Tarihsel bölümde hem adayın fiziksel kimlikleri hem de son çıktı denetlenir.

## Tam yol ölçümü

Her hücre Rust / P571 sırasındadır.

| Veri | Doğru | Yanlış | Belirsiz kabul | BPE | Bölünmüş |
|---|---:|---:|---:|---:|---:|
| DEV | 19.563 / 19.563 | 143 / 143 | 3 / 3 | 3.659 / 3.659 | 110 / 110 |
| P225 | 2.458 / 2.458 | 245 / 245 | 1.294 / 1.294 | 975 / 975 | 0 / 0 |
| Toplam | 22.021 / 22.021 | 388 / 388 | 1.297 / 1.297 | 4.634 / 4.634 | 110 / 110 |

P571’e göre 0 doğru kaybı, 0 yeni doğru var.

## Ara karar ve fiziksel yol denetimi

- 65.129 birimde 0 yapısal fark görüldü.
- 28.065 sözcük biriminin 0 tanesinde aşama veya gerekçe farkı var.
- P567 rakip önerileri Rust / arşiv 444 / 444. Ayrıntılı P567 kaydında 0 fark var.
- P571’de kayıtlı kol özetiyle aynı cümleler P185 2.497, A 2.497, B 2.497.

| Aşama | İlk fark | Tüm farklar |
|---|---:|---:|
| P185 | 0 | 0 |
| P564 | 0 | 0 |
| P565 | 0 | 0 |
| P566 | 0 | 0 |
| P567 | 0 | 0 |
| P568 | 0 | 0 |

## A2 sayısal denetimi

Üç Rust kolunun kayıtlı P604 çıktılarıyla farklı cümle ve kol çifti sayısı 0. Son çıktıda Python P571 ile 1 puan farkı var. Tek yanda eksik 0, en büyük mutlak fark 5.55111512e-17, 1e−12 üzerinde 0. Bu sınır yalnız raporlama içindir.

DEV ve P225 geliştirme verileridir. Eğitim, kalibrasyon ve yayın yapılmadı. P601 aktarımı ve bağımsız Rust kurulum denetimi bekliyor.

Ayrıntılar `runs/20261224T182315360087Z/sonuclar.json` ve `farklar.tsv.gz` dosyalarında.
