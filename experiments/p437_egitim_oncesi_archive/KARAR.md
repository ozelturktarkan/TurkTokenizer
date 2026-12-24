# TürkTokenizer · Eğitim öncesi karar dosyası

18 Aralık 2026 · P437 · **Kullanıcı onayı bekleniyor**

**Önerim, önce donmuş P21 adayları üzerinde ortak morfolojik özellikleri sınamak ve yeni bir A3 ile ona bağlı A2’yi birlikte değerlendirmek.** A1 kapsamı için ayrı bir deney sürümü öneriyorum. P21 referans olarak sabit kalacak. Bu dosya eğitim başlatmaz. Deneme eğitimi, kalibrasyon, otomatik eğitim başlatıcısı veya model değişikliği yapılmadı.

## Görmediği sözcükleri bulabiliyor mu?

Sözlükte kök ve tür hazırsa daha önce görmediği çekimleri çözebiliyor. Aynı kök sözlükte yoksa sonuç değişiyor. Aşağıdaki sayılar mevcut iç modelin eski önerileri ile kaynak kaydının karşılaştırmasıdır. Kök eşleşmesi yalnız yazımı, tam yol ise kökü, türü, sıralı ek olaylarını ve son türü kapsar.

| Önceden kullanılmış geliştirme kesiti | Konum | Kök eşleşti | Tam yol eşleşti | Başka öneri | Yol adaylarda yok |
|---|---:|---:|---:|---:|---:|
| Öğrenmede yeni yüzey | 5.733 | 5.022 | 4.620 | 346 | 767 |
| Yeni yüzey ve iç referansta yeni kök | 1.445 | 991 | 797 | 63 | 585 |
| Bu kökler içinde sözlükte aynı türle mevcut | 896 | 863 | 797 | 63 | 36 |
| Sözlükte yalnız farklı türde mevcut | 166 | 128 | 0 | 0 | 166 |
| Sözlükte aynı kök yazımı yok | 383 | 0 | 0 | 0 | 383 |

İlk iki satır iç içe, son üç satır ikinci satırın parçalarıdır. Sözlük yokluğu bu kaynak anahtarına göre ölçülür. Örneğin kaynakta ekli bir biçim doğrudan kök olarak gösterilmiş olabilir. 383 konum 273 kök yazımına ait. Bunları doğrudan sözlüğe eklemek için yeterli kanıt yok.

### Ön sözlük ve bilinen desen için en dar karşılaştırma

P436 kesişiminde (yerel kayıt) 223 ekli, özel ad dışı konum var. Hem yüzey hem kök yeni. Kök, öğrenme tarafının referansında ve gözetimli rakip adaylarında bulunmuyor. P21 sözlüğünde aynı türle kayıtlı. Kökten bağımsız desen ise başka köklerde olumlu hedef olarak görülmüş.

- 41 belge, 170 kök ve 199 farklı biçimde 223 konumun **219’unda kök, 198’inde tam yol** uyuştu. “Mübaşirlere” ve “tevkifinden” bu grupta.
- 74 konum tek adaylıydı. Çok adaylı 142 konumda seçici 124 kez referansı önerdi. 18 uyuşmazlığın 10’u iyelik sahibinin sayısı, beşi iyelik ve belirtme ayrımıyla ilgili. Altı örnek aynı belgedeki “ateşböcekleri” ailesinden. İncelemede örnek sayısıyla birlikte kök ve belge sayısını da dikkate alalım.
- Yedi konumda referans yolu yoktu. Dördü aynı belgedeki “enkaz” ailesi. Kaynakta çoğul olayı var, yüzeyde açık çoğul eki görünmüyor. Etiket ve temsil ayrı gözden geçirilmeli.

### A2 için kullanılan bölümleri de dışarıda bıraktığımızda

P21'in 17 belgeli iç assessment bölümündeki 1.993 yeni konumdan iç fit ve threshold metinlerinde de geçen 88 konumu çıkardım. [Adres denetimi](summary.json) geriye 1.905 konum ve 1.610 yüzey bıraktı. 1.549 tam eşleşme, 113 farklı öneri ve 243 eksik yol var. Referans ve sıralayıcının gözetimli adaylarında görünmeyen, ayrıca iki kapı bölümünde kök veya yüzey olarak geçmeyen köklerle sınırlanınca 394 konum kalıyor.

