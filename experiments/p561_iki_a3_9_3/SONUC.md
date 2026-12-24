# P561 · İki A3 kolu ve 9/3 erken durdurma

Koruma dışında 3.347 iç değerlendirme örneğinde A 3.219, B 3.219 eşleşme verdi. B için 2 kazanım, 2 kayıp ve +0 net değişim kaydedildi.
A2 uyarlaması ve eşik seçimi yapılmadı. Kararlı sürüm sabit. Otomatik seçim yapılmadı.

## Öğrenme ve geri yüklenen en iyi kayıt

| Kol | Yineleme | Ölçüm | En iyi yineleme | Belge kaybı | Örnek kaybı | Son sabır | Son joker | Duruş | Saniye |
|---|---:|---:|---:|---:|---:|---:|---:|---|---:|
| A | 154 | 31 | 154 | 0.122809 | 0.127056 | 0/9 | 0/3 | yakınsama | 138.6 |
| B | 155 | 31 | 150 | 0.122773 | 0.126649 | 1/9 | 0/3 | yakınsama | 138.8 |

Her kolda 174.247 doğal ve 576 yardımcı örnek kullanıldı. Durdurma için ayrı 17 belgede 10.247 örnek var. Ağırlıklar en iyi belge kaybından geri yüklendi ve doğrulama ölçüleri yeniden kontrol edildi.

## İlk seçim ve negatif log olasılığı

| Kesit | Örnek | A | B | A oranı | B oranı | Kazanım | Kayıp | Net | A NLL | B NLL |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ana | 3.347 | 3.219 | 3.219 | %96,176 | %96,176 | 2 | 2 | +0 | 0.132815 | 0.133178 |
| tümü | 7.053 | 6.776 | 6.772 | %96,073 | %96,016 | 6 | 10 | -4 | 0.130765 | 0.132005 |
| koruma | 3.706 | 3.557 | 3.553 | %95,979 | %95,872 | 4 | 8 | -4 | 0.128913 | 0.130944 |
| ana · yeni yüzey | 580 | 528 | 529 | %91,034 | %91,207 | 1 | 0 | +1 | 0.389305 | 0.392100 |
| ana · yeni kök ve yüzey | 84 | 70 | 71 | %83,333 | %84,524 | 1 | 0 | +1 | 0.823414 | 0.828297 |
| ana · yeni kök ve yüzey, tür sözlükte | 84 | 70 | 71 | %83,333 | %84,524 | 1 | 0 | +1 | 0.823414 | 0.828297 |
| ana · hedefte yok, adayda var | 11 | 10 | 10 | %90,909 | %90,909 | 0 | 0 | +0 | 0.601131 | 0.602853 |
| ana · ek sütun etkin | 285 | 255 | 254 | %89,474 | %89,123 | 0 | 1 | -1 | 0.348975 | 0.350780 |
| ana · ek sütun yok | 3.062 | 2.964 | 2.965 | %96,799 | %96,832 | 2 | 1 | +1 | 0.112696 | 0.112925 |
| ana · VN_MA | 4 | 3 | 3 | %75,000 | %75,000 | 0 | 0 | +0 | 0.411413 | 0.384098 |
| ana · POSS_ACC | 280 | 251 | 250 | %89,643 | %89,286 | 0 | 1 | -1 | 0.349845 | 0.351081 |
| ana · PART_DIK | 0 | 0 | 0 | — | — | 0 | 0 | +0 | — | — |
| ana · PASSIVE_FUT | 5 | 4 | 4 | %80,000 | %80,000 | 0 | 0 | +0 | 0.300260 | 0.333885 |
| tümü · yeni yüzey | 1.279 | 1.150 | 1.152 | %89,914 | %90,070 | 3 | 1 | +2 | 0.363785 | 0.370804 |
| tümü · yeni kök ve yüzey | 165 | 143 | 144 | %86,667 | %87,273 | 1 | 0 | +1 | 0.593646 | 0.602122 |
| tümü · yeni kök ve yüzey, tür sözlükte | 165 | 143 | 144 | %86,667 | %87,273 | 1 | 0 | +1 | 0.593646 | 0.602122 |
| tümü · hedefte yok, adayda var | 15 | 13 | 13 | %86,667 | %86,667 | 0 | 0 | +0 | 0.767181 | 0.770785 |
| tümü · ek sütun etkin | 757 | 672 | 666 | %88,771 | %87,979 | 2 | 8 | -6 | 0.371943 | 0.383082 |
| tümü · ek sütun yok | 6.296 | 6.104 | 6.106 | %96,950 | %96,982 | 4 | 2 | +2 | 0.101767 | 0.101816 |
| tümü · VN_MA | 13 | 7 | 7 | %53,846 | %53,846 | 0 | 0 | +0 | 0.749129 | 0.746035 |
| tümü · POSS_ACC | 693 | 613 | 608 | %88,456 | %87,734 | 2 | 7 | -5 | 0.388500 | 0.394820 |
| tümü · PART_DIK | 146 | 132 | 127 | %90,411 | %86,986 | 0 | 5 | -5 | 0.355230 | 0.411259 |
| tümü · PASSIVE_FUT | 17 | 14 | 13 | %82,353 | %76,471 | 0 | 1 | -1 | 0.316918 | 0.342071 |

