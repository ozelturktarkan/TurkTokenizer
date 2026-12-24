# P494 · Yöntem

## Soru ve kapsam

P416 K12.1 dalındaki geniş zamanlı fiil ile K12.2 dalındaki durum anlatımını, P493’ün önerdiği kanonik yollar üzerinde karşılaştırıyoruz. Ölçüm birimi paket ve sözcük konumudur. Aynı konumu birden fazla pakette saymanın etkisini gidermek için 6.887 iz ayrıca 5.966 adres olarak raporlanır.

218 sorunun 156’sında yalnız son etiket farklıdır. Bu alt küme 135 ayrı adres içerir. 21 “ederken” iki görevde geçer. Diğer paketlerde 11 adres daha bulunur. Tüm önerilerde 146 bu tür adres, bir “kapatırken” ve beş durum adresi vardır. Kalan 59 çoklu adresin 53’ü varlık yüklemi, altısı başka kök, çatı veya tür seçenekleridir.

## Çift oluşturma

1. Karar işlevi P493’ün önerdiği yolu, yazımı ve donmuş P21 aday kaydını görür. Adres, görev, önceki tercih, P484 kararı ve kaynak etiketi seçimde kullanılmaz. Delta kaydı bulunan yazımda o kayıt geçerlidir.
2. İki yolda kök, kök türü, son ek öncesindeki olay ve sınır dizisi eşleşmelidir. Son olay ADV sınırında CONV_KEN veya COP_WHILE olmalı ve son tür ADV kalmalıdır. Fiil tabanında varsa çatı eklerinden sonra TAM_AOR gerekir. Ad, sıfat ve özel ad tabanlarında sayı, iyelik ve hâl eklerine izin verilir.
3. Tam aranmış P21 kaydında her iki yol için sözlük kimliği, son ekten önceki kayıt ve morfem dizileri, önceki parçaların türleri, anahtarları ve yüzeyleri ile son ek yüzeyinin oluşturduğu kümeler eşit olmalıdır. Her parçalı çözüm yazımı eksiksiz üretmelidir. Son ek kaydı ayrıca izlenir. Ayrı kayıtlar birleştirilmez.
4. Karşı etiket eksikse, önbellek tamamlanmamışsa veya fiziksel doğrulama yapılamıyorsa iki görünüm arasında seçim yapılmaz. Her gövde ayrı karşılaştırılır. Karar bir aday ekleyemez ve dolu bir öneriyi boşaltamaz.

## Önceden belirlenen karşılaştırmalar

| Görünüm | Fiil çiftleri | Durum çiftleri |
|---|---|---|
| base | İkisini de koru | İkisini de koru |
| verb | CONV_KEN | İkisini de koru |
| reverse | COP_WHILE | İkisini de koru |
| both | CONV_KEN | COP_WHILE |

Ana karşılaştırma verb ile base arasındadır. reverse seçimi daralmanın hangi etiketten bağımsız gerçekleştiğini gösterir. both yalnız durumlara da tercih eklemenin maliyetini ölçer. “Kapatırken” için iki gövdeyi, “yaşındayken” için iki iyelik kişisini ve büyük harfli eşsiz özel ad adaylarını ayrıca koruruz. İzler ve fiziksel kayıtlar kapandıktan sonra önceki sorular okunur.

## Sonuç nasıl yorumlanır

Her görünüm için tek yol, çoklu yol, daralan adres ve erteleme sayılır. Kaynak anahtarı, tercih edilen yollardan herhangi biri ve P484 yol kümesiyle kesişim ayrı kanıtlardır. Kayıp yalnız başlangıçta mevcut olan desteğin tamamen kalkmasıdır. Tam eşleşme dolu kümelerin eşitliğidir. 156 fiil sorusunda kaynak başka türden kökle başladığı için P484 tercihi ile uyuşmak kök doğruluğunu kanıtlamaz. 122 kaynak kontrolünde, 24 görev çiftinde ve 60 varlık adresinde değişim ayrıca izlenir. Alt kümeler örtüşür.

Ek TRAIN tablosu yalnız etiket alışkanlığını inceler. 27.512 cümle ve 364.498 sözcüklük kayıtta P493 bağlamlarının belgeleri, üç yazım ve 52 eski aday eksikliğini taşıyan cümleler, Türkçe küçük harfle aynı sözcük dizisine sahip önceki bağlamlar ve tekrar cümleler dışarıda bırakılır. Sonu ken olan yazımlarda donmuş kaynak dönüşümü kullanılır. Yapısı kapsama girmeyenler ayrı sayılır. Ortak ve diğer yazımlar aynı kökten gelebilir. Etiket sıklığı kararları etkilemez.

Bu çalışma görülmüş TRAIN verisinde geriye dönük denetimdir. İnsan doğrulaması, görülmemiş sözcük başarımı veya bağımsız test iddiası yoktur. Hiçbir tercih üretime, etiketlere veya P21 kayıtlarına aktarılmaz.
