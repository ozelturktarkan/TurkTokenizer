# P413 · Kalan on “-madan / -meden” örneği

[On cümle ve karar gerekçeleri](SENTEZ.md) · [Desenler](DESENLER.md) · [Desen kayıtları](DESENLER.md) · [Kaynaklar](KAYNAKLAR.md) · [Kalan beş konum](PLAN.md)

P356’nın açık bıraktığı on TRAIN konumu için birer **ajan taslağı** hazırladım. Üçünde kaynak çözümlemesini korudum. Yedisinde yalnızca sondaki eklerin nasıl bölüneceği için değişiklik önerdim. On örneğin tümünde kaynak tabanı korunuyor. “Bulunmadan”ın tabanı için güven düşük.

| Örnek | Sayı | Kaynak çözümlemesi | P413 tercihi |
|---|---:|---|---|
| dönüştürmeden önce | 2 | dönüş + tür + me + den | Aynı |
| sıralamadan önce | 1 | sırala + ma + dan | Aynı |
| kapatmadan önce | 2 | kapa + t + madan | kapa + t + ma + dan |
| silmeden önce | 3 | sil + meden | sil + me + den |
| yüklemeden önce | 1 | yükle + meden | yükle + me + den |
| 367 oy bulunmadan | 1 | bulun + ma + dan | bulun + madan |

## Dokuz işlemde zaman ilişkisi

“Verileri sıralamadan önce” ile “Sıralama işleminden önce seçiminizi denetleyin” aynı zaman ilişkisini kuruyor. İkincisinde ayrılma eki “işlem” adının üzerinde açıkça görülüyor. Dokuz örnekte de başka bir eylemin zamanı, adı verilen işleme göre belirleniyor. Bu yüzden öbeğin tümünü zaman zarfı, içerideki sözcüğü **eylem adı + ayrılma** (`VN_MA + CASE_ABL`) olarak kaydettim. İşlemin daha sonra gerçekten yapıldığını varsaymadım.

Bu tercihi [Gračanin-Yüksek’in “-mAdAn önce” içindeki -mA için önerdiği adlaştırma çözümlemesi](https://dergipark.org.tr/tr/download/article-file/52694) destekliyor. İki parçalı gösterim TürkTokenizer için bir temsil tercihi. Dokuz “önce” sözcüğünün kendi etiketlerini korudum.

**Aynı yazım iki ilişkiyi de taşıyabiliyor.** “Silmeden önce” örneklerinde silme, zamanın belirlendiği işlem. “Özgün kaynaktan silmeden gizlemek” örneğinde gizleme sırasında silme işlemi yapılmıyor. “Kapatmadan” ve “yüklemeden” için de böyle karşılıklar var. Bu nedenle ortak algoritmada önce yüklemler arasındaki ilişkiyi ve “önce”nin hangi eylemleri kapsadığını denetlemeyi öneriyorum. Özellikle “yüklemeden veya … açmadan önce” gibi sıralamalarda tek komşuya bakmak yetersiz kalıyor.

[Desen kayıtları](DESENLER.md) 81’inde kaynak eylem adı ve ayrılmayı, 31’inde zarf-fiili seçmiş. Bunlar 69 farklı yazıma ait. Bu sayıma dokuz hedef zaten dahil. Diğer kayıtlar yeniden etiketlenmedi.

## “367 oy bulunmadan seçim gündeme bile alınamaz”

Önceki cümlede 354 oyun yetmemesi, sonraki cümlede 367 oyun zorunluluğu anlatılıyor. Yeterli oy yoksa seçimin gündeme alınamayacağı söyleniyor. Bu koşul için **bulun + madan** (`CONV_MADAN`) yolunu seçtim.

“Yeterli oyun mevcut olması” okuması kaynakta seçilmiş **bulun-** tabanını destekliyor. “Oylar sağlanmadan” anlamındaki edilgen **bul + un + madan** da mümkün. Taban tercihi düşük güvenli. [Dört aday ve kimlikleri](SENTEZ.md) birlikte korundu.

## P21 ve eğitim kayıtları

Her on konumda hem kaynak yolu hem tercih edilen yol P15 seçeneklerinde ve P21 adaylarında var. Yedi öneride, ilgili yazımın tüm eğitim sayımlarında önerilen yolun hedef seçilme sayısı **sıfır**. Aday üretimi bu ayrımı zaten taşıyor. İleride eğitim etiketi hazırlanırken aynı bağlamın hangi yolla temsil edileceği netleştirilmeli. Bu incelemede model seçimi ölçülmedi ve seçici hatası sayılmadı.

Yedi taslak fark (yerel kayıt) önceki 50 öneriden ayrı. Bu dizideki farklı öneri kimliği sayısı 57’ye çıktı. On kararın hiçbiri kaynağa, modele veya eğitim etiketlerine uygulanmadı. P21 sabit kaldı. Deney başlatılmadı ve kapalı TEST açılmadı.

## İlerleme

P357’nin sabit listesinde 13 konumdan **3** kaldı. P405’ten gelen iki ikinci incelemeyle birlikte sırada **5 konum** var. Bu sayım ajan tercihleri düzeyinde. Yeni inceleme kuyruğu açılmadı. Arşiv 81.643 farklı konum ve 1.299 kart içeriyor.

[Özet](summary.json) · Kararlar (yerel kayıt) · Eğitim kayıtları (yerel kayıt) · [Desen kayıtları](DESENLER.md) · [Makbuz](receipt.json)
