# P565 · P185 ve P564 kararlarının karşılaştırması

**42/42 eski doğru geri alındı.** 46 kazanımın 46 tanesi ve 17 yanlış engellemenin 17 tanesi korundu.
P564’ün eklediği dört yanlışın 3 tanesi BPE’ye döndü. Önceden engellenen 0 yanlış yeniden kabul edildi.
P185’in 21.975 doğrusundan 21.975 tanesi aynı kimliklerle kaldı. P185’e göre net doğru farkı +46, net yanlış farkı -16.

## 63 hedef ve 49 karşılaştırma konumu

| Grup | Konum | Geri alınan doğru | Korunan kazanım | Korunan engel | Giderilen ek yanlış | P564 bağlam ile aynı |
|---|---:|---:|---:|---:|---:|---:|
| Ortak rakip | 28 | 25 | 0 | 0 | 0 | 0 |
| P546 ve seçici | 19 | 13 | 0 | 6 | 0 | 6 |
| Gelecek zaman ve sıfat-fiil | 5 | 4 | 0 | 1 | 0 | 1 |
| Kabul riski | 11 | 0 | 7 | 0 | 3 | 8 |
| Dört grup toplamı | 63 | 42 | 7 | 7 | 3 | 15 |
| Diğer değişiklikler | 49 | 0 | 39 | 10 | 0 | 49 |
| 112 dışında | 28.338 | 0 | 0 | 0 | 0 | 28.338 |

**Engelleme**, referansla uyuşmayan eski kabulün BPE’ye dönmesidir. Bu işlem yeni bir doğru üretmez. Ortak rakip grubundaki üç belirsiz tam yol ayrıca izlenir. P565 bunların 3 tanesini yeniden kabul etti.

## DEV ve P225 tam yol toplamları

| Sistem | Doğru | Yanlış | Belirsiz kabul | BPE | P185’ten korunan | 4.218 içinde korunan |
|---|---:|---:|---:|---:|---:|---:|
| P185 | 21.975 | 415 | 1.297 | 4.653 | 21.975 | 4.218 |
| P564 dar | 21.993 | 410 | 1.297 | 4.640 | 21.962 | 4.205 |
| P564 bağlam | 21.979 | 402 | 1.294 | 4.665 | 21.933 | 4.176 |
| P565 | 22.021 | 399 | 1.297 | 4.623 | 21.975 | 4.218 |

## Kaynak ve düzey

| Küme | Sistem | Doğru | Yanlış | Belirsiz | BPE | Bölünmüş | Doğru öneride ret | Bilinen kabullerde uyum |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| DEV tam | P185 | 19.522 | 155 | 3 | 3.688 | 110 | 1.549 | %99,212 |
| DEV tam | P564 dar | 19.538 | 155 | 3 | 3.672 | 110 | 1.533 | %99,213 |
| DEV tam | P564 bağlam | 19.522 | 149 | 3 | 3.694 | 110 | 1.549 | %99,243 |
| DEV tam | P565 | 19.563 | 146 | 3 | 3.656 | 110 | 1.508 | %99,259 |
| Web tam | P185 | 2.453 | 260 | 1.294 | 965 | 0 | 308 | %90,417 |
| Web tam | P564 dar | 2.455 | 255 | 1.294 | 968 | 0 | 306 | %90,590 |
| Web tam | P564 bağlam | 2.457 | 253 | 1.291 | 971 | 0 | 304 | %90,664 |
| Web tam | P565 | 2.458 | 253 | 1.294 | 967 | 0 | 303 | %90,668 |
| Web kök | P185 | 2.951 | 259 | 797 | 965 | 0 | — | %91,931 |
| Web kök | P564 dar | 2.948 | 259 | 797 | 968 | 0 | — | %91,924 |
| Web kök | P564 bağlam | 2.949 | 257 | 795 | 971 | 0 | — | %91,984 |
| Web kök | P565 | 2.951 | 257 | 797 | 967 | 0 | — | %91,989 |

23.478 DEV ve 4.972 P225 konumu. P225’te 3.148 tam yol ve 3.788 kök puanlanabilir. Kök ve tam yol sayıları örtüşür. Belirsiz kabullerin doğruluğu bilinmiyor.

## Tarihsel panel

| Sistem | 484 eski kabul | 5 ek öneride kabul | 489 hedefte aynı kimlik | 489 hedefte BPE | 489 hedefte yanlış | 26 açıktan doğru |
|---|---:|---:|---:|---:|---:|---:|
| P185 | 484 | 0 | 484 | 0 | 5 | 0 |
| P564 dar | 484 | 0 | 484 | 3 | 2 | 0 |
| P564 bağlam | 481 | 0 | 481 | 8 | 0 | 0 |
| P565 | 484 | 0 | 484 | 5 | 0 | 0 |

P564’ten okunan ayrı P546 öneri denetiminde 489/489 tarihsel eşleşme var. P185’in seçtiği yol değişmedi. Ek beş öneri doğru kabule otomatik taşınmadı.

Bunlar P564 sonuçları incelendikten sonra aynı geliştirme verisinde yapılan regresyon ölçümleridir. Kapsamlar kesişir ve genel toplama tekrar eklenmez. Eğitim, eşik araması, kapalı TEST veya otomatik seçim yok.

## Kayıtlar

- kontroller.json (yerel kayıt)
- izler.jsonl.gz (yerel kayıt)
- iz_makbuzu.json (yerel kayıt)
- [sonuclar.json](runs/20261223T220850004382Z/sonuclar.json)
- kararlar.tsv.gz (yerel kayıt)
- inceleme_63.tsv (yerel kayıt)
- kontrol_49.tsv (yerel kayıt)
- degisenler.tsv (yerel kayıt)
- panel_515.tsv (yerel kayıt)
- kazanim_46.tsv (yerel kayıt)
- engellenen_17.tsv (yerel kayıt)
- kayip_42.tsv (yerel kayıt)
- yeni_yanlis_4.tsv (yerel kayıt)
- koruma_21975.tsv.gz (yerel kayıt)
- ortak_ret_4218.tsv.gz (yerel kayıt)
- karsilastirma.tsv (yerel kayıt)
- belgeler.tsv (yerel kayıt)
- [receipt.json](runs/20261223T220850004382Z/receipt.json)
- run.log (yerel kayıt)
