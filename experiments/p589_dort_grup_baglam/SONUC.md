# P589 · Dört grupta 81 aday karşılaştırması

P588 özel ad koluyla başlandı. 22.205 doğru kabul, 204 yanlış kabul ve 4.634 BPE dönüşü vardı.

| Kol | 81 hedefte kazanım | Tüm kazanımlar | Kayıp | Net | Doğru kabul | Yanlış kabul | BPE | Koruma ve kapsam |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| Dar | 3/81 | 3 | 0 | +3 | 22.208 | 201 | 4.634 | Korundu |
| Geniş | 19/81 | 19 | 0 | +19 | 22.224 | 185 | 4.634 | Korundu |

## Dört grup

| Kök türleri | Kol | Konum | Kazanım | Farklı yanlış | Değişmedi |
|---|---|---:|---:|---:|---:|
| Ad ve ad | Dar | 31 | 0 | 0 | 31 |
| Ad ve ad | Geniş | 31 | 7 | 0 | 24 |
| Fiil ve fiil | Dar | 13 | 0 | 0 | 13 |
| Fiil ve fiil | Geniş | 13 | 0 | 0 | 13 |
| Ad ve başka tür | Dar | 26 | 2 | 0 | 24 |
| Ad ve başka tür | Geniş | 26 | 9 | 0 | 17 |
| Diğer | Dar | 11 | 1 | 0 | 10 |
| Diğer | Geniş | 11 | 3 | 0 | 8 |

## Kaynak incelemesi

Önceden işaretli 13 konum hedeflerin içinde tutuldu. Kaynak etiketleri değişmedi. “4045 sayılı yasa ile getirilen” örneği ayrıca yasa_ile.tsv dosyasında.

- Dar kolda 13 işaretli konumun 0 tanesi kaynakla eşleşti. “Yasa ile getirilen” kaynakla uyuşmadı (aynı).
- Geniş kolda 13 işaretli konumun 0 tanesi kaynakla eşleşti. “Yasa ile getirilen” kaynakla uyuşmadı (aynı).

## Durumu, seçimi ve token kimlikleri aynı kalanlar

| Koruma | Başlangıç | Dar | Geniş |
|---|---:|---:|---:|
| P588 doğru kabul | 22.205 | 22.205 | 22.205 |
| P587 kazanımı | 41 | 41 | 41 |
| P588 düzeltmesi | 1 | 1 | 1 |
| Yanlış engelleme | 27 | 27 | 27 |
| Tarihsel eşleşme | 489 | 489 | 489 |
| A1 eksiği | 98 | 98 | 98 |
| Ortak kimlik dizisi | 12 | 12 | 12 |
| Birden çok yol | 9 | 9 | 9 |
| İkileme | 4 | 4 | 4 |

Listeler kesişir. Tarihsel 489 eşleşme 484 doğru kabul ve beş BPE dönüşünü içerir.
98 A1 eksiği yanlış kabul sayısında kalır.

## Tam karşılaştırma

| Kol | DEV kazanım / kayıp | P225 kazanım / kayıp | Farklı yanlış | Diğer değişim | Hedef dışı | Hizasız değişim |
|---|---:|---:|---:|---:|---:|---:|
| Dar | 0 / 0 | 3 / 0 | 0 | 0 | 0 | 0 |
| Geniş | 4 / 0 | 15 / 0 | 0 | 0 | 0 | 0 |

28.450 konum karşılaştırıldı. 23.708 kabul biriminin 23.706 tanesi tam hizalı. Hedef dışı değişimler diğer sütunlarla kesişebilir.

Dar kol güçlü yerel kanıt arar. Geniş kol zayıf kanıtı ve BPE komşularının kayıtlı adaylarını da kullanır. Fark iki etkiyi birlikte içerir. DEV ve P225 geliştirmede görüldü. Bağımsız ölçüm, eğitim, kalibrasyon ve yayın değişikliği yapılmadı.
