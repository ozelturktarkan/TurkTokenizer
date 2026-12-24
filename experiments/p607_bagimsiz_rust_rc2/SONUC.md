# P607 · TürkTokenizer v0.2.0-rc.2 · Windows x64 Rust

Temiz kurulum geçti. P606 kararları, puanları ve token dizileri birebir eşleşti.

Koşu `20261224T192437287795Z` · P606 referansı `20261224T185546133228Z`

ZIP proje dışındaki geçici dizine açıldı. 105 dosya kontrol edildi. Kurulu Rust programı 16 ek örneği ve 2497 cümleyi geri çözdü.

| Karşılaştırma | Eşleşen | P606 |
|---|---:|---:|
| Sıralı dizisi aynı cümle | 2497 | 2497 |
| Aynı karar | 28450 | 28450 |
| Üretilen ID sayısı | 99675 | 99675 |
| Aralık sayısı | 65129 | 65129 |
| Kanonik aday | 73014 | 73014 |
| Fiziksel yol | 75176 | 75176 |

| Panel | Konum | Doğru kabul | Yanlış | Etiketsiz kabul | BPE | Bölünmüş | Doğru dizi / ölçülebilir |
|---|---:|---:|---:|---:|---:|---:|---:|
| DEV | 23478 | 19623 | 83 | 3 | 3659 | 110 | 19042 / 19078 |
| P225 | 4972 | 2636 | 67 | 1294 | 975 | 0 | 2638 / 2703 |
| Toplam | 28450 | 22259 | 150 | 1297 | 4634 | 110 | 21680 / 21781 |

Doğru kabul kaybı 0, doğru dizi kaybı 0, yeni yanlış 0.

## Adres kontrolleri

| Grup | Eşleşen | Hedef |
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

## Farklar

P606 ile 0 puan farkı, en büyük mutlak fark 0. 1e-12 sınırını aşan 0 ve eksik 0 puan.

## Yerel dosyalar

[Rust ZIP](https://github.com/ozelturktarkan/TurkTokenizer/releases/download/v0.2.0-rc.2/TurkTokenizer-v0.2.0-rc.2-windows-x64-rust.zip) · [SHA-256](https://github.com/ozelturktarkan/TurkTokenizer/releases/download/v0.2.0-rc.2/TurkTokenizer-v0.2.0-rc.2-windows-x64-rust.zip.sha256)

`515e53c8cfda2e364a444ef3fdb5e38390c1360802be6e5c36401d1dbd63d103`

[Paket listesi](runs/20261224T192437287795Z/paket.json) · [Kurulum](runs/20261224T192437287795Z/kurulum.json) · [Ölçümler](runs/20261224T192437287795Z/sonuclar.json)

Temiz kurulum aynı Windows makinesinde yeni klasör ve sınırlı ortam değişkenleriyle sınandı. DEV ve P225 geliştirme panelleridir. Kapalı TEST, eğitim, kalibrasyon ve yayın kullanılmadı.
