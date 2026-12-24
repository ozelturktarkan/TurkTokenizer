# P167 sonuç incelemesi

Koşu `20261128T013011093942Z` COMPLETE: CPU'da 82,906 saniye; yeni A3/A2 eğitimi ve eşik ayarı yok. Bu incelemede koşu yeniden çalıştırılmadı.

**A2 kapsam ayrımı hedefi geçti.** A3 puanları değişmeyen 23.102 DEV biriminin seçilen yolu ve kabul bayrağı P21 ile aynı. P166'nın kaybettiği altı kabul geri geldi: sindirilebildiği, kriterler, DENGE, söyleyenlerden, İstatistik, içte. Önceki kayıt hesabı, gerçek kapı çağrıları ve canlı çalışma yolu kontrolüyle doğrulandı.

| Kontrol | Doğru seçim P21 → P167 | Doğru kabul P21 → P167 |
|---|---:|---:|
| İki radikal | 0 → 2 | 0 → 2 |
| 59 ADJ | 59 → 59 | 58 → 58 |
| 45 NOUN | 45 → 45 | 45 → 45 |
| Altı A2 kaybı | 6 → 6 | 6 → 6 |

104 kontrolün tek tek yolları ve kabul kararları da denetlendi; yalnız toplam eşitliğine bakılmadı. 154 canlı puan/kapı kontrolü geçti: CALIB'de 8 değişen, 5 değişmeyen; DEV'de 17 değişen, 124 değişmeyen örnek. Koşunun yanlış A2 eşleşmesi reddi ve 5 cümlede kayıpsız geri dönüş kontrolleri de geçmiş.

## Tam DEV ve kalan sorun

| Ölçüm | P21 | P166 | P167 |
|---|---:|---:|---:|
| Kaynakla uyumlu seçim | 21.073 | 21.076 | 21.076 |
| Kaynakla uyumlu kabul | 19.295 | 19.290 | 19.296 |
| Referansla uyuşmayan kabul | 174 | 174 | 174 |
| Referansı belirsiz kabul | 3 | 3 | 3 |

P167, P166'ya göre +6; P21'e göre net +1 kaynak uyumlu kabul sağlıyor. Ek yanlış kabul yok; eski 174 uyuşmayan kabul de düzeltilmiş değil. A3 değişmedi: 10 kaynak seçim kazancı/7 kayıp, net +3 seçim sürüyor. Üç doğru kabul kazancına karşılık iki çekirdek kabulü hâlâ kayıp (`3.58.5:4`, `3.58.13:16`). Çekirdek değerler / çekirdek değerlerini bağlamlarının tür geleneği önceki incelemede kesinleştirilmemişti; bu turda referanslar veya sayımlar değiştirilmedi.

DEV kapısı 22.587 birimde P21 dalını, 17 birimde P166 dalını kullanmış; 515 birim ortak güvenlik kontrollerinde reddedilmiş. Bu 515, ayrı bir yönlendirme hatası değildir. Kural dışında kalan kabul kaybı artık sıfırdır.

## CALIB sınırı

27.336 CALIB biriminde kaynakla uyumlu seçim 25.234→25.228, doğru kabul 23.172→23.169. Uyuşmayan kabul 206 ve belirsiz kabul 5 sabit. Değişmeyen 27.328 birimdeki kabul sayıları ve doğruluk dağılımları korunmuş. Değişmiş 4 fit ve 4 threshold örneğinin hiçbirisi yeni kapıda kabul edilmemiş.

Üç eski kaynak uyumlu kabul kaybı lirik, tilki ve hasıl örneklerinde. Önceki ajan incelemesinde lirik kaynak NOUN etiketi şüpheliydi; tilki hayvan listesinde NOUN okumasını güçlü biçimde destekliyordu; hasıl olur birleşik yüklemindeki tür ayrımı kesinleştirilmemişti. Bunlar topluca temiz üç model hatası veya temiz üç referans hatası sayılmadı. Dar dalın 4+4 örneği ve etiket sorunları güvenilirlik iddiası için yeterli değil.

Sonuç: A2'nin değişmeyen kararları bozma sorunu bu ölçümde giderildi. Kalan sorun A3'ün yerel ADJ üstünlüğünü isim bağlamlarına da uygulaması; A2 kapsam ayrımı bunu çözmüş sayılmaz. P21 kararlı sürüm olarak kalır. Tekrar kullanılan CALIB/DEV üzerinde elde edilen bu sonuç bağımsız test başarısı veya üretime terfi gerekçesi değildir.

## Bütünlük

13 koşu çıktısının hash'i, 213 sabit kaynak ve P21'in 166 kilitli dosyası yeniden doğrulandı. Önceki koşu/model/etiketler değişmedi. `review.json` özet ve kalan kabul kayıplarını kaynak dosya hash'leriyle saklar. Yeni pilot, eğitim veya çalışma zamanı değişikliği yapılmadı.
