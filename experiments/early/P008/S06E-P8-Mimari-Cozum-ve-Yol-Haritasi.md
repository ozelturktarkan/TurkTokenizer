# TürkTokenizer: kök–ek yolu merkezli mimari

Kullanıcının hedefi, Türkçe metnin yaklaşık %90 veya üzerindeki bölümünü **doğru kök ve ek kimlikleriyle** kodlamak; çözülemeyen küçük bölümde ham metni BPE ile korumak. 2.000 sözcük bir kota değildir. Bu hedef, kabul edilen her analizin doğru sayılması veya BPE oranının zorla düşürülmesiyle ölçülmez.

Güncel uygulama ve sayılar: [P8 sonuç raporu](S06E-P8-Uygulama-Sonucu.md). Deneysel giriş: [s06e_p8.py](s06e_p8.py). P6'nın seçili sürümü, karşılaştırma ve geri dönüş noktası olarak korunur.

## Sorunun kaynağı

Sorun kök+ek fikrinin yanlış olması değil, bu fikri gerçekleştiren parçaların farklı hedeflerle çalışması. İncelemede dört somut ayrışma var:

1. **Ölçülen şey ile yayımlanan şey farklıydı.** Eski ana veri lemma, tür ve bazı özellikleri denetliyordu. Zaman, çatı sırası, türetim sınırları ve bütün ek yolu aynı ölçüde denetlenmiyordu. UAS/LAS bağımlılık çözümlemesini, UPOS tür etiketini ölçer. Hiçbiri tek başına kök–ek bölümleme doğruluğu değildir. Kullanıcının eski v6.1 için bildirdiği UAS/UPOS/LAS sayıları bu çalışmada yeniden üretilmedi.
2. **Kök, türemiş sözcük ve cümledeki görev karışıyordu.** P4/P5 bir iç analiz seçiyor, ayrı bir başlık onun sözlüksel görünümünü seçiyordu. P6 kapısı bunların uyuşmasını güvenin parçası yaptı. Oysa `kitabımdı`da kök NOUN iken dış yapı yüklemdir. Bunların farklı olması kendi başına hata değildir; iyelik kişisi ile yüklem kişisini tek alan gibi ele almak ise gerçek bir temsil sorunudur.
3. **Eğitimde ve çalışırken aynı rakipler yoktu.** Eski donmuş puanlara yeni puanlar eklenmesi, bazı bağlam ipuçlarının doğru adaya ulaşmaması ve erken görünüm seçimi müdahaleleri birbirine bağladı. P8'de kaynak adaylarıyla eğitilen ilk model de kendi motorumuzun ek adaylarına geçince belirgin kayıp verdi. Bu yüzden son eğitim doğrudan çalışma zamanındaki adaylarla yapılır.
4. **Kabulü kısmak analiz motorunu düzeltmedi.** P6.1'in 2.266 sözcükte 98 kabulü, hatayı gözlenen kümede bastıran dar bir sınırlamaydı. Morfolojik kapsama çözümü değildi. BPE'nin bayt kodlaması çalışıyor; yanlış morfolojik yorumun kabul edilmesi ayrı sorun.

Güncel ek kaydı dosyasında **43 sınıf, 852 kayıt, 229 morfem tanımı** var. 728 kayıt etkin; kayıtların içinde ekler yanında sıfır biçimler, kurallar, gösterim kayıtları ve başka türler bulunuyor. Dolayısıyla 852 ayrı üretken ek demek yanlış olur. Sözlük yeniden atılmadı.

## Yeni iş bölümü

```mermaid
flowchart LR
  T[Ham metin ve özgün aralıklar] --> P[Kod ve URL gibi açık bölgeleri ayır]
  P --> A1[A1: Sözlük ve gramerden aday yollar]
  A1 --> V[Gerçek tür ve ek geçişlerini tekrar doğrula]
  V --> A3[A3: Aynı adaylarla eğitilmiş bağlam modeli]
  A3 --> A2[A2: Seçilen yolun hata riskini ölç]
  A2 -->|Kabul| M[Kök ve ek ID'leri]
  A2 -->|Ret veya eksik ID| B[Ham baytlardan BPE]
  P -->|Korunan bölge| B
  M --> D[Özgün metni eksiksiz geri kur]
  B --> D
```

**A1 adayların bulunmasından sorumlu.** Kök, ses değişimi, ek sırası, sözlüksel izin, bileşik bilgisi ve arama sınırı burada. Bağlam modelinin doğru adayı bulabilmesi için A1'in o adayı gerçekten üretmesi gerekir. Dershane kestirmelerinin ses kuralları burada zaten yürütülebilir koşullara dönüşebilir; bir ezber sözü kendi başına yeni dilbilgisel kanıt değildir.

