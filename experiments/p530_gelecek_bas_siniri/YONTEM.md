# P530 · Yöntem ve sayım

## Başlangıç

Temel P529’un 20261222T182106763581Z koşusundaki ek karardır. Hazırlık P529 inceleme makbuzunu, 25 çıktıyı, girdi ve paket özetlerini, grupların adres ve ortak sütunlarını doğrular. Koşuda P21 kilidi de doğrulanır. Yerel TRAIN metni, P501 gözlemleri ve P508 adaylarıyla P529 dahil eski kararlar yeniden hesaplanır. Önceki izlerle her cümlenin uygun konum sırası ve eski karar alanları karşılaştırılır.

Dört kural P529 sonuçlarına bakılarak seçildi. Yeni karar yalnız P528 ek ile P529 ek arasında yol değiştirmiş ve önceki gerekçesi bu dört kuraldan biri olan bütün konumlara uygulanır. Yedi kayıp ve 33 kazanım aynı ölçütlerden geçer. Karar işlevi adres listesini, kaynak etiketini, seçici sonucunu, kazanım veya kayıp grubunu almaz. Ölçüm listeleri hazırlıkta doğrulanır. Yeni izler kapandıktan sonra P435 kaynak yolları değerlendirmeye girer.

## Beş karşılaştırma

| Koşul | İşlem |
|---|---|
| ek29 | P529 ek kararını temel alır. |
| kapali30 | Dört kuralın tüm değişimlerini geri alır. 40 konumda P528 ek yolunu kullanır. |
| iki30 | P529’da birer konumu etkileyen mastar ve ikinci çoğul kişi kurallarını kapatır. |
| dar30 | Sağ ad öbeğiyle ilgili daha güçlü yapısal kanıt bulunan konumlarda P528 ek yoluna döner. |
| ek30 | Dar kararları korur. Edilgen yüklem ve yönelmeli adla ilgili iki varsayımı da sınar. |

Kapatma karşılaştırmaları P529’dan bilinen sayımları kontrol eder. Dört kuralın kapatılması yedi eski kaybı geri getirirken 33 kazanımı kaybettirir. İki tekil kuralı kapatmak önceki sonuçlara göre iki kaybı geri getirir. Dar ve ek koşulların sonuçları koşu öncesinde sabitlenmez.

## Sağ başın belirlenmesi

En çok üç sol ve beş sağ sözcük P526 penceresinden alınır. Noktalama, kesilen bitişiklik, grup sınırı veya tanımlı bağlaç aşılmaz. Aynı sözcüğün farklı adaylarından çoğul, iyelik ve hâl birleştirilmez. İki seçenek de özgün P21 yoludur. P528 sıfat-fiil yoluyla P529’un çekimli ya da adlaşmış yolu aynı fiil kökünü, gövdeyi ve uyumlu kişiyi taşımalıdır. İzinli yol, kişi ve çatı tutarsızlığında koşu durur.

- **Tamlayan ve yüklem.** Önce eksiz ad veya eylem adı ile iyelik ve belirtmeyi aynı yolda taşıyan ikinci adın oluşturduğu tamlama aranır. Sonraki çekimli yüklemin nesnesi bu öbek olabilir. Eylem adıyla başlayan biçimde soldaki mastar ve ilgeç bağı ayrıca aranır.
- **Birinci kişi.** Derece sözü, belirleyici veya sıfat, ad, belirtmeli fiilimsi ve çekimli yüklem sıralanıyorsa uzak yüklemin ayrı öbeğe ait olabileceği sınanır.
- **Mastar.** Soldaki belirtmeli fiilimsi ile sağdaki belirtmeli ad ve mastar ayrı ayrı doğrulanır.
- **İkinci çoğul kişi.** Çoğul ve ilgi ekini birlikte taşıyan adın hemen ardından üçüncü kişi iyelikli baş gelirse iç bağlantıya öncelik verilir.
- **Ek koşul.** Solda belirtmeli bir ad ve sağda yalın adla edilgen çekim ya da solda iyelikli tamlayan ve sağda yönelmeli adla çekimli yüklem aranır. Özellikle “olacağı medyaya yansıdı” bağlamında kaynakla aynı yolu seçmek tek başına dilbilimsel doğruluk kanıtı sayılmaz.

Her kararın eski gerekçesi, yeni gerekçesi ve kanıt oluşturan aday anahtarları izlerde saklanır. P529’da sağlanan iki bulunma eşleşmesi “depolanacağı sürücüde” ve “olacağı projede” ayrı kontrol grubundadır.

## Sayım ve denetim

| Ayrık grup | Konum |
|---|---:|
| Geri kazanılmak istenen | 7 |
| Etkin koruma | 33 |
| Sabit koruma | 6.713 |
| Diğer ana konumlar | 4.860 |
| **Dört dal** | **11.613** |
| Dış karşılaştırma | 284.294 |
| **Uygun TRAIN** | **295.907** |

Net değişim, yedi konumdan geri gelenlerin sayısından 33 kazanımdaki kayıpların çıkarılmasıdır. Kayıplar raporda görünür. Sabit koruma ve dış karşılaştırma alanında değişim tutarsızlık sayılır. Önceki diğer 36 kazanım, iki bulunma örneği, 386 açık hedef, 14 çoğul baş, 14 kaynak inceleme örneği, iki kök eksiği, 100 çelişki ve 17 eski risk ayrı izlenir. 1.834 kişi, 41 zarf, 257 seçici kontrolü ve eski kaynak incelemeleri de saklanır. Örtüşen gruplar toplama yeniden eklenmez.

26 çıktı makbuzda doğrulanır. Bütün koşullar etkin karar tablosundadır. `degisimler.tsv` ve `kayiplar.tsv` ek koşulu gösterir. P529 Bağ yolunun karşılaştırması için `bag29` ve `bag29_state` alanları korunur. 7.632 puanlanabilir tek öneride başlangıç değeri 6.746 eşleşmedir. 295.907 sayısı tarama kapsamıdır. Bu çalışma önceden incelenmiş TRAIN verisinde gerileme denetimidir. Bağımsız başarı veya üretime aktarım iddiası yoktur.
