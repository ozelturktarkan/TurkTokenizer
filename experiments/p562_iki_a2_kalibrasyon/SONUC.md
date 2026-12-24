# P562 · İki A3 için ayrı A2 kalibrasyonu

4.989 etiketli ve 6 puan dışı iç konumda A 3.480 doğru ve 24 yanlış, B 3.468 doğru ve 23 yanlış kabul verdi. Belirsiz kabuller A'da 2, B'de 2. BPE'ye dönüş sayıları 1.489 ve 1.502.

## Güven kapısı ve çıktı

| Ölçüm | A | B | B eksi A | %95 fark aralığı, adet |
|---|---:|---:|---:|---:|
| Tüm konumlar | 4.995 | 4.995 | +0 | — |
| Kapının puanlayabildiği | 4.992 | 4.992 | +0 | — |
| Sabit koruma | 3 | 3 | +0 | — |
| Doğru kabul | 3.480 | 3.468 | -12 | [-29.00, 2.00] |
| Yanlış kabul | 24 | 23 | -1 | [-3.00, 0.00] |
| Belirsiz kabul | 2 | 2 | +0 | [0.00, 0.00] |
| Doğru yol seçildiği hâlde tüm retler | 1.201 | 1.213 | +12 | [-1.00, 27.00] |
| Bunlardan eşikle reddedilen | 1.198 | 1.210 | +12 | [-1.00, 27.00] |
| Bunlardan sabit korumaya takılan | 3 | 3 | +0 | — |
| Doğru aday yok | 180 | 180 | +0 | — |
| Eksik adayda yanlış kabul | 10 | 10 | +0 | — |
| Aday mevcutken A3 uyuşmazlığı | 128 | 128 | +0 | — |
| BPE'ye dönen konum | 1.489 | 1.502 | +13 | [-2.00, 32.00] |
| Birden fazla BPE kimliği | 1.296 | 1.299 | +3 | — |
| Kaynak hizasında bölünme | 0 | 0 | +0 | — |
| Bu konumların toplam kimlik sayısı | 11.675 | 11.687 | +12 | [1.00, 29.00] |

Etiketi bilinen kabullerde kaynak uyumu A %99,315, B %99,341. Etiketli tüm konumlarda doğru kabul payı A %69,753, B %69,513. İlk seçim veya çıkış yolu 33 adreste değişti.

Yanlış kabullerin içinde doğru adayın bulunmadığı hâller ayrıca sayıldı. Eşik nedeniyle gereksiz ret ve sabit koruma nedeniyle ret ayrı gösterildi. P558'in ön havuzu tam hizalı konumlar içerir. Bir kaynağın birden çok BPE kimliğine dönüşmesi ayrıca sayılır.

## Uyarlama ve sabitlenen eşikler

| Kol | Belge dışı puan | Eğim | Sabit | Eşik | Kabul | Yanlış | Belirsiz | Belge | Wilson alt sınırı |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A | 6160 | 1,069891 | -0,051751 | 0,960634 | 4970 | 32 | 6 | 17 | 0,990037 |
| B | 6160 | 1,072207 | -0,054004 | 0,963025 | 4940 | 31 | 6 | 17 | 0,990205 |

Eşik için 7.024 etiketli, 32 puan dışı ön konum ayrıldı. Uygun eşik bulunamayan kolda otomatik kabul kapalıdır. Wilson sınırı eşik seçiminde kullanıldı. Yeni verilerde başarı garantisi vermez.

## İç grupta olasılık kalitesi

| Kol | Puan | Etiketli ve uygun | Brier | Log kaybı | Ortalama kalibrasyon hatası |
|---|---|---:|---:|---:|---:|
| A | Ham | 4986 | 0,042620 | 0,149352 | 0,009681 |
| A | Kalibre | 4986 | 0,042701 | 0,148789 | 0,008823 |
| B | Ham | 4986 | 0,042766 | 0,149751 | 0,010297 |
| B | Kalibre | 4986 | 0,042844 | 0,149182 | 0,008973 |

Her kolda iki puan aynı etiketli ve puanlanabilir örneklerde ölçüldü. Üç ölçütte de düşük değer daha iyi.

## Ayrı kesitler

| Kesit | Konum | Doğru A / B | Yanlış A / B | BPE A / B |
|---|---:|---:|---:|---:|
| tümü | 4995 | 3480 / 3468 | 24 / 23 | 1489 / 1502 |
| yeni yazım | 944 | 275 / 280 | 0 / 0 | 667 / 662 |
| yeni kök ve yazım | 232 | 47 / 47 | 0 / 0 | 185 / 185 |
| P561 ile ortak | 3344 | 2544 / 2536 | 14 / 13 | 786 / 795 |
| P561 ortak uyuşmazlık | 126 | 0 / 0 | 14 / 13 | 112 / 113 |
| P561 ortak doğru | 3214 | 2544 / 2536 | 0 / 0 | 670 / 678 |
| aday eksiği | 180 | 0 / 0 | 10 / 10 | 170 / 170 |
| belirsiz etiket | 6 | 0 / 0 | 0 / 0 | 4 / 4 |

Kesitler örtüşebilir. P561 ile ortak adresler iki ön havuzun kesişimidir. Yeni kök ölçüsü P561 öğrenme hedefleri ve adayları ile yardımcı örnekleri dikkate alır. Sözlük dışında olma şartı yoktur.

17 belge aynı sırayla eşlenerek 2.000 kez örneklendi. Aralıklar B eksi A farkının %2,5 ve %97,5 yüzdelikleridir. Öncelik yanlış ve belirsiz kabuldedir. Benzer riskte doğru kabulleri, geri dönüşleri ve kalibrasyonu karşılaştıralım. Otomatik kazanan seçilmedi.

Önbellekli iç değerlendirmede öneri ve kodlama süresi A 5.37 sn, B 5.02 sn. Süreler tüm ilgili cümleleri, kimlik sayıları yalnız ön havuzu kapsar.

Yalnız TRAIN iç geliştirme sonuçları. A3 yeniden eğitilmedi. P185, DEV, web, 515 paneli ve kapalı TEST kullanılmadı. Uçtan uca bit/bayt değerlendirmesi ve üretim seçimi yapılmadı.

## Kayıtlar

- karsilastirma.tsv (yerel kayıt)
- guven.tsv (yerel kayıt)
- belgeler.tsv (yerel kayıt)
- degisimler.tsv (yerel kayıt)
- degerlendirme.tsv.gz (yerel kayıt)
- A/model.json (yerel kayıt)
- B/model.json (yerel kayıt)
- [sonuclar.json](runs/20261223T201742946363Z/sonuclar.json)
- [receipt.json](runs/20261223T201742946363Z/receipt.json)
- run.log (yerel kayıt)