Bu 394 konumun 59’u yukarıdaki 223 konumun koşullarını karşılıyor. **13 belgede 51 kök için 57 kök ve 53 tam yol eşleşmesi** var. Beş öneri farklı, bir yol eksik. Bu kesitler birbirine eklenmez. Kök ailesinin tüm türevlerinin ve geçmiş sözlük geliştirmesinin dışlandığı gösterilmiş değil. Aynı arşive daha önce bakıldı. Bulgular bağımsız genelleme oranı veya A2 kabulü olarak kullanılamaz.

## Gece çalışması neyi değiştirdi?

1. [P429](../p429_sag_bas/KOSU-INCELEMESI.md) P428’in beş konumluk penceresini ve yüklem izlerini korudu. 29 bağda üç adıl ve dört niteleyici rakibi bulundu. 20 askı ve dokuz açık varsayım korundu. [P435](../p435_train_aday_denetimi/KOSU-INCELEMESI.md) sol sözcüğün 29 kaydın tamamında ilgeç etiketlendiğini gösterdi. Sağda 13 sözcüğün kaynak yolu aday çiftinde yer alsa bile soldaki “için”e tamlayan görevi verilemez.
2. [P434](../p434_bag_ozeti/KOSU-INCELEMESI.md) 3.532 bağda 34 uyarıyı 32 farklı içerik ve sıra çiftine indirdi. Uyarı dışındaki 86 bağda sağdaki iyelik ve dış hâl ile soldaki ilgeç veya zarf olasılığı birlikte görüldü. Sağdaki adın iyeliği ve bunun hangi sözcükle bağlantılı olduğu ayrı sorulardır.
3. İki uç denetiminde (yerel kayıt) 332 karşılaştırılabilir bağın 40’ında önerilen iki yol da kaynakla aynı, ama birlikte tamlama çiftlerinde yok. Zorunlu uyum en az bir ucu bozardı. Altı bağda yalnız kaynak çifti uyumlu, altısında da birden fazla olası çift var. Bu nedenle uyumu bir özellik olarak değerlendirelim. Tek başına aday elemesin.
4. [P435](../p435_train_aday_denetimi/SONUC.md) 306.349 TRAIN sözcüğünün 300.059’unu doğrudan karşılaştırdı. 287.390’ında referans adaylar içinde, 12.669’unda dışında. 6.290 kapsam dışı konum kaybolmadı. Kayıtlı 32.385 iç önerideki 746 seçici uyuşmazlığı ile 1.539 eksik yol ayrı sayıldı. Bunlar ana TRAIN toplamına eklenmez.
5. [P436](../p436_gorulmeyen_bicimler/SONUC.md) ile [P259](../p259_unseen_forms/INCELEME.md) arasındaki 31.231 karşılaştırılabilir konum adres, belge, imza, yüzey, aday sayısı, kaynak ve öneri anahtarı bakımından eşleşti. [P260](../p260_missing_paths/INCELEME.md) içindeki 767 eksik yolun tamamı da adres ve neden sınıfıyla doğrulandı. Eski sonuçlar yeni bir örneklem gibi sayılmadı.

## Onaydan sonra önerilen çalışma sırası

### 1. Veri ve kontrol gruplarını sabitle

- Mevcut P15 etiketleri ve P21'in P12 incelemesini içeren kanonik eşlemesi başlangıç olsun. P23, 1.315 desen kartı ve ajan notları ayrı kalsın. Kaynakla öneri arasındaki farklar kendiliğinden eğitim etiketi olmasın. “çoğu”, “işinin ehli”, “olayların bayanları korkuttuğunu” ve “enkaz” gibi örneklerde önce temsil ile sözdizimini ayıralım.
- P21'in iç öğrenme belgeleri ile kapı uyarlama, eşik seçimi ve değerlendirme bölümlerini ayrı tut. 220 + 17 + 17 + 17 belge arasında altı rol çiftinde belge, içerik, eski ham dizi ve Türkçe küçük harfli içerik kesişimi boş. Dışlanmış 11 cümledeki 21 sözcüğü koru. Eğitim, kalibrasyon ve değerlendirme öncesinde aynı denetimi güncel veri üzerinde yinele.
- P417’nin üç yazım önerisi ile 52 eski aday eksikliği, P428’in tek kaynak incelemesi, P429’un 29 bağı, P434’ün 34 uyarısı ve 86 karşı örneği ayrı raporla. Alt kümeleri toplama. Geniş TRAIN içindeki adresleri ek eğitim örneği olarak çoğaltma. Bunların bazıları eğitim tarafında bulunduğundan bağımsız değerlendirme iddiası kurma.
- Yeni bağımsız değerlendirme için model tasarımında kullanılmamış belgeler gerekir. Bölüm listelerini önceden imzala. Belge ve içerik dışında kök ailesi, yazım varyantı, ek deseni ve ek öğretim cümleleriyle örtüşmeyi kaydet. Gerçek bağımsız inceleme gerektiren belirsiz etiketleri ayrı tut. Kapalı TEST’i açma.

