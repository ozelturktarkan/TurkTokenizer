# P585 · İki ve daha çok adayın ilk sırayı paylaştığı konumlar

P584 geniş kolunda 22.142 doğru kabul ve 267 yanlış kabul vardı. Aşağıdaki değişimler aynı 28.450 DEV ve P225 konumuna aittir.

| Kol | İkili | Çoklu | Hedefte kazanım | 107 farklı yolda kazanım | Toplam kazanım | Kayıp | Doğru kabul | Yanlış kabul |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Dar | 0/22 | 9/92 | 9/114 | 9/107 | 9 | 2 | 22.149 | 260 |
| Geniş | 1/22 | 18/92 | 19/114 | 19/107 | 19 | 2 | 22.159 | 250 |

Her iki kolda 4.634 BPE dönüşü, 1.297 etiketi belirsiz ve 110 bölünmüş konum var.

## Değişimlerin kapsamı

| Kol | DEV kazanım / kayıp | P225 kazanım / kayıp | Farklı yanlış | Diğer değişim | Hedef dışı değişim | Tüm korumalar ve kapsam |
|---|---:|---:|---:|---:|---:|---|
| Dar | 0 / 2 | 9 / 0 | 0 | 0 | 2 | İncele |
| Geniş | 1 / 2 | 18 / 0 | 0 | 0 | 2 | İncele |

Hedef dışı değişim sütunu diğer sütunlarla kesişebilir. Bir kolda hiç kayıp olmasa bile farklı bir yanlışa geçiş, diğer değişimler veya hedef dışı bir değişim inceleme gerektirir.

## 109 cümlede 114 konum

48 DEV ve 66 P225 konumunda kaynakla P584 arasındaki ilk fark izlendi. İki ikileme konumu, tabanla aynı diziyi veren iki kaynak ve birden çok fiziksel yolu olan üç kaynak ayrı değerlendirildi. Diğer 107 kayıtta farklı bir tekil yol olması kazanım garantisi vermez.

Kaynak denetimi için 7 hedef işaretlendi. Bu kayıtların adayları ve gerekçeleri kaynak_inceleme.tsv dosyasında. Etiketler ve puanlama değiştirilmedi.

| İlk fark | Kol | Konum | Farklı yol ve açık seçim | Kazanım | Farklı yanlış | Değişmedi |
|---|---|---:|---:|---:|---:|---:|
| kök | Dar | 40 | 40 | 5 | 0 | 35 |
| kök | Geniş | 40 | 40 | 12 | 0 | 28 |
| kök türü | Dar | 36 | 31 | 4 | 0 | 32 |
| kök türü | Geniş | 36 | 31 | 7 | 0 | 29 |
| ek zinciri | Dar | 33 | 33 | 0 | 0 | 33 |
| ek zinciri | Geniş | 33 | 33 | 0 | 0 | 33 |
| son tür | Dar | 5 | 3 | 0 | 0 | 5 |
| son tür | Geniş | 5 | 3 | 0 | 0 | 5 |

## Durumu, seçimi ve kimlik dizisi korunan konumlar

| Grup | Başlangıç | Dar | Geniş |
|---|---:|---:|---:|
| P584 doğru kabulleri | 22.142 | 22.140 | 22.140 |
| Yanlış kabulden BPE'ye dönüşler | 27 | 27 | 27 |
| Tarihsel panel eşleşmeleri | 489 | 489 | 489 |
| P571 sonrasındaki kazanımlar | 121 | 121 | 121 |
| P584 kazanımları | 30 | 30 | 30 |
| P584 geniş kolundaki ek kazanımlar | 15 | 15 | 15 |
| Bitişik “şimdi” tekrarı | 2 | 2 | 2 |
| Tabanla aynı kimlik dizisi | 2 | 2 | 2 |
| Birden çok fiziksel yol | 3 | 3 | 3 |
| P584 kaynak incelemesi (marka) | 1 | 1 | 1 |
| Sıralamada geride | 46 | 46 | 46 |
| Önceki ortak fiziksel diziler | 2 | 2 | 2 |
| Önceki diğer yanlışlar | 7 | 7 | 7 |
| A1'de doğru aday yok | 98 | 98 | 98 |
| “Sık sık” kontrolleri | 10 | 10 | 10 |

Koruma grupları kesişir. Tarihsel 489 eşleşme 484 doğru kabul ve beş BPE dönüşünü kapsar.

## Yöntem ve sınırlar

İlk sırada eşitlik bulunan 13.374 konumda aynı kurallar kullanıldı. Dar kol, tek adayın güçlü destek aldığı ve diğer adaylarla tabanın hiç destek almadığı durumda öneri verir. Geniş kol, bir aday tüm rakiplerini ve tabanı geçtiğinde daha zayıf ipuçlarını da kullanır. Her öneride tabandan farklı ve tek bir fiziksel yol gerekir. Yeni yolu bir başka lider de kullanıyorsa yalnız geniş kol öneri verebilir.

Kararlar kapatıldıktan sonra kaynak etiketleri açıldı. Bu veriler kural geliştirme ve regresyon denetiminde kullanıldı. Bağımsız başarı ölçümü yapılmadı. Eğitim, kalibrasyon ve yayın değişikliği yok.

Aday gerekçeleri adaylar_687.tsv, iki kolun değişimleri degisimler.tsv, kayıpları kayiplar.tsv dosyasında bulunur.
