# P587 · Dört gruptaki 147 karar

P586 bağlam kolu 22.164 doğru, 245 yanlış kabul ve 4.634 BPE dönüşü verdi. Başlangıçtaki 245 yanlış kabulün 147'sinde kaynak adayı vardı. Diğer 98 konum A1 eksikleri olarak ayrıca izleniyor.

| Kol | Hedefte kazanım | Yeni kayıp | Net | Doğru kabul | Yanlış kabul | Korumalar ve kapsam |
|---|---:|---:|---:|---:|---:|---|
| Yerel | 10/147 | 0 | +10 | 22.174 | 235 | Korundu |
| Ek ipucu | 41/147 | 1 | +40 | 22.204 | 205 | İncele |

## “Ne alaka”

P586 zamir seçti. P225 kaynağı zarf bekliyor. Bu konum geride kalan 44 adayın içinde.

- **Yerel** kolunda kaynakla eşleşti. Karar gerekçesi “karşıtlık bağlacından sonra tepki kalıbı ve zarf-fiilli açıklama”.
- **Ek ipucu** kolunda kaynakla eşleşti. Karar gerekçesi “karşıtlık bağlacından sonra tepki kalıbı ve zarf-fiilli açıklama”.

## P586 kayıtlarındaki dört grup

| Grup | Kol | Konum | Kazanım | Farklı yanlış | Değişmedi |
|---|---|---:|---:|---:|---:|
| İlk sırada eşit | Yerel | 94 | 1 | 0 | 93 |
| İlk sırada eşit | Ek ipucu | 94 | 23 | 0 | 71 |
| Kaynak geride | Yerel | 44 | 9 | 0 | 35 |
| Kaynak geride | Ek ipucu | 44 | 17 | 0 | 27 |
| Eski ortak diziler | Yerel | 2 | 0 | 0 | 2 |
| Eski ortak diziler | Ek ipucu | 2 | 0 | 0 | 2 |
| Eski alternatifler | Yerel | 7 | 0 | 0 | 7 |
| Eski alternatifler | Ek ipucu | 7 | 1 | 0 | 6 |

## Kaynak adayının fiziksel yolu

| Grup | Kol | Konum | Kazanım | Farklı yanlış | Değişmedi |
|---|---|---:|---:|---:|---:|
| Tek ve farklı dizi | Yerel | 126 | 10 | 0 | 116 |
| Tek ve farklı dizi | Ek ipucu | 126 | 41 | 0 | 85 |
| Tabanla ortak dizi | Yerel | 12 | 0 | 0 | 12 |
| Tabanla ortak dizi | Ek ipucu | 12 | 0 | 0 | 12 |
| Birden çok dizi | Yerel | 9 | 0 | 0 | 9 |
| Birden çok dizi | Ek ipucu | 9 | 0 | 0 | 9 |

İki tablo aynı 147 konumu farklı açılardan sınıflandırır. İlk gruplamada iki eski ortak dizi kaydı var. Bütün gruplarda kaynak yolunu P586 ile karşılaştırınca 12 ortak dizi bulunuyor. Aynı kimlik dizisine geçen bir tür önerisi uygulanmaz. İlgili öneriler ortak_dizi_12.tsv içinde incelenebilir.

## Değişimler ve denetim

| Kol | DEV kazanım / kayıp | P225 kazanım / kayıp | Farklı yanlış | Diğer değişim | Hedef dışı | Hizalanmayan değişim |
|---|---:|---:|---:|---:|---:|---:|
| Yerel | 2 / 0 | 8 / 0 | 0 | 0 | 0 | 0 |
| Ek ipucu | 10 / 1 | 31 / 0 | 0 | 0 | 1 | 0 |

Hedef dışı değişimler diğer sütunlarla kesişebilir. 1.297 belirsiz konum ve 110 bölünmüş kaynak konumu var.

## Durumu, seçimi ve kimlik dizisi korunanlar

| Grup | Başlangıç | Yerel | Ek ipucu |
|---|---:|---:|---:|
| P586 doğru kabulleri | 22.164 | 22.164 | 22.163 |
| Önlenen yanlış kabuller | 27 | 27 | 27 |
| Tarihsel panel | 489 | 489 | 489 |
| P586 düzeltmeleri | 5 | 5 | 5 |
| P585 kazanımları | 19 | 19 | 19 |
| P571 yanlışlarından P586'da doğru olanlar | 143 | 143 | 143 |
| Doğru ne seçimleri | 76 | 76 | 76 |
| Belirsiz ne kayıtları | 5 | 5 | 5 |
| Kaynak adayı eksik | 98 | 98 | 98 |
| Sık sık kontrolleri | 10 | 10 | 10 |

Listeler kesişir. 489 tarihsel eşleşme 484 doğru kabul ve beş BPE dönüşünü içerir.

## Kapsam ve dosyalar

23.708 kabul birimindeki 73.014 aday incelendi. Bunların 23.706 birimi kaynak konumlarıyla tam hizalandı. İki ayrı birim hizasiz_2.tsv dosyasındadır. Kararlar kapandıktan sonra 28.450 DEV ve P225 konumu ölçüldü.

949 hedef adayının puanları adaylar_949.tsv içinde. Kaynakla yeniden okunmak üzere 31 konum kaynak_inceleme.tsv dosyasına alındı. Bu işaretler etiketleri veya puanlamayı değiştirmedi.

Yerel kol kabul edilmiş komşularla güçlü ve tekil desteği arar. Ek ipucu kolu daha zayıf kanıtı ve BPE komşularının kayıtlı adaylarını da kullanır. İki kol arasındaki fark her iki değişikliği birlikte içerir. Kurallar geliştirmede görülen verilerle değerlendirildi. Bağımsız ölçüm, eğitim, kalibrasyon veya yayın değişikliği yapılmadı.
