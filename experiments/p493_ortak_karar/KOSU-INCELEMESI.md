# P493 · Ortak karar denetimi

**6.887 izde yol kümesi değişmedi.** Ortak işlev, önceki kararları okumadan 346 öneriyi yeniden üretti. 6.541 izde her iki aşama da çekimser kaldı. Tekilleştirilen 5.966 adresin 293’ünde öneri var. Bu sayılar görülmüş TRAIN kayıtlarında yeniden üretimi gösterir. Ertelemeler doğru karar sayılmadı.

| Grup | İz | Aynı öneri | İki aşamada da erteleme |
|---|---:|---:|---:|
| Kayıtlı sorular | 389 | 232 | 157 |
| Soru dışı paket izleri | 6.445 | 66 | 6.379 |
| Ek TRAIN belgeleri | 53 | 48 | 5 |

Kaynakla fark bulunan 218 sorunun (yerel kayıt) tamamında aynı öneri geldi. 197 adreste 218 soru var. 212 öneri yalnız P484 yoluyla, altısı hem P484 hem kaynakla kesişti. 122 kontrolde (yerel kayıt) 11 uyumlu öneri ve 111 erteleme var. Ters öneri, 24 çiftte ayrışma veya önce boş izlerde yeni öneri yok. Altı açık ilişki ve yedi eski rakip ayrı duruyor.

## 60 varlık adresi

Yedi ana ve 53 ek adreste (yerel kayıt) 53 varlık, iki hareket ve beş erteleme yeniden üretildi. Yedi ana adresin dokuz paket izi zaten ilk iki satıra dahil. Bu alt grup toplama eklenmez.

Özel denetimlerde (yerel kayıt) “statüsüne aykırı bir madde” için yönelme sıfata bağlandı. “İyi hikayeleriniz” için ikinci kişi iyeliği, “değişim çizgileri” için bulunma ve iyelik geçerli kaldı. “Çok sıcakkanlı bir insan” içinde çok sözcüğü sıfatı derecelendiriyor. “Hole varmıştı” ve “Emirgan’a varmıştı” hareket olarak korundu. “Vardı” ve “varsa” için bu grupta açık doğal varış karşı örneği yok.

P489’un 13 ek çekim önerisinden 12’si varlık, biri erteleme. Beş erteleme (yerel kayıt) dört yazım veya aday sınırlaması ile “her zaman” bağlamıdır. Genel çekim işareti gelse bile bu beşinde hareket önerilmedi.

## Tekilleştirilmiş yol envanteri

293 öneri adresinin (yerel kayıt) 82’si tek, 211’i çoklu (yerel kayıt). Aynı adresin farklı görevleri hiçbir yerde farklı yol kümesi üretmedi.

| Çoklu öneri | İz | Adres |
|---|---:|---:|
| Yalnız geniş zaman sonrası son -ken etiketi | 178 | 146 |
| İki gövdeli “kapatırken” | 1 | 1 |
| Ad veya sıfat tabanlı -ken | 5 | 5 |
| Varlık yükleminde ad ve sıfat | 55 | 53 |
| Başka kök, çatı veya tür seçenekleri | 7 | 6 |

İlk 218 soruda 51 tek yol, 156 son etiket çifti ve 11 başka çoklu öneri var. 156 çift 135 adrese karşılık geliyor. 21 “ederken” hem K12.1 hem K10.2 görevinde bulunuyor. Tüm paketler ayrıca 11 farklı adres getiriyor. 156 sorunun kaynak anahtarı 140 kez ad, 16 kez sıfat kökünden başlıyor. P484’ün bunlarda CONV_KEN seçmesi kök farkını kapatmıyor.

P494’te 146 adres ve iki gövdeli “kapatırken” için P21 kayıtlarındaki fiziksel kök ve ek dizilerini karşılaştıracağız. K12.1 tercihini mevcut kararlara dokunmadan sınayacağız. Beş durum örneğinde K12.2 tercihi kaynak yolunu dışarıda bırakabildiği için etkisi ayrı ölçülecek.

Koşu `20261220T211656205848Z` için 2.695 kaynak, 15 paket dosyası, 17 çıktı ve 56 yapay sınama kaydı doğrulandı. Deney tekrarlanmadı. P21, etiketler ve üretim değişmedi. Üç yazım ve 52 eski aday eksiği ayrı. Eğitim, kalibrasyon ve kapalı TEST kullanımı yok.

[Sonuç](SONUC.md) · [Koşu makbuzu](runs/20261220T211656205848Z/receipt.json) · [İnceleme makbuzu](kosu_inceleme_makbuzu.json) · [Özet](kosu_incelemesi.json)
