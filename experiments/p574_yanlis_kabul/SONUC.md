# P574 · Yanlış kabuller için aday karşılaştırması

P571'in 28.450 konumu yeniden değerlendirildi. Her kolda yalnız karşılaştırma kopyasındaki aday değişir.

| Kol | Kazanım | Kayıp | 42 içinde kazanım | Doğru kabul | Yanlış kabul | Farklı yanlış | Diğer değişim |
|---|---:|---:|---:|---:|---:|---:|---:|
| dar | 15 | 1 | 15 | 22035 | 374 | 0 | 0 |
| iyelik | 15 | 0 | 15 | 22036 | 373 | 0 | 0 |
| ortak | 22 | 5 | 22 | 22038 | 371 | 0 | 0 |

| Kol | 22.021 doğru | 27 engel | 489 tarihsel | 46 kazanım | 42 geri alınan | 98 eksik sabit | Korumalar |
|---|---:|---:|---:|---:|---:|---:|---|
| dar | 22020 | 27 | 489 | 46 | 42 | 98 | incele |
| iyelik | 22021 | 27 | 489 | 46 | 42 | 98 | geçti |
| ortak | 22016 | 27 | 489 | 46 | 42 | 98 | incele |

Dar kol P570 tekrarıdır. İyelik kolu eylem adının kişi ve dış hâlini sınar. Ortak kol buna diğer bağlamları ekler.
42 alternatif ve geri alınmış 42 eski doğru ayrı gruplardır. Tarihsel 489, 484 doğru kabul ve beş BPE konumundan oluşur.
Adayı eksik konumlar ayrı izlendi. Korumaların geçmesi yayın kararı vermez. P571 ve GitHub sürümü değişmedi.
Bu bir DEV ve P225 regresyon ölçümüdür. Yeni A3 veya A2 uygulanmadı. Canlıya aktarım için ayrı kalibrasyon gerekir.
