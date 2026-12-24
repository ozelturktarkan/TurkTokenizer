# P517 · Tamlayan doğrulandığında sağdaki sözcük ne kadar belirginleşiyor?

**1.059 konumun 48’inde yeni üçüncü tekil önerisi geldi.** 48’i de sağdaki kaynak kişiyle uyuştu. 47’sinde soldaki ilgi yolunun tamamı da kaynakla eşleşti. İkinci tekil etiketli dört konumda karar ertelendi. Kural bu örnekleri üçüncü tekile yönlendirmedi.

[Koşu raporu](SONUC.md) · 65 yeni işaret (yerel kayıt) · İki ayrı sekizli grup (yerel kayıt) · Zarf adayı bulunan 2.339 konum (yerel kayıt) · [İnceleme sayıları](kosu_incelemesi.json)

## Kapsam ve karşılaştırma

| Grup ve yöntem | Öneri | Sağ kişi uyumu | Ters yön | Aynı adreslerde sabit üçüncü tekil uyumu | Sol yol ve sağ kişi birlikte | Erteleme |
|---|---:|---:|---:|---:|---:|---:|
| 1.059 ana, P516 ham işaretleri | 1.059 | 1.051 | 8 | 1.055 | 803 | 0 |
| 1.059 ana, P517 | 48 | 48 | 0 | 48 | 47 | 1.011 |
| 1.059 ana, dar hedef | 6 | 6 | 0 | 6 | 6 | 1.053 |
| 995 süzülmüş, P516 ham işaretleri | 995 | 987 | 8 | 991 | 761 | 0 |
| 995 süzülmüş, P517 | 47 | 47 | 0 | 47 | 46 | 948 |
| 995 süzülmüş, dar hedef | 6 | 6 | 0 | 6 | 6 | 989 |

P517 ana grubun %4,53’üne öneri verdi. Bu adreslerde sabit üçüncü tekil de 48 uyum sağlıyor. P517 yalnız üçüncü tekil önerebildiğinden bulgu, hangi örneklerde kararın ertelendiğiyle ilgili. İki kişi arasında genellenebilir bir seçim üstünlüğü gösterilmedi. Süzülmüş grup ve dar hedef üst satırlardaki konumları yeniden kullanıyor.

- 48 öneri 30 belgede 17 farklı hedef yazımına dağıldı. Solda 27 kez tek yol vardı. 21 kez ilgi ekinden önceki iyelik kişisi veya sayısı değişebiliyordu. Kural iç iyeliği seçmedi.
- Tek eksik sol yol “tamamının yerinde” (yerel kayıt) örneğinde, `2.1.3394/12` adresinde. Kaynak “tamam”ı ad köküyle başlatıyor. İki aday da sıfattan ada geçiyor. Sağda “yerinde” için kişi tutuyor. Solda başlangıç türü eksikliği var. Bu örnekte “yerinde yükseltme” de bir öbek oluşturabildiği için kişi eşleşmesinden sözdizimsel bağ çıkarılamaz.
- 1.011 ertelemenin 893’ünde rakip çözümleme, 114’ünde dış ilgi kanıtı eksikliği, dördünde uzak zamir bağlantısı var. Rakip yolların bulunduğu 893 konumun 759’unda soldaki kaynak ilgi yolu adaylar arasında mevcut. Bir adayın varlığı, onu rakiplerinden ayırmak için yeterli olmuyor.

## Aynı sayıda iki ayrı sorun

İlk sekiz işaret (yerel kayıt) P516’da öneriye dönüşmeden ertelenmişti. P517 de sekizini erteledi.

- **“Yayın adresini”** örneğinde ilgi ekini taşıyan yol “yay + ın”. Kaynak, eksiz “yayın” adını seçmiş. Kural bir kökün ekini diğerine taşımadı.
- **“Erişimin sınırlandırılacağından”** örneğinde “erişim” adı ve “er” eyleminden türeyen yol ilgi eki taşıyor. Ayrıca “erişim” için ikinci tekil iyelik okuması var. Kaynağın ilgi yolu mevcut, rakipler de mevcut.
- Bu ikisiyle birlikte “Ahırın parmaklığında” ve “bağın adresini” ikinci tekil etiketli dört hedefi oluşturuyor. Diğer dört hedefte “senin” ile arasına sözcük giren ikinci tekil işareti kaynakla çelişmişti. P517 uzak bağı ayrıca değerlendirmeye bıraktı.

**Önceden verilmiş sekiz uyuşmazlık (yerel kayıt) hâlâ açık.** Yeni kural da “hattının kullanılmadığından”, “paketinin sürümlerini” ve “blogunuzun adresini” için üçüncü tekili destekliyor. Kaynak üçünde de ikinci tekil. Dar hedef koşulunda ilk ve son örnek kalıyor. Kuralın sessiz kaldığı diğer beşinde de önceki karar korunuyor. Etiketler değiştirilmedi.

## Koruma ve dış kontroller

