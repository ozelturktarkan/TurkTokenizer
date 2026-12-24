# P570 · İyelik ve belirtme

Dar koşul 20 alternatiften **15** tanesini önerdi. Önceki doğrulardan 1 tanesi bozulurdu. Net fark +14.
Geniş koşulda 19 kazanım, 44 kayıp, net -25.
P569 kabul ve BPE kararları sabit. Aşağıdaki değişimler, önerilen adayın mevcut kabulde kullanılması durumunda ne olacağını gösteriyor.

## Kaynakla eşleşen alternatifler

| Koşul | Belirtmeye geçiş / 16 | İyeliğe geçiş / 4 | Kazanım / 20 | Kayıp / 140 | Farklı yanlış | Belirsiz değişim |
|---|---:|---:|---:|---:|---:|---:|
| Dar | 11 | 4 | 15 | 1 | 0 | 0 |
| Geniş | 15 | 4 | 19 | 44 | 0 | 2 |

## Koruma denetimi

| Koşul | Yerel / 140 | Genel / 22.021 | Engelleme / 27 | Panel aynı / 515 | Tarihsel konum aynı / 489 | Panelde doğru / 484 |
|---|---:|---:|---:|---:|---:|---:|
| Dar | 139 | 22.020 | 27 | 515 | 489 | 484 |
| Geniş | 96 | 21.977 | 27 | 515 | 489 | 484 |

P569’da 489 tarihsel eşleşmenin 484’ü doğru kabul, beşi BPE. 27 engelleme P185’e göre 17 eski ve 10 yeni BPE dönüşünden oluşuyor. Her koruma önceki adres ve kimliklerle karşılaştırıldı.

- Dar koşulda 46/46 eski kazanım ve 42/42 geri alınan doğru aynı kalır. En az bir koruma hedefi kaçırılır.
- Geniş koşulda 46/46 eski kazanım ve 42/42 geri alınan doğru aynı kalır. En az bir koruma hedefi kaçırılır.

## Üçüncü yol ve belirsizler

“notları” (DEV/3.320.5/127:134) için kaynağın üçüncü çoğul iyelik yoluyla fiziksel eşleşmesi doğrulandı.
Gerekçe “iki fiilimsi arasında çoğul iyelik rakibi”. Dar kolda aynı, geniş kolda aynı.
Üçüncü yol ayrı izlenir. Dört belirsiz kaynak kabulü kazanım hesabına girmez.

## 28.450 konum

| Çıkış | Doğru | Yanlış | Belirsiz | BPE | Bölünmüş |
|---|---:|---:|---:|---:|---:|
| P569 sabit | 22.021 | 388 | 1.297 | 4.634 | 110 |
| Dar öneri | 22.035 | 374 | 1.297 | 4.634 | 110 |
| Geniş öneri | 21.996 | 413 | 1.297 | 4.634 | 110 |

165 çiftin dışındaki 28.285 konumda aday değiştirilmedi. DEV ve P225 geliştirme verisidir. Kurallar bu örneklerin incelenmesiyle tasarlandı. Bağımsız genelleme sonucu çıkarılamaz.
A3 ağırlıkları, A2 kararları, P21 yolları ve kaynaklar sabittir. Öneriler üretime uygulanmadı. Yeni bir A3 seçicisi kullanılacaksa modele özgü A2 kalibrasyonu ayrıca gerekir. Kapalı TEST açılmadı.

## Dosyalar

Kazanım ve kayıp listeleri iki koşulun birleşimini gösterir. Kalan fırsatlar dar koşula göredir. Her satırda iki koşulun etkisi ayrı yazılır.

- kontroller.json (yerel kayıt)
- izler.jsonl.gz (yerel kayıt)
- iz_makbuzu.json (yerel kayıt)
- [sonuclar.json](runs/20261224T000601079683Z/sonuclar.json)
- karsilastirma.tsv (yerel kayıt)
- kaynak_olcumleri.tsv (yerel kayıt)
- gerekceler.tsv (yerel kayıt)
- kararlar.tsv.gz (yerel kayıt)
- inceleme_165.tsv (yerel kayıt)
- firsat_20.tsv (yerel kayıt)
- koruma_140.tsv (yerel kayıt)
- ucuncu_yol.tsv (yerel kayıt)
- belirsiz_4.tsv (yerel kayıt)
- koruma_22021.tsv.gz (yerel kayıt)
- engellenen_27.tsv (yerel kayıt)
- panel_515.tsv (yerel kayıt)
- kazanim_46.tsv (yerel kayıt)
- geri_alinan_42.tsv (yerel kayıt)
- degisenler.tsv (yerel kayıt)
- kayiplar.tsv (yerel kayıt)
- kazanclar.tsv (yerel kayıt)
- kalan_firsatlar.tsv (yerel kayıt)
- [receipt.json](runs/20261224T000601079683Z/receipt.json)
- run.log (yerel kayıt)