Ana kesitte B eksi A için belge bazlı %95 aralık doğrulukta [-0.077, +0.086] yüzde puan, NLL farkında [-0.000400, +0.001344]. 2.000 eşlenmiş örneklemede aynı 17 belge kullanıldı. Net artan belge 1, azalan 1, eşit 15.

Yeni yüzey doğal öğrenme ve yardımcı metinlerin sözcük dizilerinde görülmeyen yazımdır. Yeni kök ve yüzey kesiti ayrıca kökü hem öğrenme hedeflerinde hem öğrenme adaylarında arar. Sözlük türü eşleşen alt grup ayrı verildi. Kesitler örtüşebilir. Adayı bulunmayanlar bu A3 matrisinde yok.

## Üç eski çoğul örneği

| Biçim | Tüm adaylar | A doğru | B doğru | Üç adayda A doğru | Üç adayda B doğru |
|---|---:|---|---|---|---|
| geçememeleri | 8 | evet | evet | evet | evet |
| almaları | 8 | hayır | hayır | hayır | hayır |
| Vermeleri | 8 | evet | evet | evet | evet |

Bu üç adres her iki kolun öğrenmesinden ve erken durdurmasından çıkarıldı. Önceki P559 üç adayla sınırlıydı. Bu örnekleri genel sonuçlara eklemedik. A2 verileri değerlendirmeye katılmadı. DEV, web, eski panel ve BPE yeniden ölçülmedi. İç geliştirme verisi daha önce görüldü. Bağımsız başarı iddiası yok.

## Kayıtlar

- kontroller.json (yerel kayıt)
- kapsam.json (yerel kayıt)
- degerlendirme.tsv.gz (yerel kayıt)
- karsilastirma.tsv (yerel kayıt)
- belgeler.tsv (yerel kayıt)
- yeni_kokler.tsv (yerel kayıt)
- cogul_3.tsv (yerel kayıt)
- degisimler.tsv (yerel kayıt)
- [sonuclar.json](runs/20261223T190330250198Z/sonuclar.json)
- A/manifest.json (yerel kayıt)
- A/weights.npy (yerel kayıt)
- A/best.json (yerel kayıt)
- A/best.npy (yerel kayıt)
- A/last.json (yerel kayıt)
- A/last.npy (yerel kayıt)
- A/adimlar.json (yerel kayıt)
- B/manifest.json (yerel kayıt)
- B/weights.npy (yerel kayıt)
- B/best.json (yerel kayıt)
- B/best.npy (yerel kayıt)
- B/last.json (yerel kayıt)
- B/last.npy (yerel kayıt)
- B/adimlar.json (yerel kayıt)
- [receipt.json](runs/20261223T190330250198Z/receipt.json)
- run.log (yerel kayıt)