**A3 tek bir kök–ek yolu hipotezini puanlar.** Hipotez kökü, kök türünü, sıralı türetim/çekim olaylarını ve son morfolojik türü birlikte taşır. Seçimden sonra aynı ID yolunu başka bir gramer yorumu gibi göstermek yok. P8 başlangıcı seyrek, gözetimli bir bağlam modelidir; sinir ağı veya tam bağımlılık çözümleyicisi uygulanmış gibi sunulmaz. Yakın sözcükler ve daha geniş gözlenebilir bağlam kullanılır. Kestirmeler daha sonra aynı modele destek/çelişki özellikleri olabilir; ayrı ve etkisi belirsiz karar otoriteleri olmaz.

**A2 doğru yolun seçilme riskinden sorumlu.** Tek aday, büyük puan farkı veya yüzeyi geri kurabilmek doğruluk kanıtı sayılmaz. Güven modeli gerçek çalışma adayları üzerinde, sıralayıcının eğitiminden ayrılan belgelerde öğrenilir. Eşik başka belgelerde belirlenir. Kabul oranı ile kabul edilenlerdeki uyuşmazlık birlikte raporlanır. P8'deki %99 gözlenen yol uyumu eşiği bir deney çalışma noktasıdır; evrensel doğruluk garantisi değildir.

**ID kodlayıcı karar vermez.** Yalnız kabul edilmiş yolun kök ve ek kimliklerini, gerçek yüzey parçalarıyla bağlar. Seçilen yolun ID'si yoksa ikinci adayı sessizce seçmek yerine sözcük BPE'ye gider. BPE girdisi reddedilmiş kök veya eklerden değil, özgün baytlardan gelir. 224.309 eski ID korunur.

## Bileşikler

`cezaevi`, `kitabevi`, `zeytinyağı` gibi sözlükte bileşik olarak işaretli birimler sıradan, iyeliksiz kök gibi başlatılmaz. Açık `CompoundP3sg` ve `Roots` bilgisi bulunan 912 sözlük girdisi için bileşenler ve kökün içindeki üçüncü kişi iyeliği saklanır. Böylece `cezaevine`deki `ne`, bağlamı doğru hazırlanmış bir yönelme eki olabilir; ikinci kişi iyeliği uydurulmaz.

Bu ilk destek, bileşiği tek sözlüksel kök ID'si olarak korur; bileşenleri açıklayıcı yapıda taşır. Köke zaten dahil olan iyelik için ikinci bir yüzey eki veya hayali boş ID yazmaz. `cezaevleri` gibi gövde değiştiren çoğul/iyelik paradigmaları ayrıca tamamlanmalıdır. Her bitişik sözcük harflerden tahmin edilerek parçalanmaz. Ayrı yazılan birleşik fiil ve çok sözcüklü birimler, özgün boşluk ve aralıklarını koruyan ayrı bir sonraki katmandır.

## Eğitim ve ölçüm

