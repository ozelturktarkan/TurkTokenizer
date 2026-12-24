# P255 sonuç incelemesi · 15 Aralık 2026

Düzeltilmiş rapor (yerel kayıt) ve [sonuç kaydı](runs/20261215T055734197874Z-report1/result.json) doğrulandı. P255, P254’ün eklediği **41 doğru kabulü korudu ve 3 uyuşmazlığın hiçbirini önlemedi**. Hiçbir geri çekme kuralı etkinleşmedi. Kararlı sürüm P21 olarak kaldı.

## Sağ komşunun türü

P254 eşiğini geçen 674 TRAIN konumunun 628’i zarf, 46’sı zarf dışıydı. İki kolun hedef sözcükte ortak öneri koşulunu karşılayan 470 konumun tamamı referansla uyumlu. Bu alt kümede yanlış kabul örneği yok. Genel TRAIN grubundaki ilişkiyi doğrudan ortak önerilere taşımak bu yüzden riskli.

Sağda isim adayı olan ve solda “en” bulunmayan grupta iki model 58 kez sağ komşu için isim seçti. Bu örneklerin 31’inde “çok” zarf, 27’sinde zarf dışıydı. Zarf dışı örnekler 25 belgeye yayılıyor. Sağda isim seçiminin belge ağırlıklı sıklık farkı +67,76 yüzde puandı. Beş TRAIN grubundan biri sırayla çıkarıldığında fark +62,47 ile +73,54 puan arasında kaldı.

Ancak bu türü otomatik reddetmek ortak CALIB’de iki doğru kabulü geri çekecekti. Bunlar 3.37.36’daki “çekmekten çok dürbünle” ve 3.299.101’deki “çok taciz ediyorlar” kullanımları. Kural bu nedenle devreye girmedi. P254’ün 72 ortak CALIB önerisi içindeki 34 doğru kabulü korundu. Ayrı 82 karşılaştırma konumunda her iki kapıda da önceki puan eşiğini geçen 22 konum kaldı. Bunlar 17 zarf, 4 belirleyici ve 1 sıfat. Bu karşılaştırma gerçek kabul toplamına eklenmedi.

## DEV ve önceki kontroller

23.478 kaynak konumunda 19.563 doğru tam yol (%83,32), 158 uyuşmayan kabul, 3 belirsiz kabul, 3.644 BPE ve 110 bölünmüş sözcük var. Bölünmüşlerin 3’ünde kısmi MORPH var. P254’e göre fiziksel çıktı değişmedi. P251’e göre kazanım 41 doğru ve 3 ek uyuşmazlık. 64 ortak öneri 63 farklı metin ve konum çiftini temsil ediyor. Kalan uyuşmazlıklar 3.99.38 ve 3.144.8’deki belirleyici, 3.252.14’teki sıfat referansları. Üçünde de doğru yol A1’de var.

539 kontrolün gözlenen hedefleri ve eşleşmeleri P254 ile aynı. P244 hedefleri 16/16, bütün cümleler 4/16. P246’da bilinen 16 düzeltme dışında değişiklik yok. P249’da 16/16 isim hedefi ve iki kaynak türü çelişkisi sürüyor. Bunlar tekrar incelenen geliştirme verileridir. Kapalı TEST açılmadı.

## Rapor onarımı

Kullanıcı koşusu (yerel kayıt) 2.479 DEV metnini tamamlayıp sonuçları yazdı. Markdown üretiminde bir döngü değişkeni aynı adlı yordamı gölgeledi. Değişkenin adı düzeltildi. Kuralın etkin olduğu ve olmadığı iki rapor dalı denetlendi.

66 ara kayıt bölümünün tamamı doğrulandı. Eğitim, CALIB, ek karşılaştırma ve DEV tekrarlanmadı. Özgün koşu ve hata günlüğü yerinde duruyor. Rapor yayını (yerel kayıt) eski hazırlık kimliğini ve dosya özetlerini içeriyor. Kapı ve ölçüm verileri birebir aynı. Yeni hazırlıkta yalnızca rapor kodunun özeti değişti. Sonuç JSON’unda yalnız yeni öğrenme makbuzuna işaret eden alan güncellendi. Nihai makbuz, iki aşama makbuzu ve 142 girdi doğrulandı. Başlatıcı tamamlanmış yayını tanıyor.
