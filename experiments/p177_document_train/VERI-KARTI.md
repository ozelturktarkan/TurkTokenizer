# P177 eğitim materyali

Hedef, aynı yazılışta yarışan üçüncü tekil iyelik ve belirtme çözümlemeleri arasından bağlama uygun **tam yolu** seçmektir. Örneğin ölçü bildiren *bir yemek kaşığı süt* ifadesindeki *kaşığı*, *kaşık* kökünün iyelik yoluna örnektir. Karşılaştırılan fiziksel ek ID’leri bu yüzeyde iyelik için 224054, belirtme için 223448’dir. Bu ID’ler donmuş sözlüğe aittir.

## Kaynak ve etiket

| Kaynak | Belge grubu | Eğitim kanıtı |
|---|---|---|
| P176 seçkisi | Önceden atanmış özgün TRAIN belgesi | Özgün tam yol ve fiziksel ID ile karşılaştırılmış ajan incelemesi |
| ParlaMint-TR 5.0 | TBMM oturumu | TRmorph etiketleri ve Steps bağımlılık çözümlemesi |
| CoNLL 2017 Türkçe Vikipedi | Dosya içindeki gerçek makale başlığı | Yayımlanmış otomatik UD biçimbilim ve sözdizimi |
| Türkçe Vikipedi, 1 Kasım 2023 sürümü | Makale başlığı, özgün makale ID’si ve metin konumu | Sınırlı nesne–geçişli fiil eşleşmeleri |
| Turkish Recipes 175K, TRAIN | Normalize tarif başlığı, özgün TRAIN satırı ve alanı | Sayı + ölçü tamlaması veya belirli bir yemek malzemesini nesne alan geçişli emir |

