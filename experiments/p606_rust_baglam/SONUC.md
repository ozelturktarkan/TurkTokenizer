# P606 · Rust ve P601 karşılaştırması

Kararlar ve diziler aynı. Tolerans içinde puan farkı var.

Koşu `20261224T185546133228Z`

28450 / 28450 konumda aynı karar ve 2497 / 2497 cümlede aynı sıralı ID dizisi.
Rust 99675 ID üretti. Hedef 99675. 65129 aralık, 73014 aday ve 75176 fiziksel yol incelendi.

| Panel | Konum | Doğru | Yanlış | Etiketsiz kabul | BPE | Bölünmüş | Doğru dizi / ölçülebilir |
|---|---:|---:|---:|---:|---:|---:|---:|
| DEV | 23478 | 19623 | 83 | 3 | 3659 | 110 | 19042 / 19078 |
| P225 | 4972 | 2636 | 67 | 1294 | 975 | 0 | 2638 / 2703 |
| Toplam | 28450 | 22259 | 150 | 1297 | 4634 | 110 | 21680 / 21781 |

P601’e göre 0 doğru kabul ve 0 doğru dizi kaybı var. Yeni yanlış sayısı 0.
23708 morfolojik kabulün 23706 tanesi kaynak konumuyla hizalı.

## Aynı adreslerde korunan kararlar

| Kontrol | Eşleşen | Hedef |
|---|---:|---:|
| P571 doğru kabulleri | 22021 | 22021 |
| P571 doğru dizileri | 21458 | 21458 |
| P571’e göre kazanım | 238 | 238 |
| Yeni doğru token dizisi | 222 | 222 |
| Dizi sabit, çözümleme düzeldi | 12 | 12 |
| Çoklu yol kümesinde doğru | 4 | 4 |
| Doğru kabul | 22259 | 22259 |
| Doğru token dizisi | 21680 | 21680 |
| Kalan yanlış kabul | 150 | 150 |
| A1 aday eksiği | 98 | 98 |
| Olası kaynak hatası | 41 | 41 |
| Açık bağlam | 6 | 6 |
| Birden fazla yol | 5 | 5 |
| Yanlış kabul engeli | 27 | 27 |
| Tarihsel eşleşme | 489 | 489 |
| Tarihsel panel | 515 | 515 |
| Kaynakla hizasız kabul | 2 | 2 |

Birden fazla referans yolu bulunan 586 konumun 581 tanesinde dizi geçerli yollar arasında.

Tarihsel panelde önceki beş BPE kararının alternatif yolu da kontrol edilir. Gruplar örtüşebilir.

## Bağlam adımları

| Adım | Değişiklik | Son adımı bu olan kazanım | P601 hedefi |
|---|---:|---:|---:|
| P574 | 15 | 15 | 15 |
| P575 | 7 | 7 | 7 |
| P576 | 6 | 6 | 6 |
| P577 | 7 | 7 | 7 |
| P579 | 14 | 14 | 14 |
| P581 | 8 | 8 | 8 |
| P582 | 22 | 22 | 22 |
| P583 | 12 | 12 | 12 |
| P584 | 30 | 30 | 30 |
| P585 | 21 | 19 | 19 |
| P586 | 5 | 3 | 3 |
| P587 | 42 | 41 | 41 |
| P588 | 1 | 0 | 0 |
| P589 | 19 | 19 | 19 |
| P590 | 2 | 2 | 2 |
| P591 | 12 | 12 | 12 |
| P592 | 9 | 9 | 9 |
| P593 | 6 | 6 | 6 |
| P594 | 2 | 2 | 2 |
| P596 | 0 | 0 | 0 |
| P597 | 4 | 4 | 4 |

## Puanlar ve farklar

1 puan farkı, 0 eksik değer ve 1e-12 sınırını aşan 0 fark var. En büyük mutlak fark 5.55111512313e-17.

- puan/risk alanında 1 fark

Ayrıntılar fark dosyasında (yerel kayıt) ve [ölçüm kaydında](runs/20261224T185546133228Z/sonuclar.json).

DEV ve P225 geliştirme ve regresyon verileridir. DEV için tekil referans yolu, P225 için kayıtlı tam dizi kullanılır. Çoklu DEV yolları ayrı izlenir.
Kapalı TEST kullanılmadı. Model, eşik, P21 ve üretim seçimi değiştirilmedi. Bu koşu sürüm yayımlamaz.
