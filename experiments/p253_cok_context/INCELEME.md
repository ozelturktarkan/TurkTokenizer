# P253 sonuç incelemesi · 15 Aralık 2026

Koşu raporu (yerel kayıt) ve [sonuç kaydı](runs/20261215T050239990404Z/result.json) doğrulandı. Koşu, öğrenme ve TRAIN makbuzları, 118 girdi özeti, P251 bileşen kimlikleri ve P253’ün P185 A3 bağı tutarlı. İnceleme mevcut kayıtlara dayanıyor. Eğitim ve deney tekrarlanmadı.

**Öneri** P251 karşılaştırma tabanı olarak kalsın. P253’ü kapsam kazanımı ve yanlış kabul maliyeti birlikte ölçülmüş bir deney olarak saklayalım. P21 kararlı sürümü korunuyor.

## DEV’de hangi kararlar değişti?

36 belgedeki 23.478 kaynak konumu P251 arşiviyle eşleştirildi. Bütün değişiklikler BPE’den iki modelin de önerdiği aynı zarf yoluna geçti. Önceki kabullerden hiçbiri geri çekilmedi.

| Ölçü | P251 | P253 | Fark |
|---|---:|---:|---:|
| Doğru tam yol | 19.522 | 19.575 | +53 |
| Doğru tam yol / tüm kaynak sözcükleri | %83,15 | %83,38 | +0,23 puan |
| Referansla uyuşmayan kabul | 155 | 164 | +9 |
| Doğru / referansı çözümlenmiş tam kabuller | %99,21 | %99,17 | −0,04 puan |
| BPE | 3.688 | 3.626 | −62 |

Her iki kolda da 3 belirsiz kabul ve 110 bölünmüş sözcük var. Bunların 3’ünde kısmi MORPH var. Bölünmüş sözcüklerde fiziksel değişiklik yok. P249’un kaybettiği 436 doğru ile geri çektiği 26 eski uyuşmazlık P251’deki gibi kaldı.

| “çok” için kaynak türü | Ortak zarf önerisi | Zarf olarak kabul | BPE |
|---|---:|---:|---:|
| Zarf | 54 | 53 | 1 |
| Belirleyici | 7 | 6 | 1 |
| Sıfat | 3 | 3 | 0 |

Yeni 62 kabulün 53’ü doğru (%85,48). 64 önerinin tamamında doğru oranı %84,38 idi. Kapı yalnız iki öneriyi reddetti. “en çok gol attığı” doğru zarfı ile “çok da kolay” belirleyici referansı BPE’de kaldı. Aynı metin ve konum iki kaynak kaydında yer alıyor. Tekilleştirildiğinde 63 farklı konumda 52 yeni doğru ve 9 uyuşmazlık var.

Doğru kazanımlar 22 belgeye, yeni uyuşmazlıklar 7 belgeye yayıldı. Dokuzunda da doğru yol A1 adayları arasındaydı. İki A3 aynı zarf yolunu seçti ve A2 bu yolu kabul etti. Altı belirleyici ve üç sıfat etiketi mevcut kaynakla yapılan karşılaştırmayı ifade eder. Etiketler değiştirilmedi.

## Eşiğin dayandığı kanıt

TRAIN’de 212 belgeden 1.385 konum kullanıldı. Kullanılabilir komşu bilgisi bulunmayan 42 konum model dışında kaldı. TRAIN ile CALIB ve DEV bağlam imzaları arasında örtüşme bulunmadı. Aşağıdaki TRAIN sayıları bütün uygun kullanımları, CALIB ve DEV sayıları ise P252’nin kapı öncesi ortak zarf önerilerini kapsıyor.

| Sol bağlam ve sağ isim adayı | TRAIN zarf / toplam | CALIB zarf / toplam | CALIB kararı | DEV yeni doğru / uyuşmazlık |
|---|---:|---:|---|---:|
| Sol “en” dışında, isim adayı var | 550 / 822 | 24 / 24 | Açık | 26 / 7 |
| Sol “en” dışında, isim adayı yok | 457 / 509 | 33 / 33 | Açık | 27 / 2 |
| “en çok”, isim adayı var | 39 / 46 | 6 / 12 | Kapalı | 0 / 0 |
| “en çok”, isim adayı yok | 7 / 8 | 2 / 2 | Kapalı | 0 / 0 |

Açılan iki grupta CALIB’in 18 belgesindeki 57 örneğin tamamı zarftı. Eşikler bu yüzden gruplardaki en düşük gözlenen puanlara indi. Yanlış önerilerin hangi puanlarda çıkacağı bu gruplarda sınanamadı. CALIB’in yedi uyuşmazlığından altısı kapalı “en çok” grubunda, biri sağ komşusu olmayan konumdaydı.

3.195 çıkarıldığında altı uyuşmazlık da ilgili gruptan kalkıyor, ancak öğrenme bölümünde bu grup için örnek bulunmadığından kapı yine kapalı kalıyor. Diğer “en çok” grubunda iki CALIB bölümünün her birinde yalnız birer belge var. 3.145 veya 3.112 çıkarıldığında ilgili açık grubun eşiği yükseliyor. Tek belge çıkarma kayıtlarında hiçbir grubun açık veya kapalı durumu değişmiyor.

Dokuz uyuşmazlığın hiçbirinin komşu özellikleri CALIB’de birebir görülmemiş. Aynısı 53 doğru kazanımın 43’ü için de geçerli. Sadece birebir eşleşmeleri kabul etmek kazanımın büyük kısmını dışarıda bırakır.

## Geçmiş kontroller

539 kontrolün hedef çıktıları ve eşleşme sonuçları P251 ile aynı. Hedef dışındaki dört “çok” konumu farklı fiziksel çıktı verdi. Bu dört konum DEV sayısına eklenmedi. P244’te hedef rota ve ID eşleşmesi 16/16, bütün cümle 4/16. P246’da bilinen 16 düzeltme dışında değişiklik yok. P249’da isim hedefleri 16/16 ve kaynakla çelişen iki tür kaydı sürüyor.

## P254 önerisi

P253’ün kaydettiği komşu özelliklerini kullanarak TRAIN belgelerini gruplara ayır. Her grubun güven puanını, o gruptaki belgeler olmadan öğrenilmiş A2 modeliyle üret. Bu şekilde hem doğru hem yanlış önerilerin puanlarını karşılaştır. Özellikle sağda isim adayı olan gruptaki 272 zarf dışı TRAIN örneğini görünür tut.

CALIB’de ortak zarf kapsamı dışında birebir hizalanmış 82 “çok” kaydı daha var. Bunların 39’u zarf, 32’si belirleyici, 9’u sıfat ve 2’si özel isim. Bu kayıtları ayrı bir karşılaştırma grubunda incele. Bunları P251’in reddettiği 72 ortak zarf önerisine ekleyerek kapsam veya doğruluk hesabı yapma. Kararı DEV öncesinde sabitle. P251’e göre doğru kazanımı, P253’e göre önlenen uyuşmazlığı ve kaybedilen doğru kabulü birlikte bildir.

Konu seçiminde DEV etkili oldu. DEV yalnızca geliştirme ve regresyon verisidir. CALIB daha önce kullanıldı. Kapalı TEST açılmadı.
