# P278 · “-madan / -meden” için bağlamın sınırları

15 Aralık 2026 · 48 örneğin gerekçesi (yerel kayıt) · [98 konumun yazılış tablosu](YAZILISLAR.md) · [P277 karar taslağı](../p277_madan_boundary_review/KARAR.md) · [Makbuz](receipt.json)

**“Önce” olayların sırasını gösteriyor. Tek başına hangi ek dizisinin seçileceğini belirlemiyor.** En açık örnek “kapatmadan” sözcüğü.

| Konum | Metinden | Bağlamın gösterdiği |
|---|---|---|
| R080 | “İletişim kutusunu **kapatmadan** yaptığınız tüm değişiklikleri kaydetmek” | Kaydetme sırasında kutu açık kalabiliyor. |
| R081 | “bilgisayarı **kapatmadan önce** açık olan programların her birinden çıkmanız gerekir” | Programlardan çıkış, kapatmanın önüne yerleştiriliyor. |

İki konumun da P21’de dört adayı ve aynı kayıtlı zarf-fiil hedefi var. “Kapatmadan” için “kapa + ettirgenlik” ve “kapat” tabanlarından gelen iki ayrı zarf-fiil de mümkün. “Önce”nin varlığını fark etmek, bu tabanları ayırt etmiyor.

## Karar taslağında hangi ayrımlar işe yarıyor?

[İlk 50’nin](../p277_madan_boundary_review/summary.json) dışında kalan 48 TRAIN konumunu altı grupta inceledim. **N** doğrudan ad ve ayrılma, **A** fiilden adlaşma ve ayrılma, **Z** zarf-fiil yolunu gösteriyor. Sayılar arşivdeki mevcut hedeflere ait.

| Önceki grup | Konum | N | A | Z | En yararlı soru |
|---|---:|---:|---:|---:|---|
| Ad işlevi | 7 | 2 | 5 | 0 | “Etkilenmek”, “oluşmak” veya “geçmek” hangi kaynağı, bileşeni ya da başlangıcı istiyor? |
| Zarf-fiil işlevi | 6 | 0 | 0 | 6 | Bir iş yapılırken diğeri atlanıyor mu, bir durum korunuyor mu? |
| Zaman | 25 | 0 | 18 | 7 | Bir işlem atlanıyor mu, yoksa diğerinden önce mi gerçekleşiyor? |
| Kalıp ve kapsam | 8 | 1 | 7 | 0 | Olumsuzluk hangi yükleme bağlanıyor? Bütün ifade neyi bildiriyor? |
| İki okuma · B04 | 1 | 1 | 0 | 0 | Sonuç görüşmeden mi bekleniyor, görüşme yapılmaksızın mı? |
| Doğrudan ad adayı eksik · B07 | 1 | 0 | 1 | 0 | Yazılımı karşılayan ad kökü mevcut adaylar arasında mı? |
| **Toplam** | **48** | **4** | **31** | **13** | |

### 1. Önce yerel yüklemi ve tümleci bul

B10’da “dönüştürmeden etkilenmez” ifadesi “neyden etkilenmez?” sorusunu karşılıyor. B08’de “diskleri dönüştürmeden önce” hazırlık zamanını veriyor. B34’te “yaptığı açıklamadan sonra” hem belirli bir olaya gönderiyor hem de zaman bildiriyor. Dolayısıyla zaman ve ad işlevi aynı örnekte bulunabilir.

R103’te “özgün kaynaktan silmeden gizlemek” ifadesindeki “kaynaktan” silme eylemine bağlanıyor. Parçalar gizlenirken kaynakta kalıyor. Bu ayrımı kurmak için her ayrılma ekinin hangi sözcüğe bağlı olduğuna bakmak gerekiyor.

### 2. Sırayı, süreyi ve eylemin yapılmamasını ayır

25 zaman konumunun **21’inde** hedefin hemen ardından “önce” geliyor. Kayıtlı hedeflerin 14’ü A, 7’si Z. Yedi Z’nin tamamı aynı belgede (`2.1`) ve üç yazılışta toplanıyor. “Kapatmadan” iki, “silmeden” üç, “yüklemeden” iki kez geçiyor. Bu dağılım “önce” için bir çoğunluk kuralı kurmaya dayanak sağlamıyor.

Dört konumda hedefi “önce” izlemiyor. R075’te “birkaç aya kalmadan” bir süre sınırı, R135’te “daha ortaya çıkmadan” bir olayın henüz gerçekleşmemiş olması öne çıkıyor. R139 ve R140’ta zaman ilişkisi yolculuk hazırlığından anlaşılıyor. Bu dört örnekte “önce”yi aramak ipucunu kaçırır.