ParlaMint’in Türkiye verisi Çağrı Çöltekin ve ParlaMint ekibinin yayımladığı derlemdir. Tutanaklar ve otomatik çözümleme ayrıntıları kaynak arşivinin `README-TR.ana.md` dosyasındadır. [ParlaMint.ana 5.0 ve CC BY 4.0](https://www.clarin.si/repository/xmlui/handle/11356/2005)

CoNLL 2017 ek veri yayımının altı Türkçe Vikipedi parçası kullanılır. Makale başlangıcı saptanamayan satırlar dışarıda tutulur. Aynı başlık farklı parçalarda veya 2023 kaynağında bulunduğunda aynı belge rolünü alır. [Ginter ve arkadaşları, CoNLL 2017 ek derlem](https://universaldependencies.org/conll17/announcements/2017-03-16.html) · [Wikimedia Türkçe sürümü](https://huggingface.co/datasets/wikimedia/wikipedia/tree/b04c8d1ceb2f5cd4588862100d08de323dccfbaa/20231101.tr)

Tarifler mmkocak’ın yayımladığı `3f77bffa83f6542f196e81795b7214c2fc77394a` sürümünün eğitim dosyasından gelir. Sayıların, ölçü sözcüklerinin ve malzeme adlarının aynı satırda yinelenmesi tek başına yeni örnek sayılmaz. [Tarif derlemi ve kaynak kartı](https://huggingface.co/datasets/mmkocak/turkish-recipes-175K)

## Tam yol ve temizleme

1. Özgün cümle ve karakter konumu P21’in normal metin girişinden geçirilir. Hedef yayıncının sözcüğüyle tam hizalanmalıdır. Başka sözcüğe yapışan bir UD altbirimi elenir.
2. Dış kaynaklarda tekil isim, lemma, hâl ve iyelik özellikleri okunur. Belirtmede UD nesne bağı ve fiil başıyla birlikte, hedefin hemen sağında TRAIN’de etkin bir geçişli fiil olarak tanıklanmış çekim aranır. Arada sınırlı parçacık veya zarf bulunabilir. Bu denetim *kanun teklifi kesinleşince* ve *maden suyu bulunmaktadır* örneklerindeki yanlış belirtme etiketlerini eler. İyelikte yalın hâl ile üçüncü tekil iyeliğe ek olarak hedefe bağlanan bir isim veya uygun bir sözdizimsel görev aranır. Açık nesne işaretiyle çelişen iyelik etiketleri, Vikipedi yönlendirme artıkları ve bağlamı bulunmayan dış hedefler dışlanır. Tariflerde *pirinci yıkayın* gibi nesneler ile kişi çekimli yemek hazırlama yönergeleri ayrıca tutulur. Fiil listesine girmeyen gerçek nesneler de elenebilir.
3. UD kaynaklarında aynı küçük harfli yüzey ve aynı lemma **her iki işlevde ayrı ayrı en az üç TRAIN belgesinde** görülmelidir. Örneğin bir kökün yalnız iyelik etiketleriyle sık geçmesi bu koşulu sağlamaz. Sayılı ölçü ve geçişli fiil kalıplarında hedef işlev için üç TRAIN belgesi yeterlidir. Tanınan isim tamlamaları, son çekim edatları ve açık fiil karşı kanıtları da denetlenir. Bunlar otomatik etiketlere uygulanan süzgeçlerdir. İnsan doğrulaması ayrıca ölçülmelidir.
4. Donmuş A1’in araması eksiksiz olmalıdır. P176’nın aynı kök ve tam zincir denetimi bütün adaylara uygulanır. Dış etiketin açıkça belirlediği tekil isim yolu ve son fiziksel ek ID’si bulunmalıdır. Rakip yollar eğitim girdisinde kalır. Kökü, türetimi veya ek ID’si çözülemeyen hedefler dışlanır.
5. Ayrılmış belgeler, mevcut CALIB ve DEV bağlamları, karantinaya alınan eski bağlamlar ve tarihsel kontroller korunur. Modelin gördüğü iki yandaki en çok dört sözcük ile hedef konumu tekilleştirilir. Aynı gözlenebilir girdi iki farklı tam yola işaret ediyorsa elenir. Büyük/küçük harf ve boşluk farklarıyla çoğalan birebir örtüşmeler ayıklanır. Benzer anlamlı farklı cümleler için anlamsal tekilleştirme iddiası yoktur.
6. Seçki üst sınırı 550.000’dir. Yalnız TRAIN’de gözlenen P21 kapsam dağılımı örnekleme için dayanak alınır. Bir işlev azsa uygun örneklerinin tamamı kullanılır, kalan yer diğer işlevden doldurulur. İncelenmiş ve açık kalıplı örnekler önceliklidir. İki büyük derlemde sıralama, belge sırasından bağımsız sabit bağlam özetiyle yapılır. Ayrı belge tanısı kendi doğal dağılımını korur.

## Dosyalar ve çalıştırma

`material/train.jsonl.gz` (yerel kayıt) A3’e verilecek seçkidir. Ayrı belge tanısı (yerel kayıt) aynı kaynaklarda ayrılan belgelerden oluşur. Her satır sırasıyla belge, kaynak cümle konumu, hedefin karakter başlangıcı, cümle özeti, modelin bağlam penceresi, hedefin pencere içi konumu, altın adayın dizini, fiziksel ek ID’si ve etiket kanıtını içerir. “Altın aday” alanı teknik hedef dizinidir; dış kaynaklarda gümüş etiketi taşır. Aday sözlüğünde (yerel kayıt) yüzeyin tüm kanonik yolları ve kodlanabilen son ek ID’leri bulunur.

Materyal dökümü (yerel kayıt) eğitimden önce sınıf, kaynak, eleme, belge ve içerik özetlerini kaydeder. Yeniden okuma denetimi (yerel kayıt) teslim edilen dosyalar üzerinden hesaplanır. Tabakalı örnekler (yerel kayıt) kaynak, hedef ve fiziksel ID’ye kadar izlenebilir.

[BASLAT.cmd](BASLAT.cmd) hazır materyal üzerinde CPU ile A3’ü eğitir. P176 ile aynı özellikleri, sıfır başlangıcını, L2 katsayısını ve L-BFGS-B ayarlarını kullanır. Bellek kullanımı için seyrek özellik matrisi diskte bloklara ayrılır. Küçük bir veri üzerinde özgün P176 uygulamasıyla ağırlık eşitliği sınanır. Kaydedilmiş A3 ile devam eden çalıştırmada A2 ayrı CALIB fit belgelerinde eğitilir, eşiği ayrı CALIB eşik belgelerinde seçilir. Eğitim ve kalibrasyon için ek indirme veya süre sınırı yoktur.

P177’de eğitim örneklerinin sınıf ağırlığı değişir. Kaynaklar çok fazla iyelik içerdiği için her işlevin toplam kayıp içindeki payını, P21’in seçiciyi eğittiği 206 belgedeki özgün ve erişilebilir hedeflerden belirledik. Bu ölçümde 2.955 iyelik ve 609 belirtme vardır. Her sınıfta satır başına ağırlık, bu referans payının teslim edilen TRAIN’deki paya bölünmesiyle elde edilir. Böylece her benzersiz örnek kullanılırken belirtmenin kayıptaki toplam ağırlığı %17,09 olur. CALIB ve DEV dağılımları bu karara girmez. P176 karşılaştırmasında veri büyüklüğü, kaynaklar ve eğitim ağırlığı birlikte değişmiştir. Küçük bir kontrolde ağırlıklı çözüm, özgün P176’ya eşdeğer sayıda tekrar verilerek hesaplanan ağırlıklarla karşılaştırılır. Referans TRAIN sayımı (yerel kayıt)

Karşılaştırma, önceden kullanılan DEV’de P21, P176 ve P177 için doğru önerilen tam yolu, doğru tam yolla yayımlanan fiziksel ek ID’sini, yeni ve kalkan yanlış kabulleri ölçer. Ayrılan dış belgeler için iki işlevin A3 yol uyumu ayrıca verilir. Kapsam dışındaki tarihsel 104 örnek ve canlı kodlama kontrolleri rapora girer. Üretime geçiş ayrı bir karardır.
