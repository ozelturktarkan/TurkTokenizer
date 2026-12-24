# P254 sonuç incelemesi · 15 Aralık 2026

Koşu raporu (yerel kayıt) ve [sonuç kaydı](runs/20261215T053740284876Z/result.json) doğrulandı. Dört ana makbuz, beş grup makbuzu, 130 girdi özeti ve katman kimlikleri tutarlı. P253’ün tam TRAIN ağırlıkları aynı kaldı. P21 kararlı sürüm olarak seçili. İncelemede kayıtlı sonuçlar kullanıldı. Eğitim ve ölçüm tekrarlanmadı.

**Öneri** Sonraki deneyde P254’ü “çok” için başlangıç noktası, P251’i ek kazanım ve uyuşmazlıkların ortak ölçüm tabanı olarak koruyalım. P254 yanlış kabulleri azaltırken P253’ün doğru kazanımlarının %77,36’sını korudu.

## DEV sonuçları

36 belgedeki 23.478 kaynak konumu P253 arşiviyle tek tek eşleştirildi.

| Ölçü | P251 | P253 | P254 |
|---|---:|---:|---:|
| Doğru tam yol | 19.522 | 19.575 | 19.563 |
| Doğru tam yol / tüm kaynak sözcükleri | %83,15 | %83,38 | %83,32 |
| Referansla uyuşmayan kabul | 155 | 164 | 158 |
| BPE | 3.688 | 3.626 | 3.644 |
| P251’e göre ek kabullerde doğru oranı | — | 53/62 (%85,48) | 41/44 (%93,18) |

P251’in önceki kabullerinin tamamı korundu. Üç belirsiz kabul ve 110 bölünmüş sözcük değişmedi. Bölünmüşlerin üçünde kısmi MORPH var. P249’da kaybolup P251’de geri gelen 436 doğru ve 26 eski uyuşmazlık da korundu.

| “çok” için referans | Ortak öneri | P253 zarf kabulü | P254 zarf kabulü | BPE’ye dönen |
|---|---:|---:|---:|---:|
| Zarf | 54 | 53 | 41 | 12 |
| Belirleyici | 7 | 6 | 2 | 4 |
| Sıfat | 3 | 3 | 1 | 2 |

Altı uyuşmazlık önlendi. Geri çekilen 12 doğrunun ikisi aynı “Çok işe yarıyor !” metninin aynı konumudur. 64 kaynak konumu 63 farklı metin ve konum çiftini temsil eder. Tekilleştirilmiş hesapta 11 farklı doğru kabul kaybedildi. P254’ün 44 ek kabulünün tümü farklı konumlarda.

## Eğitim ve eşik denetimi

212 belge ve 1.385 konum beş gruba ayrıldı. Her model için 1.108 öğrenme ve 277 dışarıda tutulan konum doğrulandı. Aynı belge veya bağlam imzası birden çok grupta bulunmadı. Her TRAIN konumunun tek bir dışarıda tutulmuş puanı var.

| Sol komşusu “en” olmayan grup | P253 → P254 eşiği | TRAIN zarf geçişi | TRAIN zarf dışı geçişi | DEV korunan doğru / kalan uyuşmazlık |
|---|---|---:|---:|---:|
| Sağda isim adayı var | 0,373700 → 0,668114 | 486 → 389 | 151 → 37 | 23 / 3 |
| Sağda isim adayı yok | 0,619123 → 0,848862 | 435 → 239 | 34 → 9 | 18 / 0 |

İlk grupta 550 zarf ve 272 zarf dışı örneğin ortanca puanları sırasıyla 0,791053 ve 0,410108. İkinci grupta iki uyuşmazlık önlenirken dokuz doğru kabul kaybedildi. “en çok” grupları kapalı kaldı. TRAIN puanları eşik seçiminde kullanıldığı için bu sayılar geliştirme ölçümüdür.

**72 ortak CALIB önerisi.** P253’te 18 belgeden 57, P254’te 16 belgeden 34 zarf kabul edildi. Her iki kümede de açılanların tamamı kaynakla uyumlu. Sağda isim adayı bulunan grupta iki bölümden sırasıyla 6 ve 5 belge, diğer açık grupta 7 ve 4 belge destek verdi.

**82 ayrı CALIB kaydı.** Zarf dışı 43 kayıttan eşiği geçenler 21’den 5’e düştü. Bu beş kaydın dördü belirleyici, biri sıfat. Zarf olan 39 kayıtta geçişler 30’dan 17’ye düştü. İki kayıtta puan üretilemedi. Bunlar yalnızca ayrı puan karşılaştırmalarıdır. Gerçek kabul veya DEV kapsamına katılmadı.

## Kalan üç uyuşmazlık

| Konum | Bağlam | “çok” referansı | Sağdaki sözcük için iki A3’ün seçimi |
|---|---|---|---|
| 3.99.38 | çok radikalleştirici bir güç | Belirleyici | İsim |
| 3.144.8 | çok yüzyıllar önce | Belirleyici | İsim |
| 3.252.14 | yönlerinden çok Kral ve heyeti | Sıfat | İsim |

Üçünde de “çok” için doğru referans yolu A1’de mevcut. İki A3 aynı zarf yolunu önerdi ve P254 bunu kabul etti. Kaynak etiketleri değiştirilmedi.

P254 sağ komşunun olası türlerine bakıyor. Sağda isim adayı bulunan grupta 23 doğru kabul de var. Buna karşılık arşivdeki A3 önerilerini komşu konumuyla eşleştirdiğimizde, korunan 41 doğru kabulde iki model sağ sözcük için 26 kez sıfat, 12 kez zarf ve 3 kez fiil yolunu seçmiş. Kalan üç uyuşmazlıkta ikisi de isim yolunu seçmiş. Burada kullanılan bilgi sağ komşunun kabulden önceki önerisidir. Komşu BPE’ye düşse de öneri bulunabilir.

## Geçmiş kontroller ve P255 önerisi

539 tarihsel kontrolün hedef çıktıları ve eşleşme sonuçları değişmedi. Hedef dışındaki dört ek “çok” kabulü P251’in BPE kararına döndü. P244’te hedef 16/16, bütün cümle 4/16. P246’da bilinen 16 düzeltme dışında değişiklik yok. P249’un 16 isim hedefi korundu. Stefan Olsdal ve Creeping Death kayıtlarındaki iki kaynak türü çelişkisi sürüyor.

P255’te sağ sözcük için iki donmuş A3’ün seçtiği türü ayrı bir A2 güven sinyali olarak incele. Önce TRAIN ve CALIB’de belge bazında hem doğru hem yanlış örnek desteğini ölç. Sağ komşunun kaynak etiketini çalışma zamanına verme. DEV’deki üç örnekten doğrudan isim yasağı çıkarma. Yeterli kanıt varsa yalnız P254’ün ek kabullerini yeniden değerlendir. P251’e göre kazanımı, P254’e göre önlenen uyuşmazlığı ve kaybedilen doğruyu birlikte raporla.

Bu ayrım tekrar incelenmiş DEV üzerinde fark edildi. DEV yalnızca regresyon ölçümü için kullanılmalıdır. Bağımsız başarı iddiası yoktur. Kapalı TEST açılmadı.
