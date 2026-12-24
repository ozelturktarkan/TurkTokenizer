# P577 · Ek kararlar ve ayrı ikileme kontrolü

Ana kolda yedi ek konumdan 7 kazanıldı. Önceki doğrulardan 0 kayıp var. Koruma denetimi geçti.

İki kol P576 yapısal tabanından ayrı ayrı başlar. İkileme kontrolü ana sonuca eklenmez.

| Kol | Kazanım | Kayıp | Doğru | Yanlış | BPE | İlk 42 içinde doğru | 11 dışı değişim |
|---|---:|---:|---:|---:|---:|---:|---:|
| P576 yapısal | — | — | 22.049 | 360 | 4.634 | 28 | — |
| Ana kol | 7 | 0 | 22056 | 353 | 4634 | 35 | 0 |
| Yalnız ikileme kontrolü | 2 | 2 | 22049 | 360 | 4634 | 30 | 0 |

| Kol | 22.049 doğru | 27 engel | 489 tarihsel | Önceki 28 | 248 diğer | 98 eksik | Diğer gruba taşan |
|---|---:|---:|---:|---:|---:|---:|---:|
| Ana kol | 22049 | 27 | 489 | 28 | 248 | 98 | 0 |
| Yalnız ikileme kontrolü | 22047 | 27 | 489 | 28 | 248 | 98 | 0 |

489 tarihsel konumun 484'ü doğru kabul, beşi BPE. Koruma grupları örtüşür.

## Yedi ek karar

| Panel | Sözcük | Ana kol | Dayanak |
|---|---|---|---|
| DEV | Bu | kazanım | çekimli ve sıfat-fiil rakipleri, iyelikli yüklem adı |
| DEV | şekeri | kazanım | sıralı öbek, bağlayıcı zarf-fiil ve emir |
| P225 | hızı | kazanım | solda iyelik rakibi ve iki ayrı nesne-yüklem zinciri |
| P225 | Yeni | kazanım | öbek başı, etken sıfat-fiil ve çoğul ad |
| P225 | Böyle | kazanım | öbek başı, etken sıfat-fiil ve çoğul ad |
| P225 | ister | kazanım | yinelenen bağlaç ve iki ayrılma öbeği |
| P225 | kötü | kazanım | zarf ardından öğrenilen geçmiş ve sıfat-fiil rakibi, sıralı öbek |

## Sık sık

Ana kol dört odak konumunun 4 tanesini, P569'daki on konumun 10 tanesini aynı seçim ve kimliklerle korudu.
Aşağıdaki sayılar her öbekteki iki sözcüğün kaynakla uyumunu gösterir. Öbek görevi P569 kaydıdır.

| Küme | Grup | Bağlandığı sözcük | Öbek görevi | Kaynak türü | Taban | Ana kol | Kontrol |
|---|---|---|---|---|---:|---:|---:|
| DEV | ek kontrol | vurguladıkları | sıklık bildiren zarf öbeği | ADJ | 2/2 | 2/2 | 2/2 |
| DEV | ek kontrol | kullanırım | sıklık bildiren zarf öbeği | ADJ | 2/2 | 2/2 | 2/2 |
| DEV | ek kontrol | söylüyormuş | sıklık bildiren zarf öbeği | ADJ | 2/2 | 2/2 | 2/2 |
| DEV | odak | tekrarladıkları | sıklık bildiren zarf öbeği | ADJ | 2/2 | 2/2 | 0/2 |
| P225 | odak | geçiren | sıklık bildiren zarf öbeği | ADV | 0/2 | 0/2 | 2/2 |

Ana kol DEV'de 2 kazanım ve 0 kayıp, P225'te 5 kazanım ve 0 kayıp verdi.

Yalnız ikileme kontrolü DEV'de 0 kazanım ve 2 kayıp, P225'te 2 kazanım ve 0 kayıp verdi.

## Kapsam

28.450 DEV ve P225 konumu üzerinde geliştirme denetimi. Aynı örnekler kuralların tasarımında incelendi. Bağımsız test yapılmadı. P21, P571, kaynak etiketleri ve yayın değişmedi.
İki kolun değişimleri degisimler.tsv ve kayiplar.tsv içinde ayrı sütunlarda yer alır. Ana kol için ek_effect sütununu kullanın.
