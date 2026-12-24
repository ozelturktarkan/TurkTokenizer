# P528 · Yöntem ve sayım

## Deney düzeni

Temel koşul P527’nin 20261222T172654012895Z koşusundaki ek karardır. Hazırlık P527 inceleme makbuzunu, 21 çıktısını, önceki kaynak ve paket özetlerini, grup adreslerini ve ortak sütunları doğrular. Koşuda P21 kilidi de doğrulanır. P501 gözlemleri ve P508 adaylarıyla 27.512 cümle yeniden taranır. Her cümlenin konum sırası ve eski izlerdeki bütün karar alanları P527 ile karşılaştırılır. Önceki izler karar hesaplamasının doğrulanmasında kullanılır.

Yeni kural P526 dar ile P527 ek arasında değişen tüm yollarda çalışır. 1.014 gelecek sıfat-fiili içindeki bu 117 konum aynı koşullarla değerlendirilir. Adres, örnek listesi, kaynak etiketi ve seçici sonucu yeni karar işlevine verilmez. 38 hedef ve 79 kazanım ayrımı yalnız hazırlıkta ve ölçümde kullanılır. P435 referansı tarama izleri kapandıktan sonra ölçüme girer.

## Ortak karar

P526 dar sıfat-fiili ile P527’nin aynı köklü çekimli, adlaşmış ve farklı köklü rakipleri arasından seçim yapılır. Başka bir yol üretilemez. Kişi kısıtı varsa yeni seçim ona uymalıdır. Rakip yoksa, birden çok eşdeğer rakip varsa veya izin yoksa P527 ek korunur. Bu durumlar gerekçeyle ve engel işaretiyle kaydedilir.

- **ek27** kayıtlı temel koşuldur.
- **dar28** düzey 2 kararlarını uygular. Sağda takvim adı, solda ayrılma ya da bulunma hâli ve sağdaki ad, edilgen gövdeyi izleyen özel ad tamlaması, belirtmeli ad ve mastar gibi dayanaklar sınanır. Eksiz adın arkasındaki iyelik, önündeki niteleyici, emir veya ilgeç karşı kanıttır.
- **ek28** düzey 2 kararlarını korur. Düzey 1’de eksiz adın tamlama desteği, çoğul nesne ile yüklem bağı, iyelikli tamlayan, yönelme hâlindeki içerik adı ve ikinci tekil kişi ile ilgi eki rekabeti de değerlendirilir. Yönelme ve iyelik aynı içerik adı yolunda, özel ad ve ilgi işareti aynı özel ad yolunda bulunmalıdır. Bu kurallar araştırma varsayımlarıdır.

Komşular P526 penceresinden alınır. En fazla dört sözcükte noktalama, grup kopması ve belirlenmiş bağlaç sınırları korunur. P527’nin soru ve aktarım kararlarında çekimli yol sürer. Soru kişisi yalnız parçacık adayından okunur. Yakın özne zamiriyle uyum ayrıca kaydedilir. Özne yoksa ya da kişi açık değilse eşleşme varsayılmaz. “Sen de gelecek misin?” gibi kaynakla ayrışabilen örneklerde çekimli yolu sırf etikete uymak için çevirmeyiz.

Çoğul ile iyeliğin aynı yazıldığı biçimlerde tek başına yüzey yeterli sayılmaz. Sıfat-fiilden sonra parçacık ve belirtmeli eylem adı varsa çoğul belirtmeli sözlük adı, zarf ve fiilimsi varsa aynı fiil köklü çoğul belirtmeli adlaşma sınanır. Aynı köklü seçenekte PART_FUT öncesindeki ekler de korunur. Ek kanıt yoksa sayı ile sahip sayısı arasında zorunlu seçim yapılmaz.

## Sayımlar ve doğrulama

| Ayrık ana gruplar | Konum |
|---|---:|
| P527’deki kayıplar | 20 |
| Başka yanlışa geçenler | 18 |
| Etkin koruma | 79 |
| Sabit koruma | 6.582 |
| Diğer ana konumlar | 4.914 |
| **Dört dal toplamı** | **11.613** |
| Dış karşılaştırma | 284.294 |
| **Uygun TRAIN** | **295.907** |

1. Hedefler P527 ek kararına göre 20 farklı kök, 16 adlaşma ve iki çekimli gelecek olarak ayrıca ayrılır. Kaynak yolunun aday listesinde, sıfat-fiili de içeren rakip havuzunda ve izinli yollarda olup olmadığı ölçülür.
2. Net değişim, 20 kayıptan geri gelenlerle 18 farklı yanlıştan düzelenlerin toplamından 79 etkin kazanımdaki yeni kayıpların çıkarılmasıdır. Yeni bir yanlışa geçiş düzeltme sayılmaz. Yeni kayıp raporda görünür. Toplam 6.661 eşleşmenin korunması araştırma hedefidir. Dışarıdaki 284.294 konumda ve 6.582 sabit eşleşmede değişiklik tutarsızlık sayılır.
3. Önceki 433 sabit hedef, 14 tartışmalı çoğul baş, 14 kaynak inceleme örneği, iki etkin kök eksiği ve beş eski eksik ayrı izlenir. Kaynak incelemesi altı araç adı örneğini de içerir. Bu konumların etiketleri değiştirilmez. 100 çelişki, 17 eski risk, 1.834 kişi, 41 zarf, 257 seçici eşleşmesi, dokuz eski kaynak örneği, sekiz eski etiket farkı, 33 açık ve 452 diğer eski yanlış için karşılaştırmalar korunur. Bu gruplar örtüşebilir.
4. Dar ve ek koşul aynı satırlarda raporlanır. `degisimler.tsv` ve `kayiplar.tsv` ek koşulun listeleridir. Dar koşulun değişimleri de etkin tabloda bulunur. Boş öneriler kapsama girer. Kaynak uyumunun paydasına yalnız puanlanabilir tek öneriler girer. Kök eksikliği seçici hatası sayılmaz.
5. 23 çıktının dosya özetleri makbuzda saklanır. Son denetim izleri ve koşul tablolarını karşılaştırır. Kayıt uyuşmazlığı ile deneyde ölçülen gerçek kayıp ayrılır.

Sonuçlar defalarca incelenmiş TRAIN üzerindeki kaynak uyumunu gösterir. Bağımsız doğruluk veya üretime aktarım iddiası yoktur. Kararlı P21’e, seçiciye, güven kapısına ve etiketlere yazılmaz.