[TrMor2018](https://github.com/ai-ku/TrMor2018), işlevsel morfem yolları sağlayan açık bir kaynak olarak eklendi. Sabit commit ve MIT lisansı proje içinde kayıtlı. 390 belge/34.673 cümle/460.669 kaynak token var. Belge bölümleri: 271 TRAIN, 36 DEV, 41 CALIB, 42 kapalı bölüm. Bölümler arasında birebir tekrarlanan cümleler dışarı alındı. Doğru analizin kaynak dosyada ilk sırada olması eğitim ipucu olarak kullanılmıyor.

Kaynak **yarı otomatik etiketli**. Kendi açıklaması ayrı bir örneklemle etiket kalitesini %95,56 olarak bildiriyor. Bu oran bizim tokenizer'ın doğruluğu değildir. Bağımsız veri kalitesi denetimi için ayrılan `handtagged` dosyaları indirilmedi veya kullanılmadı. Kaynak verinin kendi analiz etiketleri, bizim ham karakter sınırlarımızın ya da ek kayıt numaralarımızın insan doğrulamalı etiketi değildir. [Veri açıklaması](https://github.com/ai-ku/TrMor2018#trmor2018).

P8'in ortak yolu, sıralı morfem olaylarını korur. Kaynağın alt türleri ve ham çekim grupları ayrıca saklanır; bütün alt türler iç motorla ortak anahtara dahil değildir. Sonuçlar bu nedenle **ortak işlevsel yol uyumu** diye adlandırılır. Desteklenmeyen kaynak etiketleri silinerek sahte eşleşme yaratılmaz.

Şu ölçüler birbirinden ayrı tutulur:

| Ölçü | Yanıtladığı soru |
|---|---|
| Doğru aday erişimi | Referansla uyumlu yol gerçekten üretildi mi? |
| Aday mevcutken seçim | Doğru yol varken model başka birini mi seçti? |
| Yüzey ve ID uygunluğu | Seçilen yol özgün metne ve mevcut sözlüğe aktarılıyor mu? |
| Doğru morfolojik kapsam | Bütün sözcüklerin ne kadarı doğru yol ile kabul edildi? |
| Kabul içindeki uyuşmazlık | Morfolojik ID olarak yayımlananların ne kadarı referansla ayrışıyor? |
| BPE oranı ve nedeni | Ret nedenleri belirsizlik, sözlük, özel içerik veya teknik eksiklik mi? |
| Tam geri dönüş | Her bayt ve aralık korunuyor mu? |

%90 hedefinin ana göstergesi doğru morfolojik kapsamdır. BPE bütün test metnini geri kuruyor diye %100 morfolojik başarı yazılmaz. UAS/LAS/UPOS ayrı kalır.

## Uygulama sırası

1. **Tek yol sözleşmesi, veri ayrımı ve gerçek gramer tekrarı:** P8'de uygulandı. Sonuç ve aday denetimleri kayıtlı; eski donmuş sürümler değiştirilmedi.
2. **Çalışma adaylarıyla aynı eğitim:** Kaynak yalnız doğru etiketi sağlar; model bizim motorumuzun bütün rakip yollarını görür. Eksik doğru aday eğitim örneğine sahte bir alternatif olarak eklenmez. İlk kaynak-aday deneyi ve gerçek-aday eğitimi ayrı saklanır.
3. **Aday boşluklarının yapısal onarımı:** Yalnız TRAIN tanı örneklerinden üretici/sözlük/eşleme eksikleri ayrılır. Sıfır yüklem, soru paradigması, sözlükselleşmiş türetim, bileşik çekimi, özel ad ve sayılar kendi sorumluluklarında ele alınır. Girdi etiketindeki kuşkulu durum otomatik olarak motor hatası sayılmaz. Bir aday sağlayıcı değiştiğinde onunla eğitim, güven ve ölçüm birlikte yeniden sürümlenir.
4. **Kapsamı güvenle büyütme:** Son seçiciye ait güven modeli ve ret eğrisi yeniden ölçülür. Kabul eşiği %10 BPE çıkarmak için zorlanmaz. Genel Türkçe, özel ad/yabancı içerik ve kod içeriği ayrı raporlanır; genel sonuç da saklanır.
5. **İnsan denetimli yol ve sınır değerlendirmesi:** Geliştirme dışında yeni belgelerden örnek alınır. Birden fazla meşru kök/türetim okuması varsa açıkça kaydedilir. Kök, her ek sınıfı, gerçek yüzey sınırı ve kabul/ret kararı denetlenir. Büyük ölçekte kesin bölümleme iddiası bu aşamadan önce yapılmaz.
6. **Aşağıdaki modele katkı:** Aynı metin, veri ayrımı ve hesap bütçesinde BPE, eski hibrit ve yeni hibrit karşılaştırılır. Farklı tokenizer'ların token perplexity değerleri doğrudan karşılaştırılmaz; bayt başına kayıp, görev başarısı, hız, dizilerin uzunluğu ve bellek birlikte ölçülür. Büyük kök sözlüğünün embedding maliyeti de hesaba katılır. Morfolojik ID'lerin modellerin zekâsını otomatik artırdığı varsayılmaz.

Türkçede türetim sınırlarıyla ayrılmış çekim gruplarını koruma yönü [Eryiğit, Nivre ve Oflazer](https://aclanthology.org/J08-3003/) ile; bağlamdan sıralı morfolojik çıktı öğrenme yönü [Akyürek, Dayanık ve Yuret](https://arxiv.org/abs/1805.07946) ile tutarlıdır. Bu makalelerin modelleri veya başarı sonuçları burada yeniden üretilmiş değildir.

Her değişiklik için aday envanteri, eğitim örnekleri, model, kabul kapısı ve ID sözlüğünün sürümü birlikte kaydedilir. Böylece bir katmanı düzeltirken diğer katmanların eski varsayımlarla çalışması önlenir.