### 3. Yan eylemin gerçekleşip gerçekleşmediğini bütün cümleden oku

B28 ve B29’da “söylemeden geçemeyeceğiz” diyen yazar görüşünü zaten dile getiriyor. R016’da “bakmadan duramayan” birinin sık sık baktığı anlaşılıyor. B03 ile R029’da iki yan eylem aynı “yapamıyordu”ya bağlanıyor. Zarf-fiil biçiminin olası olması, anlatılan eylemin hiç gerçekleşmediği sonucunu gerektirmiyor.

### 4. Anlamı belirledikten sonra adayları kontrol et

- **B04** için her iki okuma da cümleye uyuyor. Belirli bir görüşmenin sonucuna mı, yoksa görüşme yapılmamasına mı gönderme yapıldığı açık kalıyor.
- **B07** için “istemci uygulaması” ve “uygulamadan … üretmesini ister” yazılım adını destekliyor. P15’te `uygulama+Noun+A3sg+Pnon+Abl` var. P21’de iki yol da “uygula” fiilinden başlıyor. Bu eksiklik seçici hatası olarak sayılmadı.
- 48 konumun her birinde en az bir A ve bir Z adayı var. **17 konumda birden fazla Z** bulunuyor. Bir örnekte Z işlevini tanımak, tam anahtarı seçmek için yeterli olmayabilir. B33 ve B34’te “açıklamadan” için dokuzar aday var. Ad işlevi de tek bir kökü garanti etmiyor.

## Etiketler bağlam ayrımını ne kadar gösteriyor?

[30 yazılışın 19’unda](YAZILISLAR.md) P265–P266 ilk okumaları bağlama göre değişiyor. Bu sayımda açık ve örtük zaman tek işlev sayıldı. Her yazılışın kendi içinde P15 etiketi, P21 hedef anahtarı ve P21 aday listesi aynı kaldı. Bu durum, arşivde aynı yazılışa farklı hedefler verilerek öğretilmiş bir karşıtlık bulunmadığını gösteriyor. İlk okumaların farklı olması tek başına etiket hatası göstermiyor. Etiketlerin nasıl üretildiğine ilişkin bir neden de çıkarmadım.

## Model hangi bilgiyi görebilir?

| Bilgi | Kullanım |
|---|---|
| Sözcük dizisi, hedef dizini, hedefin mevcut kanonik aday anahtarları | [A3 sözleşmesine](../early/a23/runtime.py) uygun alanları bağlam dosyasında (yerel kayıt) ayrı tuttum. Kayıt kimlikleri yalnız eşleştirme için. |
| Hangi öbeğin hangi eyleme bağlandığı, olumsuzluğun kapsamı, eylemin atlanıp atlanmadığı | Bunlar metinden çıkarılacak yorumlar. İnceleme dosyasında (yerel kayıt) yorumu ve metinde dayandığı sözcük aralıklarını gösterdim. |
| P15 etiketi ve adayları, P21 eğitim hedefi, belge ve kayıt kimlikleri, önceki kararlar, diğer cümleler | İnceleme sırasında biliniyor. A3’e bu alanlar verilmiyor. A2 seçilmiş fiziksel yolu değiştiremiyor. |

Arşivdeki konumları P21’in metin birimleriyle karşılaştırdım. R013’te art arda iki tek tırnak, R016’da art arda iki nokta P21’de ayrı birimlere ayrılıyor. Bu farklar hedefin sağında. Hedef dizinleri ve alıntılardaki ipuçları korundu. Bu kontrol sırasında aday üretimi veya model puanlaması yapılmadı.

## Kapsam ve sonuç

48 konum 20 yazılış, 19 belge, 46 cümle ve 45 farklı bağlam imzası içeriyor. 23 konum tek belgeden (`2.1`) geliyor. B10 ile B11 aynı metnin tekrarı. B03 ile R029 aynı cümlenin iki sözcüğü. R137 ile R138 aynı cümlede yinelenen başlık. Bunları ayrı bağımsız doğrulamalar olarak saymadım.

[Özette](summary.json) önceki durumlar korundu. Yeni etiket önerisi yok. İlk 50’deki 47 son ek önerisi ve ayrı B05 önerisi hâlâ ajan taslağı. B06 ve R023 açık. Bu çalışma daha önce görülmüş TRAIN arşivinin incelemesi. İnsan doğrulaması veya model başarısı ölçümü yapılmadı. Eğitim verisi, P21 kilidi, A1, A2/A3 ve üretim seçimi değişmedi. Kapalı TEST açılmadı.
