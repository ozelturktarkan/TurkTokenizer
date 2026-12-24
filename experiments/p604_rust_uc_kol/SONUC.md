# P604 · Üç Rust kolunun P563 karşılaştırması

**Üç kolda kararlar ve kimlikler eşleşti. Puanlarda küçük sayısal farklar var.**

Her satır aynı kolun arşivine göre ölçüldü. A ve B, P561 ağırlıklarını ve kendi P562 kapılarını kullandı.

| Kol | Aynı konum kararı | Aynı ID dizili cümle | ID sayısı Rust / P563 | Farklı birim | Kaybedilen doğru | Yeni doğru |
|---|---:|---:|---:|---:|---:|---:|
| P185 | 28.450 / 28.450 | 2.497 / 2.497 | 99.671 / 99.671 | 0 | 0 | 0 |
| P561-A | 28.450 / 28.450 | 2.497 / 2.497 | 104.090 / 104.090 | 0 | 0 | 0 |
| P561-B | 28.450 / 28.450 | 2.497 / 2.497 | 104.122 / 104.122 | 0 | 0 | 0 |

Konum kararı, seçilen aday ile fiziksel kimlikleri, kabul yolu ve gerekçesini, yayılan ID dizisini ve değerlendirme sonucunu kapsar. Birim denetimi ayrıca tüm sınırları, aday kümelerini, fiziksel sırayı ve arama durumunu karşılaştırır. Puanlar ayrı ölçülür.

## Kaynak etiketiyle tam yol uyumu

Her hücre Rust / P563 sırasındadır.

| Panel | Kol | Doğru kabul | Yanlış kabul | Belirsiz kabul | BPE | Bölünmüş |
|---|---|---:|---:|---:|---:|---:|
| DEV | P185 | 19.522 / 19.522 | 155 / 155 | 3 / 3 | 3.688 / 3.688 | 110 / 110 |
| DEV | P561-A | 15.794 / 15.794 | 151 / 151 | 2 / 2 | 7.421 / 7.421 | 110 / 110 |
| DEV | P561-B | 15.722 / 15.722 | 145 / 145 | 2 / 2 | 7.499 / 7.499 | 110 / 110 |
| P225 | P185 | 2.453 / 2.453 | 260 / 260 | 1.294 / 1.294 | 965 / 965 | 0 / 0 |
| P225 | P561-A | 1.969 / 1.969 | 229 / 229 | 1.022 / 1.022 | 1.752 / 1.752 | 0 / 0 |
| P225 | P561-B | 1.956 / 1.956 | 227 / 227 | 1.019 / 1.019 | 1.770 / 1.770 | 0 / 0 |

## A2 puanları

| Kol | Alan | Karşılaştırılan | Fark | Tek yanda eksik | En büyük mutlak fark | 1e−12 üstü |
|---|---|---:|---:|---:|---:|---:|
| P185 | risk | 27.026 | 1 | 0 | 5.5511151e-17 | 0 |
| P561-A | risk | 27.031 | 167 | 0 | 2.220446e-16 | 0 |
| P561-A | prob | 27.031 | 167 | 0 | 2.220446e-16 | 0 |
| P561-B | risk | 27.031 | 256 | 0 | 2.220446e-16 | 0 |
| P561-B | prob | 27.031 | 256 | 0 | 2.220446e-16 | 0 |

P185 risk puanı verir. A ve B için kalibre edilmiş olasılık ve risk birlikte izlenir. 1e−12 yalnızca farkı sınıflandırır. Kabul kararı her kolun özgün eşiğini kullanır. Tam eşleşme için sayısal fark da sıfır olmalıdır.

## Alanlara göre fark sayıları

- P185 · Yapısal fark yok.
- P561-A · Yapısal fark yok.
- P561-B · Yapısal fark yok.

DEV ve P225 daha önce incelenmiş geliştirme verileridir. P563 arşivinde ham A3 puan vektörleri bulunmadığından seçilen aday, A2 puanı ve çıktılar karşılaştırıldı.

P571 birleştirmesi, P601 bağlam adımları ve bağımsız Rust kurulum sınaması sonraki aşamalardır. v0.2.0-rc.2 yayını beklemede.

Koşu `runs/20261224T180251066572Z` içinde `sonuclar.json`, `farklar.tsv.gz`, `motor.json` ve `receipt.json` bulunur.
