# P584 · İlk sırayı paylaşan iki aday

P583 bağlam kolunda 22.112 doğru kabul ve 297 yanlış kabul vardı. Aşağıdaki değişimler aynı 28.450 DEV ve P225 konumuna aittir.

| Kol | Hedef kazanımı | 49 farklı yolda kazanım | Toplam kazanım | Kayıp | Doğru kabul | Yanlış kabul |
|---|---:|---:|---:|---:|---:|---:|
| Dar | 15/52 | 15/49 | 15 | 0 | 22.127 | 282 |
| Geniş | 30/52 | 30/49 | 30 | 0 | 22.142 | 267 |

Her iki kolda 4.634 BPE dönüşü, 1.297 etiketi belirsiz ve 110 bölünmüş konum var.

## Değişimlerin kapsamı

| Kol | DEV kazanım / kayıp | P225 kazanım / kayıp | Farklı yanlış | Diğer değişim | Hedef dışı değişim | Tüm korumalar ve kapsam |
|---|---:|---:|---:|---:|---:|---|
| Dar | 4 / 0 | 11 / 0 | 0 | 0 | 0 | Korundu |
| Geniş | 5 / 0 | 25 / 0 | 0 | 0 | 0 | Korundu |

Hedef dışı değişim sütunu diğer sütunlarla kesişebilir. Bir kolda hiç kayıp olmasa bile farklı bir yanlışa geçiş, diğer değişimler veya hedef dışı bir değişim inceleme gerektirir.

## 50 cümlede 52 konum

18 DEV ve 34 P225 konumunda kaynak adayı ile P583 seçimi arasındaki ilk fark ölçüldü. İki “şimdi” ikileme kontrolüdür. “Düzenli”de kaynak ile taban aynı fiziksel diziyi kullanır. “Baskın”, “indirdiğin” ve “düzenli” için taban seçimi iki liderin dışındadır.

| İlk fark | Kol | Konum | Farklı yol ve açık seçim | Kazanım | Farklı yanlış | Değişmedi |
|---|---|---:|---:|---:|---:|---:|
| kök | Dar | 23 | 23 | 4 | 0 | 19 |
| kök | Geniş | 23 | 23 | 12 | 0 | 11 |
| kök türü | Dar | 16 | 14 | 5 | 0 | 11 |
| kök türü | Geniş | 16 | 14 | 9 | 0 | 7 |
| ek zinciri | Dar | 12 | 12 | 6 | 0 | 6 |
| ek zinciri | Geniş | 12 | 12 | 9 | 0 | 3 |
| son tür | Dar | 1 | 0 | 0 | 0 | 1 |
| son tür | Geniş | 1 | 0 | 0 | 0 | 1 |

## Durumu, seçimi ve kimlik dizisi korunan konumlar

| Grup | Başlangıç | Dar | Geniş |
|---|---:|---:|---:|
| P583 doğru kabulleri | 22.112 | 22.112 | 22.112 |
| Yanlış kabulden BPE'ye dönüşler | 27 | 27 | 27 |
| Tarihsel panel eşleşmeleri | 489 | 489 | 489 |
| P571 sonrasındaki kazanımlar | 91 | 91 | 91 |
| P583 kazanımları | 12 | 12 | 12 |
| P583 ile önlenen kayıplar | 15 | 15 | 15 |
| Üç veya daha çok lider | 92 | 92 | 92 |
| Bitişik “şimdi” tekrarı | 2 | 2 | 2 |
| Aynı kimlik dizisi veren “düzenli” | 1 | 1 | 1 |
| Sıralamada geride | 46 | 46 | 46 |
| Önceki ortak fiziksel diziler | 2 | 2 | 2 |
| Önceki diğer yanlışlar | 7 | 7 | 7 |
| A1'de doğru aday yok | 98 | 98 | 98 |
| “Sık sık” kontrolleri | 10 | 10 | 10 |

Koruma grupları kesişir. Tarihsel 489 eşleşme 484 doğru kabul ve beş BPE dönüşünü kapsar.

## Yöntem ve sınırlar

İki lideri olan 6.299 konumda aynı kurallar kullanıldı. Dar kol, tek adayın güçlü destek aldığı ve diğer adayla tabanın hiç destek almadığı durumda öneri verir. Geniş kol, iki liderden biri diğerini ve tabanı geçtiğinde daha zayıf ipuçlarını da kullanır. Her öneride farklı ve tek bir fiziksel yol gerekir.

Kararlar kapatıldıktan sonra kaynak etiketleri açıldı. Bu veriler kural geliştirme ve regresyon denetiminde kullanıldı. Bağımsız başarı ölçümü yapılmadı. Eğitim, kalibrasyon ve yayın değişikliği yok.

Aday gerekçeleri adaylar_104.tsv, iki kolun değişimleri degisimler.tsv, kayıpları kayiplar.tsv dosyasında bulunur.
