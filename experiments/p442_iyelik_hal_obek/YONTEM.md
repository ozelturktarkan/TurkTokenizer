# P442 · İyelik kişisi, hâl eki ve öbek sınırı

[P441 incelemesi](../p441_ad_zamir_ayrimi/KOSU-INCELEMESI.md) · Cümleler (yerel kayıt) · Ajan notları (yerel kayıt) · [Algoritma](cozum.py) · [Ölçüm](olcum.py)

## Neyi karşılaştırıyoruz?

P441’in uyum ve ek kolunda, beş bağlantıda sağdaki kaynak yolu ertelenirken zamirli çiftler açık kaldı. Kaynak tamlayan ve baş bu beşinde P440’ta da aynı çifti oluşturmuyordu. Ayrıca beş bağlantıda kaynak çifti korundu. Her iki grubu birlikte ele alıyoruz. Bir kaynağın etiketini yanlış saymak için tek bir rakip yolun kalması yeterli olmaz.

Aşağıdaki eşleştirmeler farklı soruları görünür kılıyor. Aynı kontrol birden fazla soruya ışık tutabilir. Sayımda her bağlantı bir kez yer alır.

| İnceleme | Karşılaştırma | Soru |
|---|---|---|
| benim atımı, benim adımı | benim elimi | Belirtme hâli tek başına “atım”, “adım”, “elim” yollarından hangilerini dışlayabilir? Birinci tekil iyelik hangi ek kanıtı sağlar? |
| senin iç talimatına | senin başına | Yönelme iki kişide ortaksa “senin” ile baş arasına giren “iç” hangi sınır sorununa yol açar? |
| senin yaşam filminden | senin ismini, senin ışığını | İç tamlamanın başı, yakın fiilimsi veya çekimli fiilin kişisinden bağımsız olarak nasıl sınanabilir? |
| senin bütün yanlışlarını | senin yaşında | Ad ve adlaşmış sıfat aynı iyeliği ve hâli taşıyorsa iki kök türü de korunuyor mu? |

### İlk dilbilgisel inceleme

- “O benim atımı aldığı gibi ben de onun malını alacağım” cümlesinde iki nesne birbirine paralel. “Listeden bir ismi silip benim adımı yazdı” cümlesinde silinen isim ile yazılan ad birbirini destekliyor. İlki için **at + 1. tekil iyelik + belirtme**, ikincisi için **ad + 1. tekil iyelik + belirtme** olası düzeltme taslakları. “Atım” ve “adım” adlarından çıkan iyeliksiz belirtme yolları da P21’de var. Sadece belirtme hâlini aramak bunları elemez.
- “Senin iç talimatına kimse karışmaz” ve “senin yaşam filminden çıkarılacak nice dersler var” cümlelerinde yönelme ve ayrılma eki kişiyi ayırt etmiyor. “İç” için emir, sıfat ve ad yolları yarışıyor. “Yaşam filmi” içinde tamlamanın işareti ile dışarıdaki “senin”in kapsamı ayrı değerlendirilmelidir.
- “Senin bütün yanlışlarını” için ikinci kişi okuması, sıralı nesnelerle uyumlu. “Yanlış” adını koruyarak yalnız kişiyi değiştirmek olası. Aynı dizinin adlaşmış sıfat yolu da var. “Senin yaşında” kontrolünde yaş anlamını cümle destekliyor. Kişi ve hâl bu anlamı tek başına belirlemez.

Bunlar ajan değerlendirmeleridir. Kaynak düzeltmesi veya bağımsız doğruluk ölçümü yapılmaz.

## Birinci geçiş

[Hazırlık](hazirla.py) P441 inceleme makbuzunun özetini ve bağlı dosyaları denetler. İki grubun adreslerini P441’den alıp P424 bağlantılarına ve P435’in aynı imzalı on TRAIN cümlesine bağlar. Her cümle için özgün sıra, ham yazım, fiziksel sıra, aday sayısı ile kullanıma uygunluk saklanır. Kaynak anahtarları ve grup adları girdiye aktarılmaz. Üç yazım ve 52 aday eksikliği ayrı kalır.

[İz üretimi](izler.py) P11 önbelleğindeki ilgili yazımlara P21 fark kayıtlarını uygular. Hazır aday anahtarlarının sayısı ve aramanın tamamlandığı kontrol edilir. Fiziksel eşleşmesi eksik uçlar, kesintiler ve uygun olmayan sözcükler üzerinden otomatik bağlantı kurulmaz. P441’in eski çiftleri karara verilmez. On adres daha önceki sonuçlar kullanılarak seçildiği için bu bir geliştirme denetimidir.

1. Solda doğrudan ilgi çekimindeki birinci veya ikinci kişi zamirini ara. Birden çok kişi olasılığında çekimser kal. Sağda son türü ad olan bütün yolları say. Yalnız son ad katmanındaki iyeliği karşılaştır. Fiilimsi yollarını kişiye dayanarak ad başı seçme.
2. Kişi uyumlu çiftleri üç iç içe kapsamda izle. İlkinde uçlar bitişiktir. İkincisinde her ara sözcükte niteleyici olasılığı vardır. Üçüncüsünde yalın iç adlara da izin verilir. İç iyelik, rakip çekimli fiil, bağlaç, eksik veya tanımsız ara okuma varsa bu üç kol bekler. Dördüncü kol aradaki sözcük türlerine bakmadan kişi uyumunu gösterir. Bu kollar olası bağlantıları sayar ve seçim yapmaz.
3. Her iki yanda en çok iki kesintisiz komşuyu kullan. Sağda fiil, ek fiil ve fiilimsi tanıklarını ayır. Solda bir belirtmeli ad olasılığı ile yalnız -ıp/-ip zarf-fiili okumaları, sağda yüklem veya fiilimsi varsa olası paralelliği kaydet. Bu gözlem aday elemez. Virgülü geçerek “unutturdu”ya bağ kurma.

## İkinci geçiş

İzler kapatıldıktan sonra her cümle için önceden yazılan hâl beklentisi ve dayanak sözcük açılır. Bu bilgi elle hazırlanmış bir varsayımdır. Otomatik fiil istemi çıkarımı başarısı olarak yorumlanamaz. İyeliksizler dahil tüm ad yollarında hâl uyumunu say. Sonra kişi ve hâli aynı kanonik anahtarda kesiştir. Örneğin bir adayın iyeliği ile ötekinin belirtme ekini birleştirme.

P435 kaynak anahtarını ve P441 çiftlerini ayrı kontrol et. Yalnız iyelik kişisi farklı olan aday için kök, kök türü, olay sırası, geçiş türleri ve diğer bütün ekler korunmalıdır. Kaynakla aynı kökü koruyan bir öneri, diğer adlaşma yolunu silmez. P424’teki diğer başlar durumlarıyla gösterilir. Kapalı bağlar açılmaz.

Her kolda tek, çoklu ve ertelenen bağ sayısı ile beş kontrol çiftinden kaçı korunduğu yazılır. Beş uyuşmazlık ayrı öneri dosyasında kalır. P21, üretim kararı ve eğitim etiketleri değişmez. A1, A2, A3 eğitimi, kalibrasyon ve kapalı TEST yoktur.
