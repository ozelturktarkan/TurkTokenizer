# P601 · Ham metinden P597 geniş karşılaştırması

**Canlı karşılaştırma geçti.**
P600 ile aynı karar 28.450/28.450. Farklı karar 0. P571’e göre 238 doğru kazanımı ve 0 doğru kaybı var.

## Kaynak ölçümü

| Veri | Doğru kabul | Yanlış | Belirsiz | BPE | Bölünmüş | Doğru dizi |
|---|---:|---:|---:|---:|---:|---:|
| DEV | 19.623/19.706 (%99,58) | 83 | 3 | 3.659 | 110 | 19.042/19.078 (%99,81) |
| P225 | 2.636/2.703 (%97,52) | 67 | 1.294 | 975 | 0 | 2.638/2.703 (%97,60) |
| Toplam | 22.259/22.409 (%99,33) | 150 | 1.297 | 4.634 | 110 | 21.680/21.781 (%99,54) |

Kabul kapsamı 23.706/28.450 (%83,33). Etiketi belirli konumlarda doğru kabul 22.259/26.446 (%84,17). BPE’ye dönüş 4.634/28.450 (%16,29). Reddedilen önerisi kaynağa uyan 1.811 konum var.

DEV’de kabul ölçütü kaynak anahtarıdır. P225’te ayrıca tam ID dizisi eşleşmelidir. Tekil DEV dizisi, kaynak anahtarının tek kodlanabilir yoluna dayanır. Çoklu yol uyumu 581/586 (%99,15).

## Önceki doğru ve kazanımlar

| Adres grubu | Hedef | Canlı | Ortak | Eksik | Fazla |
|---|---:|---:|---:|---:|---:|
| P571 doğru seçimleri | 22.021 | 22.021 | 22.021 | 0 | 0 |
| P571 doğru dizileri | 21.458 | 21.458 | 21.458 | 0 | 0 |
| Kazanım | 238 | 238 | 238 | 0 | 0 |
| Doğru kabul | 22.259 | 22.259 | 22.259 | 0 | 0 |
| Doğru dizi | 21.680 | 21.680 | 21.680 | 0 | 0 |
| Kalan yanlış | 150 | 150 | 150 | 0 | 0 |
| A1 eksiği | 98 | 98 | 98 | 0 | 0 |
| Kaynak şüphesi | 41 | 41 | 41 | 0 | 0 |
| Açık | 6 | 6 | 6 | 0 | 0 |
| Çoklu yol | 5 | 5 | 5 | 0 | 0 |
| Engelleme | 27 | 27 | 27 | 0 | 0 |
| Tarihsel karar | 489 | 489 | 489 | 0 | 0 |
| Çoklu yol kazanımı | 4 | 4 | 4 | 0 | 0 |
| Dizi kazanımı | 222 | 222 | 222 | 0 | 0 |
| Dizi sabitken düzelen | 12 | 12 | 12 | 0 | 0 |

P571’e göre 222 yeni doğru dizi ve 0 dizi kaybı var. P600’ün beklenen kazanımlarından 0 tanesi eksik. P600’e göre 0 yeni yanlış kabul var. Gruplar örtüşebilir.

## Cümle ve kimlik denetimi

- P571 tabanının dizileri 2497/2497, seçimleri 2497/2497 cümlede aynı.
- P597 genişin dizileri 2497/2497, seçimleri 2497/2497 cümlede aynı.
- Adaylar ve fiziksel yollar 2497/2497 cümlede aynı. Hizasız kabul eşleşmesi 2/2.
- 73.014 aday, 75.176 fiziksel yol ve 99.675 çıktı kimliği.
- 238 uygulanan değişiklik, 0 veto. Metinlerin geri çözümü kontrol edildi. Cümle işleme süresi 1047.2 saniye.

Kural seçicisi mevcut P21 yollarından seçim yapar. Değişen öneriye önceki adayın güveni aktarılmaz. P571’in üç A3 ve A2 çifti sabittir. DEV ve P225 geliştirme verileridir. Bu koşu bağımsız genelleme veya paket kurulum sınaması sağlamaz. Eğitim, kalibrasyon, kapalı TEST ve yayın işlemi yoktur.

## Dosyalar

- kararlar.tsv.gz (yerel kayıt)
- cumleler.tsv (yerel kayıt)
- kazanim_238.tsv (yerel kayıt)
- eksik_kazanimlar.tsv (yerel kayıt)
- eski_dogru_kayiplari.tsv (yerel kayıt)
- kalan_150.tsv (yerel kayıt)
- farklar.tsv (yerel kayıt)
- adres_farklari.tsv (yerel kayıt)
- dizi_kayiplari.tsv (yerel kayıt)
- olcumler.tsv (yerel kayıt)
- korumalar.tsv (yerel kayıt)
- iz_makbuzu.json (yerel kayıt)
- [sonuclar.json](runs/20261224T161924778211Z/sonuclar.json)
- [receipt.json](runs/20261224T161924778211Z/receipt.json)
- run.log (yerel kayıt)
