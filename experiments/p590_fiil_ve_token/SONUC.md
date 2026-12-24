# P590 · Fiillerde çözümleme ve token dizisi

P589 geniş kolunda 22.224 doğru, 185 yanlış kabul ve 4.634 BPE dönüşü vardı. 13 fiil konumunun 11'i DEV, ikisi P225 kaydı.

## Seçilen çözümlemeler ve diziler

| Kol | Morfoloji | Token dizisi | İkisi de | Yalnız morfoloji | Yalnız dizi | Hiçbiri |
|---|---:|---:|---:|---:|---:|---:|
| P589 geniş | 0/13 | 0/13 | 0 | 0 | 0 | 13 |
| Dar | 1/13 | 1/13 | 1 | 0 | 0 | 12 |
| Geniş | 2/13 | 2/13 | 2 | 0 | 0 | 11 |

Morfoloji kanonik anahtarın tamamını, dizi ölçümü sıralı token kimliklerinin tamamını karşılaştırır. Dizinin tek başına eşleşmesi morfoloji kazanımı sayılmaz.

132 adayın 13 tanesi kaynak çözümlemesiyle, 20 tanesi kaynak dizisiyle eşleşiyor. Bunların 7 tanesi yalnız diziyi paylaşıyor. Bu sayımlar aday havuzuna aittir. Seçim başarısı yukarıdaki 13 konumda ölçüldü.

## Konum bazında morfoloji / token dizisi

| Sözcük | Grup | P589 ile kaynak arasındaki fark | Kaynak dizisini paylaşan rakip | Dar | Geniş | Geniş karar |
|---|---|---|---|---|---|---|
| vardıklarını | Destekli | sayı ve iyelik | var | evet / evet | evet / evet | öneri |
| içer | Erteleme | kök | yok | hayır / hayır | hayır / hayır | erteleme |
| ettiklerini | Erteleme | sayı ve iyelik | var | hayır / hayır | hayır / hayır | erteleme |
| bulunmamıştı | Erteleme | kök ve çatı | yok | hayır / hayır | hayır / hayır | erteleme |
| değiştirecek | Erteleme | son tür | var | hayır / hayır | hayır / hayır | erteleme |
| istedikleri | Erteleme | son tür | var | hayır / hayır | hayır / hayır | erteleme |
| sandıkları | Destekli | son tür | var | hayır / hayır | evet / evet | öneri |
| olmaları | Erteleme | sayı ve iyelik | yok | hayır / hayır | hayır / hayır | erteleme |
| koparlar | Erteleme | son tür | var | hayır / hayır | hayır / hayır | erteleme |
| bulunmazken | Erteleme | kök ve çatı | yok | hayır / hayır | hayır / hayır | erteleme |
| kurulabileceğinin | Erteleme | sayı ve iyelik | var | hayır / hayır | hayır / hayır | erteleme |
| anlatıyor | Erteleme | kök ve çatı | yok | hayır / hayır | hayır / hayır | erteleme |
| diliyorum | Erteleme | kök | yok | hayır / hayır | hayır / hayır | erteleme |
| tepesini | Ayrı kontrol | kök | var | hayır / hayır | hayır / hayır | kapsam dışı |
| alanınızda | Ayrı kontrol | kök | var | hayır / hayır | hayır / hayır | kapsam dışı |

### P589'da bağlam desteği alan iki konum

- **vardıklarını** · Dar kolda öneri, geniş kolda öneri. Geniş kolun gerekçesi “yönelme tümleci, karşıtlık ve yeni zaman öbeğiyle tek olay”.
- **sandıkları** · Dar kolda erteleme, geniş kolda öneri. Geniş kolun gerekçesi “komşu adayı · ya da ile sıralanan aynı biçim ve ardından ayrı sıfat-fiil öbeği”.

İki ayrı kontrol 13 fiile veya 132 adaya eklenmedi. Yedi ortak dizi konumu 13 fiilin içindedir. Dar kol güçlü yerel desteği, geniş kol ayrıca zayıf desteği ve BPE komşusu ipuçlarını kullanır. Ortak dizi tek başına seçimi değiştirmez.

## Tüm 28.450 konumda P589 ile karşılaştırma

| Kol | Kazanım | Kayıp | Doğru kabul | Yanlış kabul | BPE | Hedef dışı | Hizasız değişim | Koruma ve kapsam |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| Dar | 1 | 0 | 22.225 | 184 | 4.634 | 0 | 0 | Korundu |
| Geniş | 2 | 0 | 22.226 | 183 | 4.634 | 0 | 0 | Korundu |

| Panel | Kol | Morfoloji | Token dizisi | Farklı anahtar, aynı dizi |
|---|---|---:|---:|---:|
| DEV | P589 geniş | 19.603/19.706 | 19.033/19.078 | 7 |
| DEV | Dar | 19.604/19.706 | 19.034/19.078 | 7 |
| DEV | Geniş | 19.605/19.706 | 19.035/19.078 | 7 |
| P225 | P589 geniş | 2.621/2.703 | 2.628/2.703 | 7 |
| P225 | Dar | 2.621/2.703 | 2.628/2.703 | 7 |
| P225 | Geniş | 2.621/2.703 | 2.628/2.703 | 7 |
| Toplam | P589 geniş | 22.224/22.409 | 21.661/21.781 | 14 |
| Toplam | Dar | 22.225/22.409 | 21.662/21.781 | 14 |
| Toplam | Geniş | 22.226/22.409 | 21.663/21.781 | 14 |

Bu son tabloda referansı belirli ve hizalı morfolojik kabuller ölçüldü. DEV için kaynak anahtarının P578 havuzundaki tekil dizisi kullanıldı. Bağımsız DEV token etiketi yok. Eksik ya da çoklu DEV yolları dizi paydasının dışında. P225 için kayıtlı full_ids kullanıldı. Geleneksel doğru kabul sayısında P225'in tam eşleşme koşulu korunuyor.

## Durumu, seçimi ve kimlikleri korunanlar

| Grup | Başlangıç | Dar | Geniş |
|---|---:|---:|---:|
| Doğru kabul | 22.224 | 22.224 | 22.224 |
| P589 kazanımı | 19 | 19 | 19 |
| P587 kazanımı | 41 | 41 | 41 |
| P588 düzeltmesi | 1 | 1 | 1 |
| Yanlış engelleme | 27 | 27 | 27 |
| Tarihsel eşleşme | 489 | 489 | 489 |
| Tepesini ve alanınızda | 2 | 2 | 2 |
| Diğer 49 konum | 49 | 49 | 49 |
| A1 eksiği | 98 | 98 | 98 |
| Önceki ortak dizi | 12 | 12 | 12 |
| Önceki çoklu yol | 9 | 9 | 9 |
| İkileme | 4 | 4 | 4 |

Listeler kesişir. Tarihsel 489 eşleşme 484 doğru ve beş BPE dönüşü içerir. İki karşıt konum diğer 49 konumun içindedir. 98 A1 eksiği yanlış kabul toplamında kaldı.

DEV ve P225 geliştirme verisidir. Eğitim, kalibrasyon, kapalı TEST ve yayın değişikliği yok.
