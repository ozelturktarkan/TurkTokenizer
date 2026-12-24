# P586 · Ne, her ne kadar ve bağlaçlar

P585 geniş kolunda 22.159 doğru ve 250 yanlış kabul vardı. 82 hedefin 71'i doğru, altısı yanlış, beşi etiketi belirsizdi. Tüm karşılaştırmalar aynı 28.450 DEV ve P225 konumuna aittir.

| Kol | Geri kazanım | Diğer dört yanlışta kazanım | Yeni kayıp | Doğru kabul | Yanlış kabul | Eski 19 kazanım |
|---|---:|---:|---:|---:|---:|---:|
| Kalıp | 2/2 | 0/4 | 0 | 22.161 | 248 | 19/19 |
| Bağlam | 2/2 | 3/4 | 0 | 22.164 | 245 | 19/19 |

Geri kazanım, iki eski kayıpta P584'ün durum, çözümleme ve kimlik dizisinin aynen geri gelmesini gerektirir. İki kol da 4.634 BPE dönüşü, 1.297 etiketi belirsiz ve 110 bölünmüş konum içerir.

## 82 hedefteki dağılım ve kapsam

| Kol | Doğru | Yanlış | Belirsiz | DEV kazanım / kayıp | P225 kazanım / kayıp | Farklı yanlış | Diğer değişim | Hedef dışı | Korumalar |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Kalıp | 73 | 4 | 5 | 2 / 0 | 0 / 0 | 0 | 0 | 0 | Korundu |
| Bağlam | 76 | 1 | 5 | 2 / 0 | 3 / 0 | 0 | 0 | 0 | Korundu |

## Yazım

| Grup | Kol | Toplam | Kazanım | Kayıp | Değişmedi | Diğer |
|---|---|---:|---:|---:|---:|---:|
| ne | Kalıp | 67 | 2 | 0 | 65 | 0 |
| ne | Bağlam | 67 | 4 | 0 | 63 | 0 |
| Ne | Kalıp | 12 | 0 | 0 | 12 | 0 |
| Ne | Bağlam | 12 | 1 | 0 | 11 | 0 |
| NE | Kalıp | 3 | 0 | 0 | 3 | 0 |
| NE | Bağlam | 3 | 0 | 0 | 3 | 0 |

## Bağlam

| Grup | Kol | Toplam | Kazanım | Kayıp | Değişmedi | Diğer |
|---|---|---:|---:|---:|---:|---:|
| derece | Kalıp | 1 | 0 | 0 | 1 | 0 |
| derece | Bağlam | 1 | 1 | 0 | 0 | 0 |
| diğer | Kalıp | 58 | 0 | 0 | 58 | 0 |
| diğer | Bağlam | 58 | 0 | 0 | 58 | 0 |
| her ne kadar | Kalıp | 2 | 2 | 0 | 0 | 0 |
| her ne kadar | Bağlam | 2 | 2 | 0 | 0 | 0 |
| ne de | Kalıp | 4 | 0 | 0 | 4 | 0 |
| ne de | Bağlam | 4 | 0 | 0 | 4 | 0 |
| ne kadar | Kalıp | 11 | 0 | 0 | 11 | 0 |
| ne kadar | Bağlam | 11 | 0 | 0 | 11 | 0 |
| ne … ne de | Kalıp | 1 | 0 | 0 | 1 | 0 |
| ne … ne de | Bağlam | 1 | 1 | 0 | 0 | 0 |
| ne … nede | Kalıp | 1 | 0 | 0 | 1 | 0 |
| ne … nede | Bağlam | 1 | 1 | 0 | 0 | 0 |
| tekrar | Kalıp | 4 | 0 | 0 | 4 | 0 |
| tekrar | Bağlam | 4 | 0 | 0 | 4 | 0 |

## Seçimi ve kimlik dizisi korunanlar

| Grup | Başlangıç | Kalıp | Bağlam |
|---|---:|---:|---:|
| P585 doğru kabulleri | 22.159 | 22.159 | 22.159 |
| Önlenen yanlış kabuller | 27 | 27 | 27 |
| Tarihsel panel | 489 | 489 | 489 |
| P585 kazanımları | 19 | 19 | 19 |
| P585 geniş kolunun ek kazanımları | 10 | 10 | 10 |
| P571 yanlışlarından P585'te doğru olanlar | 140 | 140 | 140 |
| İkinci ne bağlacı | 1 | 1 | 1 |
| Önceki doğru ne seçimleri | 71 | 71 | 71 |
| Etiketi belirsiz ne konumları | 5 | 5 | 5 |
| Ay, sorun ve marka | 3 | 3 | 3 |
| Kaynak incelemesi | 7 | 7 | 7 |
| A1 aday eksikleri | 98 | 98 | 98 |

Gruplar kesişir. 489 tarihsel eşleşme 484 doğru kabul ve beş BPE dönüşünü içerir. 21 eski değişimin üçü 82 ne konumuna dahildir. Belirsiz kayıtların değişmesi kazanım sayılmaz.

## Yöntem

74 cümledeki 507 aday yolu incelendi. Kalıp kolu yalnız “her ne kadar” içindeki eksiz ad önerisini koşul ve bağlaç desteğiyle geri alabilir. Bağlam kolu ayrıca paralel yargıları ve derece zarfı olasılığını değerlendirir. Bitişik yazım ve BPE komşularının seçimi değişmez.

Karar gerekçeleri inceleme_82.tsv dosyasındadır. İki eski kayıp geri_alma_2.tsv, P585 değişimleri p585_degisiklik_21.tsv dosyasında izlenir. Geliştirmede görülen veriler kullanıldı. Bağımsız değerlendirme, eğitim, kalibrasyon ve yayın değişikliği yok.
