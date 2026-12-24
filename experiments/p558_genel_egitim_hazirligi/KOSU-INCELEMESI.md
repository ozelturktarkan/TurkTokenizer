# P558 · Kurtarılan hazırlık ve eğitim için kalan veri

[Koşu raporu](SONUC.md) · İlk koşu günlüğü (yerel kayıt) · [Kurtarma makbuzu](runs/20261223T181415162938Z/receipt.json) · [İnceleme makbuzu](kosu_inceleme_makbuzu.json)

P558 tamamlandı. İlk koşu 27.512 cümleyi işlemişti. Yeni koşu dokuz dosyayı kullandı. Sekizinin dosya özeti ilk kayıtla aynı. Eğitim taslağında yalnız hazırlık kimliği ve kurtarma kaydı değişti. İlk dizinler ve başarısız koşunun günlüğü korundu. TRAIN taraması tekrarlanmadı. P559 makbuzu tamamlanmış P558 koşusuna bağlı.

## A1 · Kaynak yolu nerede eksik?

295.907 uygun konumun 468’i karşılaştırma dışında kaldı. Kalan 295.439 konumun 287.389’unda kaynak yolu P21 adayları arasında. Bu, karşılaştırılabilen TRAIN konumlarında %97,28 aday erişimi. Doğru yolun seçilip kabul edilmesi ayrıca ölçülmeli. Bu sayı BPE karşılaştırması için kullanılamaz.

| P21 aday durumu | Konum |
|---|---:|
| Tek aday kaynakla aynı | 77.380 |
| Birden çok aday arasında kaynak var | 210.009 |
| Kök yazımı var, kaynak kök türü yok | 4.427 |
| Kök yazımı yok | 2.749 |
| Kök ve kök türü var, tam yol yok | 874 |
| Kaynak etiketi yok | 255 |
| Desteklenmeyen etiket | 213 |

Bu sayım için P542 ortak kapsamı kullanıldı. P21’in hiç aday üretmediği “vaadetmekte” gibi durumlar ortak kapsamın dışındadır. 8.050 eksiğin %55’inde kök türü ayrışıyor. Seçiciye bulunmayan yolu seçme görevi vermeyelim. Bu grupları yanlış kabul ve BPE’ye dönüş izleminde tutalım.

## A3 ve A2 için taslak

Dört ana rolün altı ikili karşılaştırmasında belge, bağlam, özgün içerik ve Türkçeye göre küçük harfe dönüştürülmüş içerik özetlerinde ortak kayıt bulunmadı. 1.485 tekil izleme adresi ve içerik eşleşmeleri 1.227 cümleye yayılıyor. Aynı örneği iki kez saymamak için gruplar adres üzerinden birleştirildi.

- A3 doğal öğrenme havuzunda 189.155 örnekten 4.661’i ayrıldı. Taslakta 184.494 örnek ve 832.411 aday satırı kaldı. 576 yardımcı örnek ayrı.
- A3 iç değerlendirmesinde önceki 7.053 matris örneğinin 3.706’sı koruma cümlelerinde. Kalan 3.347 örnek ayrı raporlanmalı. Bu yarıdan fazla ayrım sonuçların dağılımını etkileyebilir.
- A2 için ön havuzlar tek adaylı ve doğru adayın bulunmadığı konumları da içerir. A3 matris sayılarıyla aynı kapsamda değiller. Yeni seçicinin skorları ve gerçek kabul koşulları henüz yok.

| A2 rolü | Ön havuz | Kaynak yolu var | Kaynak yolu yok |
|---|---:|---:|---:|
| Uyarlama | 6.165 | 5.944 | 221 |
| Eşik seçimi | 7.024 | 6.800 | 224 |
| İç değerlendirme | 4.989 | 4.809 | 180 |

## Eski A3 karşılaştırmasının yorumu

P543 kayıtlarından kesitler (yerel kayıt) ve toplamlar (yerel kayıt) önceki öğrenme düzenine aittir. Üç rolün toplamı tutarlılık kontrolüdür. Roller yeni uyarlama, eşik ve değerlendirme için ayrı kalır.

| Kesit | Örnek | A | B | B kazanım / kayıp |
|---|---:|---:|---:|---:|
| İç değerlendirme | 7.053 | 6.790 | 6.794 | 5 / 1 |
| İç değerlendirme, koruma dışında | 3.347 | 3.222 | 3.223 | 1 / 0 |
| Üç iç rol | 20.927 | 20.180 | 20.177 | 9 / 12 |
| Üç iç rol, koruma dışında | 12.154 | 11.723 | 11.716 | 2 / 9 |
| Üç iç rol, yeni yüzey | 3.467 | 3.121 | 3.119 | 3 / 5 |
| Üç iç rol, yeni yüzey ve yeni kök | 382 | 322 | 322 | 1 / 1 |

Yeni kök kesiti, önceki doğal öğrenmede ve aday havuzunda görülmeyen, türü sözlükte bulunan köklerle sınırlıdır. Yeni eğitim listesinden sonra üyelikler tekrar çıkarılmalı. Kesitler örtüşüyor. P543 B için tek başına +4 sonucu genel tercih gerekçesi yapmayalım. P543 A iç referans, P185 kendi kapısıyla uçtan uca karşılaştırma tabanı olarak kalsın.

## Karar önerisi

P21 A1 ve BPE sabit kalsın. Önce iki yeni A3 kolu için aynı doğal ve yardımcı kayıtları, girişte gerçekten görülebilen işaretleri ve karşılaştırma ölçülerini sabitleyelim. Eski P543 ağırlıkları daha geniş kapsamda öğrenmişti. Temel kolu da aynı yeni ayrımla kurmak gerekir. Her seçici için ayrı A2 uyarlaması ve eşik kararı gerekir. Önceki kontrolleri koruma ve diğer örneklerdeki kazanım ile kayıpları ayrı raporlayalım. Geliştirmede görülen iç gruplar, DEV ve P225 bağımsız sonuç vermez. Eğitim, kalibrasyon ve TEST erişimi yapılmadı.
