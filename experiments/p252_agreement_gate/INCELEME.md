# P252 sonuç incelemesi · 15 Aralık 2026

Koşu raporu (yerel kayıt) ve [sonuç kaydı](runs/20261215T041314634584Z/result.json) incelendi. Koşu, öğrenme ve TRAIN makbuzları ile 99 girdinin SHA-256 özetleri doğrulandı. P251 katman kimlikleri, P252’nin P185 A3 bağı ve kapı özeti tutarlı. Hazır kararlar okundu. Yeni eğitim veya ölçüm yapılmadı.

**Karar önerisi** P251 deney tabanı olarak kalsın. P21 kararlı sürümü korunuyor. P252 aynı DEV üzerinde ek doğru kabul sağlamadı ve 4 yeni uyuşmazlık açtı.

## Karar denetimi

36 belgedeki 23.478 kaynak konumu yeniden sayıldı. P251 ve P252’de 19.522 doğru kabul (%83,15), 3 belirsiz kabul ve 110 bölünmüş sözcük var. Bölünmüşlerin 3’ünde kısmi MORPH bulunuyor. Uyuşmayan kabul 155’ten 159’a çıktı. BPE 3.688’den 3.684’e düştü. Önceden kabul edilen hiçbir yol değişmedi.

- P249’un eklediği 194 doğru kabulün 193’ü kapıya ulaştı. Hiçbiri açılmadı. “dokunuyor” için P185 ve P249 ayrı kökler seçtiğinden bu örnek kapsam dışında kaldı.
- 53 uyuşmazlığın tamamı kapıya ulaştı. 4’ü açıldı. Doğru yol 33 konumda A1’de vardı, 20 konumda yoktu. Bu 20 konum seçici hatası sayılmaz.
- 246 kaynak konumu 245 farklı metin ve konum çiftine karşılık geliyor. 3.139.99 ile 3.139.239 aynı metni paylaşıyor. P251’in geri aldığı 436 doğru kabul ve 26 eski uyuşmazlık korundu.

| Kaynak | Bağlam | Ortak öneri | Referans |
|---|---|---|---|
| 3.86.21 | sahip olduğu konusunda | sıfat | isim |
| 3.194.17 | öldükten ancak 15 yıl sonra | bağlaç | zarf |
| 3.139.207 | İlk olarak | sıfat | zarf |
| 3.170.47 | İlk olarak | sıfat | zarf |

Dört konumun tamamında doğru yol A1’de mevcut. İki A3 aynı yanlış yolu seçti. P251 BPE kullanırken P252 bu yolu kabul etti. Dördü de en yüksek puanlı dört DEV önerisi. Sabit sıralamada eşiği düşürmek bu hataları korur. Eşiği yükseltmek doğru kabul kazandırmaz.

## Eşik ve geçmiş kontroller

TRAIN ön modeli 51 belgedeki 30.709 öneriden öğrendi. CALIB’in 24 öğrenme belgesinin 22’sinde 167 uygun örnek, 17 eşik belgesinin 16’sında 123 uygun örnek çıktı. Eşiği geçen tek örnek 3.299 belgesindeki “Çok” oldu. Bu tek örneğin doğru olması, 0,960565 puanını genellenebilir bir güven sınırı yapmıyor.

539 kontrolün eşleşme sonuçları ve gözlenen hedefleri P251 ile aynı. P244’te fiziksel hedef 16/16, bütün cümle 4/16. P246’da bilinen 16 düzeltme dışında değişiklik yok. P249’da isim ID’si 16/16, Stefan Olsdal ve Creeping Death kayıtlarındaki iki kaynak türü çelişkisi sürüyor.

## P253 için öneri

“çok” sözcüğünde iki modelin zarf önerdiği örnekler CALIB’de 19 belgeye yayılan 72 konum içeriyor. 65’i referansla uyumlu. Eşik bölümündeki 6 uyuşmazlığın tamamı 3.195 belgesindeki “en çok” bağlamında. DEV’de bu zarf önerilerinin 54’ü doğru, 7’sinde referans belirleyici, 3’ünde sıfat. İki modelin belirleyici önerdiği bir başka doğru konum bu sayıların dışında.

Önce TRAIN ve CALIB kayıtlarında “çok” için sağ ve sol komşuların, özellikle takip eden sözcüğün aday türlerinin, zarf ile belirleyici veya sıfat kullanımını farklı belgelerde ayırıp ayıramadığını incele. Tek bir belgenin etkisini ayrı göster. Yeterli kanıt çıkarsa yalnızca P251’in reddettiği ortak zarf yolunu değerlendiren bir A2 deneyi hazırla. “en çok” için bu bulgudan otomatik yasak çıkarma. DEV’deki gözlem konu seçimini etkiledi. DEV yalnız regresyon verisidir. Kapalı TEST kullanılmadı.