### 2. A3 ve A2 için kontrollü karşılaştırma

[A3 sözleşmesi](../early/a23/runtime.py) yalnız sözcük dizisini, hedef dizinini ve hedefin mevcut aday anahtarlarını alır. İlk karşılaştırmada aynı hedefler ve adaylar üzerinde önce P21 tabanı, ardından kökten bağımsız olay dizisi, son tür, kişi, sayı, iyelik ve hâl ile gözlenebilir komşu yüzey özellikleri değerlendirilsin. Aynı bilgi P21’de zaten varsa tekrar eklenmesin. Yeni katkı, aynı eğitim düzeni içinde özellik çıkarma karşılaştırmasıyla ölçülsün.

[P417’deki](../p417_baglam_isaretleri_archive/SONUC.md) 98 işaretten üçü doğrudan yüzeyden okunuyor. Altısı aramanın tamamlandığı bilgisini, üçü iki komşunun tam adayları ve ham aralıklarını istiyor. 44 sözdizimi ve 42 anlam işareti açık. Hedef dışı adaylara, ham aralıklara veya tamamlanma bilgisine ihtiyaç duyan P429–P434 gözlemleri mevcut çağrıya hazır girdi gibi eklenmemeli. Önce çevrimdışı tanı ve karşı örnek olarak kalsınlar. Giriş genişletilirse ayrı sürümde aynı bilginin eğitimde ve gerçek kullanımda elde edildiğini ve maliyetini doğrula. Altın etiket, inceleme adresi veya önceden bilinen model hatası özellik olmasın.

Her A3 için yalnız o sürümün eğitim dışı önerileriyle ayrı A2 hazırla. Model kimliği ve A1 sözleşme kimliğini kaydet. Kapı eşiklerini değerlendirme bölümünde seçme. A2 fiziksel yolu değiştiremez. Aday bulunmaması, eksik arama, sınır ve kodlanabilirlik engellerini ayrı tut. Aynı adaylarda hedefe erişim, çok adaylı seçim, doğru kabul, yanlış ve belirsiz kabul, BPE’ye dönüş, kayıpsız geri dönüş, kimlik ve sınır eşitliği, süre ve çıktı uzunluğunu birlikte raporla. Yanlış kabulü hem tüm konumlara hem değerlendirilebilir kabullere göre göster. A2 için risk ve kapsam eğrisi, Brier skoru, güven dilimleri ve belge bazlı belirsizlik ver. Başarı kotası yok.

### 3. A1 için ayrı karar

Yol haritası (yerel kayıt) ve [ön sözlük taslağı](../p261_root_boundary/ON-SOZLUK.md) uyarınca P21’e dokunmadan ayrı bir aday sürümü gerekir. İç içe ön sözlükleri yalnız öğrenme verisinden belirle. Sabit değerlendirme kayıtlarında sözlük, geçiş ve arama değişimlerini ayrı karşılaştır. Yeni yüzey ve bilinen kök, öğrenmede bulunmayan ama sözlükte olan kök, sözlükte de olmayan kök için ayrı rapor ver. Son grupta kök önerisi, fiziksel kimliğe bağlanma ve ek yolunu ayrı ölç. Her yeni köke kimlik verilebildiğini varsayma. Değişen aday kümesi için A3 ve ona bağlı A2 yeniden ele alınır.

**Onay bekleyen karar** ilk kontrollü A3 ve A2 deneyinin hazırlanması ve eğitilmesi. A1’in kapalı optimizasyon döngüsünü yeniden açmak, sözlük veya temsil değiştirmek ayrı kullanıcı kararı gerektirir. P21, BPE ve seçili sürüm olduğu gibi kalır. Yeni otomasyon ya da eğitim başlatıcısı hazırlanmadı.

[Arşiv denetimi](denetle.py) yalnız dosya ve makbuz karşılaştırır. Sonuçlar [özet](summary.json) ve receipt.json içinde saklanır.
