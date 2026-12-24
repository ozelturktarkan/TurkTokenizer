# P518 · Deney tasarımı

## Kapsamı adaylar belirler

P514’ün 19.252 adresinde P517’nin önceki kişi işareti korunur. P508’deki özgün adaylarda hem bir ikinci ve üçüncü tekil iyelik çifti hem de başlangıç ve son türü zarf olan eksiz bir yol bulunan 2.339 konum ayrılır. Her çiftin kökü, türleri, olayları, ara çıktıları ve dış hâli kişi dışında özdeş olmalıdır. Kaynak etiketleri, P517’nin inceleme tablosu ve eski seçici çıktıları karar işlevine verilmez.

Panel 256 belgedeki 61 yazımı kapsar. Türkçe küçük harfe geçişle 39 biçim elde edilir. Yazımlar için ayrı ayrı karar listesi yoktur. 807 eski adres kapsam dışındadır. Bu adreslerin bulunduğu cümleler başka örneklere tanık olamaz. İzler ve girdi özeti yazıldıktan sonra kaynak karşılaştırması başlar. Girdi doğrulamasındaki kayıt ve özet kontrolleri karar üretmez.

## Bağlamı nasıl okuyoruz?

- Tamlayan için ad, özel ad veya zamirle biten özgün bir yolda son olayın ilgi eki olması gerekir. Eylem adı kanıtı, soldaki bütün adayların ada dönüşmüş ve ilgi eki almış fiilimsi okumaları olmasını ister. Aynı anahtarda `VN_*`, `PART_DIK` veya `PART_FUT` aranır.
- Hedefte önceki ikinci tekil işareti, solda ilgi hâlinde zamir olasılığı, hedefte iyeliksiz ad rakibi veya çiftler arasında farklı dış hâl varsa zarf önerisi verilmez. Bu tutucu koşullar ayrıca ölçülen varsayımlardır. Önceden boş bir konuma yeni iyelik kişisi atanmaz.
- Sağda en çok 20 birim içinde, ikinci virgüle veya güçlü noktalama sınırına kadar çekimli fiil ya da ek fiil adayı aranır. Salt emir yeterli değildir. Sonuç, adaylardan edinilen bir ipucudur. Bir yüklem seçimi veya doğrulanmış sözdizimsel çözüm sayılmaz.
- Tanıklar aynı küçük harfli biçimi ve eksiz zarf adayını taşıyan panel konumlarıdır. Sağda yüklem olasılığı bulunmalıdır. Bir tanık cümlenin ilk biriminde yer alır. Diğerini hemen virgül izler. Hedef ve iki tanık farklı belgelerden gelir. Türkçe küçük harfli tam sözcük dizileri de farklı olmalıdır. Yakın kopyalar yine mümkün. Aynı tanık birden çok hedefte kullanılabilir. Yalnız bu çalışmadaki TRAIN metnine dayanan karşılaştırma, yeni metin üzerinde bağımsız ölçüm sağlamaz.

## Aynı koşuda üç yöntem

1. **Yerel** yöntem solda eylem adı ile ilgi, hedefte ayrılma hâli ve sağda devam eden metin arar. Diğer olasılık hedefte eşitlik hâli ve sağda yüklem adayıdır.
2. **Birleşik** yöntem yerel koşulu geçenleri alır. Ek olarak iki dış tanığın birlikte bulunduğu konumlarda sağda yüklem adayı veya hedefin hemen ardından virgül ve devam eden metin varsa zarf önerir.
3. **Geniş** yöntem yerel koşulu korur. Ek öneri için aynı sağ bağlamla yalnız cümle başındaki dış tanığı yeterli sayar.

Her yöntem aynı kişi ve rakip yol engellerini kullanır. Ölçüm öncesinde ana yöntem birleşik koşul olarak sabitlendi. Koşulların başarısı verilere bakılarak varsayılmadı. Kural başarısız olduğunda da rapor yazılır.

## Ölçüm ve sınırlar

Zarf önerisi varsa önceki kişi ipucu yalnız o karşılaştırmada geri çekilir. Öneri yoksa önceki kişi ya da erteleme korunur. Zarf önerisinin tam anahtarı kaynak çözümüyle karşılaştırılır. İyelikte yalnız kişi ölçülür. İki ölçüm birleştirilip tam çözüm başarımı diye sunulmaz. 37 başka ad yoluna verilen zarf önerileri de yanlış sayılır.

- 22 çelişki içinde kaynağın zarfını bulan ve açık kalan sayılar ayrı raporlanır. Beşinde eski seçici zaten kaynak zarfını seçmişti.
- 112 önceki uyumun ve 1.834 toplam uyumun kaybı saklanmaz. Ana grupta kayıplar deneyi durdurmaz. Kapsam dışı değişiklik, kanıt eksikliği veya adres kayması kayıt hatasıdır.
- 2.205 ertelemede yeni doğru, yeni yanlış ve devam eden erteleme sayılır. 257 eski doğru seçimde olası zarar ayrıca ölçülür. Doğru seçimler ve eğitim etiketleri hiçbir aşamada değiştirilmez.
- 2.216 süzülmüş konum, 39 biçim ve iki kaynak okumasının görüldüğü 204 konum aynı izlerin alt gruplarıdır. “Ardından” 191, “boşuna” 13 konumda bulunuyor. `3.232.1/0` ile `3.232.1/4` adreslerindeki yinelenen parçanın iki farklı etiketi kaynak tutarlılığı için birlikte okunmalıdır. Bu gözlem karar aşamasına girmez.

İç TRAIN çalışması ve ajan taslağıdır. Kararlı P21, eski dosyalar, sözlük ve seçici sabit kalır. Eğitim, kalibrasyon, yeni TDK sorgusu, DEV ve kapalı TEST kullanımı yoktur.