| Karşılaştırılabilir çiftler | Uyum | Uyuşmazlık | Erteleme |
|---|---:|---:|---:|
| P516, 16.869 konum | 1.786 | 8 | 15.075 |
| P517 işareti tek başına, 16.869 konum | 350 | 3 | 16.516 |
| Birleşik, 16.869 konum | 1.834 | 8 | 15.027 |
| Birleşik, örtüşmeler çıkarılmış 16.006 konum | 1.755 | 8 | 14.243 |

Önceki 10 ikinci ve 1.776 üçüncü tekil uyumunun (yerel kayıt) tamamı tasarım gereği korundu. Yeni kural 302’sine ayrıca destek verdi. 143 ikinci tekil hedefte birleşik dağılım 10 uyum, sekiz eski uyuşmazlık ve 125 erteleme. Bunlar kişi sayıları. Modelin tam yol seçiminde bir değişiklik yapılmadı.

169 dış kontrolde (yerel kayıt) 159 kaynak yolu karşılaştırılan çiftin dışında, 10 kaynak yolu adaylarda eksik. 17 yeni işaretin tamamında soldaki ilgi yolu kaynakla eşleştiği hâlde sağdaki kaynak eksiz zarf. Bunların 13’ü “ardından”, üçü “sonunda”, biri “aksine”. Hiçbiri ana kişi hesabına eklenmedi. Dar hedef koşulu bu 17 işaretin tamamını dışarıda bırakırken 48 ana uyumun yalnız altısını koruyor.

Önceden kaynakla eşleşen 1.805 fiziksel seçimden sekizinde yeni işaret var. Ana grupta beşi kişiyle uyumlu. Dış gruptaki “imajının aksine”, “ölümünün ardından” ve “bitmesinin ardından” örneklerinde eski seçici zarfı doğru seçmiş. Bu üç seçim, iyelik zorunlu tutulursa risk altında. Hiçbir öneri uygulanmadı.

## P518 önerisi · İyelikten önce sağdaki ad ile zarfı ayıralım

Kayıtlı 19.252 konumun [P508 adaylarına](../p508_train_lik_aktarimi/README.md) bakıldığında 256 belgede 2.339 hedefte hem ikinci ve üçüncü tekil iyelik çifti hem de eksiz bir zarf adayı var. Bu sayım 61 özgün yazımı, Türkçe küçük harfle 39 biçimi kapsıyor. Kapsam P514’ün kayıtlı izleriyle sınırlı. Yeni model veya kural çalıştırılmadı.

| Kaynağın kullandığı yol | Konum | P516’dan gelen kişi önerisi | P517 ile eklenen | Birleşik erteleme |
|---|---:|---:|---:|---:|
| İyelik çifti | 1.853 | 73 | 39 | 1.741 |
| Eksiz zarf | 449 | 5 | 17 | 427 |
| Başka ad yolu | 37 | 0 | 0 | 37 |
| Toplam | 2.339 | 78 | 56 | 2.205 |

Zarf adayının varlığıyla bütün iyelik işaretlerini bastırmak, zarfla çelişen 22 işaretle birlikte **112 kişi uyumunu** da kaldırır. 112 uyum zaten 1.834’ün içinde. Zarfla çelişen 22 işaret ise çift dışındadır. Bunların beşinde eski seçici zarfı kaynakla aynı seçmiş. Örtüşmeler çıkarılınca 2.216 konumda 107 uyum ve 22 çelişki kalıyor.

“Ardından” için 191 kayıtta 184 zarf ve yedi iyelikli ad etiketi var. Yedi örneğin beşi “hemen ardından” biçiminde. “Boşuna” için dokuz zarf ve dört iyelikli ad etiketi var. Aynı kayıtta iki defa görülen “Boşuna deha olunmuyor” parçasının ilkinde (`3.232.1/0`) adlaşmış sıfat ve iyelik, ikincisinde (`3.232.1/4`) eksiz zarf seçilmiş. Bu iki etiketi ayrı bir tutarlılık kontrolünde izleyelim.

**Önerim, 2.339 konumu tek deneyde karşılaştırmak.** Sözcük listesiyle karar vermeden, sağdaki adayın ek dizisi ve türü, soldaki tamlayan ve yakın cümle bağlamını birlikte sınayalım. 22 çelişkiden kaçının önlendiğini, 112 uyumdan kaçının kaybolduğunu ve 2.205 ertelemede yeni riskleri ayrı sayalım. 257 eski doğru seçimi ve toplam 1.834 kişi uyumunu izleyelim. Aynı yazımda iki farklı kaynak okuması görülen “ardından” ve “boşuna”yı ayrıca raporlayalım.

[Koşu makbuzu](runs/20261221T232548213188Z/receipt.json), 10 çıktı, 59 kayıtlı yapay sınama, 3.702 kaynak ve 16 paket dosyası doğrulandı. Bu inceleme, daha önce kullanılmış TRAIN kayıtlarına dayanan ajan taslağıdır. Deney ve sınamalar tekrarlanmadı. [P21](../early/P021/README-STABLE.md), kaynak etiketleri ve eğitim kararı (yerel kayıt) korundu. Eğitim, kalibrasyon, yeni ağ sorgusu ve kapalı TEST kullanımı yok.
