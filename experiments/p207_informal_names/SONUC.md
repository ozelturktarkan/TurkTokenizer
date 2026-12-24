# P207 · Küçük harfli, kesmesiz yazımda bilinen özel ad yolları

Veri yerel trmor TRAIN arşividir. Sayım birimi kaynak sözcük konumudur. Yan adaylar yalnızca analizde denenir. Ham metin ile P185’in yayımladığı ID’ler korunur.

| Panel | Konum | Eksik arama | Özgün girdide zaten var | Geri gelen doğru yol / eksik doğru yol | Sahte aday açılan / tamamlanan cins isim |
|---|---:|---:|---:|---:|---:|
| Doğal küçük harfli özel ad | 7 | 0 | 0 | 6/7 (%85.71) | — |
| Yazımı dönüştürülmüş özel ad | 2841 | 0 | 0 | 2713/2841 (%95.49) | — |
| Doğal küçük harfli cins isim | 93833 | 0 | — | — | 10653/93833 (%11.35) |

## Yönelme eki taşıyan referanslar

| Panel | Konum | Eksik arama | Özgün girdide zaten var | Geri gelen doğru yol / eksik doğru yol | Sahte aday açılan / tamamlanan cins isim |
|---|---:|---:|---:|---:|---:|
| Doğal küçük harfli özel ad | 1 | 0 | 0 | 1/1 (%100.00) | — |
| Yazımı dönüştürülmüş özel ad | 495 | 0 | 0 | 462/495 (%93.33) | — |
| Doğal küçük harfli cins isim | 9564 | 0 | — | — | 1436/9564 (%15.01) |

## Fiziksel ID ve karşı örnek denetimi

- Kesmesi kaldırılmış örneklerde, özgün yazımın tek anlamlı fiziksel kök ve bütün ek ID’leri 2711/2711 (%100.00) eksik konumda yeniden bulundu. Önceden var 0, özgün yazımda kodlanabilir referans yok 128, özgün fiziksel yol çoklu 2, tamamlanmamış 0.
- Cins isimlerde açılan yeni, birbirinden farklı kök–ek yollarının konumlar üzerinden toplamı 17679. Özgün cins isim yolunun A1’de zaten bulunduğu tamamlanmış konumlarda sahte özel ad oranı 10460/90546 (%11.55).
- Bir özel ad örneğiyle girdi yazımı birebir aynı olan 67 farklı cins isim yazımı var. Bu alt grupta sahte aday 314/345 (%91.01).
- Ayrı ‘tarkana’ kontrolünde sonuç `recovered`, fiziksel sonuç `recovered`. Tarkan + yönelme için tanık ID’leri [(182724, 223480)]. Bu örnek panel sayılarına ayrıca eklenmedi.

## Kapsam

27512 TRAIN cümlesi okundu. Fiziksel sözlükte ilk harfi büyük bir kök biçimi olan 34465 özel ad lemması bulundu. Özel ad örneklerinde tam, çekimli referans yolu aranır. Cins isimlerde tek bir yeni PROPN yolu bile o konumu sahte açılış saydırır. Ölçülen olay aday üretimidir. Referanslar arşivin özgün etiketleridir. Özellikle doğal küçük harfli adlar azsa onların paydası ayrıca okunmalıdır.

| Panel | Farklı girdi yazımı | Bilinen kök koşulunu geçemeyen | Hizalanamayan |
|---|---:|---:|---:|
| Doğal küçük harfli özel ad | 7 | 25 | 0 |
| Yazımı dönüştürülmüş özel ad | 1231 | 2011 | 0 |
| Doğal küçük harfli cins isim | 21768 | 0 | 7 |

Her kaynak konumu ve referansı `observations.jsonl.gz`, her girdinin özgün adayları, eklenen okumaları, fiziksel ID’leri ve denenmiş yazım tanıkları `paths.jsonl.gz` içindedir. Fiziksel tanık ID’leri düzeltilmiş yazıma aittir ve yerleşim/kesme ID’sini içermez.
