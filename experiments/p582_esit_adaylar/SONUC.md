# P582 · İlk sırayı paylaşan adaylar

Taban P581 koşul ve yüklem koludur. 28.450 DEV ve P225 konumunda 13.374 eşitlik bulundu. 13.318 konumda ek kanıt arandı. 33 bitişik tekrar ve 23 önceki seçim sabit tutuldu. 178 hedefin içindeki iki “şimdi” tekrarı da bu korumaya dahildir.

| Kol | Hedefte kazanım / 178 | Tüm kazanımlar | Kayıp | Farklı yanlış | Diğer değişim | Doğru | Yanlış | BPE |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| P581 | — | — | — | — | — | 22.078 | 331 | 4.634 |
| Dar | 22 | 22 | 0 | 0 | 0 | 22100 | 309 | 4634 |
| Geniş | 34 | 34 | 15 | 0 | 0 | 22097 | 312 | 4634 |

## Hedeflerde ilk ayrım

| Grup | Kol | Konum | Kazanım | Değişmedi | Farklı yanlış |
|---|---|---:|---:|---:|---:|
| kök | Dar | 59 | 4 | 55 | 0 |
| kök | Geniş | 59 | 7 | 52 | 0 |
| kök türü | Dar | 56 | 8 | 48 | 0 |
| kök türü | Geniş | 56 | 11 | 45 | 0 |
| ek zinciri | Dar | 53 | 7 | 46 | 0 |
| ek zinciri | Geniş | 53 | 11 | 42 | 0 |
| son tür | Dar | 10 | 3 | 7 | 0 |
| son tür | Geniş | 10 | 5 | 5 | 0 |

Kaynak adayı 173 konumda tek ve farklı bir token dizisi veriyor. İki konumda taban dizisi ortak, üçünde birden çok fiziksel yol var. Bu beş konumun etkisi ayrıca izlenir. Kolların kazanımları toplanmaz.

## Koruma

| Kol | 22.078 doğru | 27 engel | 489 tarihsel | Önceki 57 | Ortak 2 | Çok yollu 3 | Hedef dışı değişim | Denetim |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| Dar | 22078 | 27 | 489 | 57 | 2 | 3 | 0 | geçti |
| Geniş | 22063 | 27 | 489 | 57 | 2 | 3 | 15 | incele |

Dar kolda DEV'de 4 kazanım ve 0 kayıp, P225'te 18 kazanım ve 0 kayıp var. Kaynakla bire bir hizalanmayan 0 motor kararı değişti.

Geniş kolda DEV'de 6 kazanım ve 14 kayıp, P225'te 28 kazanım ve 1 kayıp var. Kaynakla bire bir hizalanmayan 0 motor kararı değişti.

P581 komşularıyla puanı değişen 1 eşitlikte seçim korunmuştur. Hedef dışındaki tüm değişimler ve farklı yanlışlar inceleme gerektirir. Tarihsel 489 konum 484 doğru kabul ile beş BPE içerir. Gruplar örtüşür.

Bu çalışma geliştirme verisinde yapılmıştır. Kararlar kaydedildikten sonra kaynaklar karşılaştırılmıştır. Bağımsız test, etiket değişikliği, eğitim, kalibrasyon ve yayına aktarım yoktur.
