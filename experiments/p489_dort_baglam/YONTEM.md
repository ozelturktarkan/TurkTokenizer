# P489 · Hangi kanıt hangi ayrımı destekliyor?

P484’te 218 soruda kaynak anahtarı P21 adayları içinde olduğu hâlde destek kümesinin dışında kaldı. P485–P488 ilk 198 soruda bağlam önerileri üretti. Bu deneyde diğer 20 sorunun dört grubunu karşılaştırıyoruz. Ölçümde kullanılan TRAIN örnekleri kurallar hazırlanırken görüldü.

| Grup | Soru | Aranan kanıt |
|---|---:|---|
| Çekim | 6 | Aynı kök yazımı ve kişiyle yarışan ad yüklemi ile geçmiş veya koşul çekimli fiil. Nesne, çoğul, ikinci kişi sorusu, koşul sonucu veya ödünleme |
| Kişi adı | 7 | Unvanlı ad çifti veya önceki kayıtta tek kişiye bağlanan soyadının aktarım cümlesinde tekrarlanması |
| Ad ve eylem | 4 | Hareket zinciri, başlık, “bir … söz konusu” veya çoğul iyelik. Adlaşmış sıfat ve ad birlikte desteklenebilir |
| Öbek görevi | 3 | Birinci kişi ad yüklemi, ortak adı niteleyen sıralı sıfat-fiiller veya bir bütünün parçası ile nesne ayrımı |

## Karar ve ölçüm

P466–P474 paketlerindeki 6.834 iz aynı kurallarla taranır. Ham birimlerde yalnız sözcük durumu, yazım, grup, aramanın tamlığı ve P21 anahtarları görünür. Birinci aşamada yalnız aynı kayıt kullanılır. İkinci aşamada P474’ün kayıtlı havuzunda aynı belgedeki en fazla dört kesintisiz önceki cümle açılır. Boşlukta ve belge sınırında durulur. Birden fazla kural ailesi öneri üretirse yeni karar ertelenir. P474’ün gönderge ve parça yardımcıları yalnız ham verilerle çalışır.

İzler kapandıktan sonra P488’in kayıtlı önerileri ve P484 fiziksel yolları okunur. P488’in öneri sunduğu kayıtlarda eski küme korunur. Yeni kural tek başına farklı bir yol önerirse ek_kanit.tsv içinde görülür. İki küme kesişmiyorsa çatışma kaydedilir. P488’in ertelediği bir konumda önce yerel, ardından geçmiş kayıtları da gören kuralın önerisi ölçülür. P488 tekrar çalıştırılmaz.

20 yeni soru, ilk 198 ve toplam 218 soru ayrı sayılır. 21 “ederken” çift görevli olduğundan adresler ayrıca tekilleştirilir. Yalnız P484, yalnız kaynak, ikisi, başka ve erteleme sayıları önerinin hangi fiziksel yolla kesiştiğini gösterir. Çoklu önerilerde bir anahtarın eşleşmesi yeterlidir. Bu nedenle tek ve çoklu öneri sayıları da verilir. İlk 198’deki 156 son etiket çiftinde CONV_KEN ve COP_WHILE birleştirilmez.

122 kaynak kontrolü için yeni kuralın ve birleşik önerinin ters düştüğü kayıtlar ayrıdır. P488’in 42 ek kaydı, 17 kaynak sınırlaması ve 32 ayrı soru izlenir. 389 soru içindeki 351 tek yol, altı çoklu soru, 383 bağ uyumu, altı açık ilişki ve 24 çift korunur. Yedi eski öneri, 63 kontrol, 95 etkin ek öneri, üç yazım ve 52 eski aday eksiği ayrı tutulur.

Bu bir ajan taslağıdır. Bağımsız doğruluk ölçmez. P21, etiketler ve üretim sabittir. Eğitim, kalibrasyon ve kapalı TEST kullanımı yoktur.
