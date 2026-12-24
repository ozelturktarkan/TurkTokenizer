# P487 · Öbek sınırı ve -ken gösterimleri

## Ne sınanıyor?

P486’da 12 geniş zaman ve bir olumsuz zarf-fiil örneğinde bağlam yetersiz kaldı. 13 soru 12 ayrı metin konumudur. İki “Güllü geçerken” kaydının cümlesi aynıdır. Bu örnekler kural tasarımında kullanılmış TRAIN verisidir.

1. P486’nın son aşaması aynı ham birimlerden yeniden üretilir. Yalnız yazım, sözcük durumu, grup, aday aramasının tamlığı ve P21 anahtarları görülür. İzler kapandıktan sonra 6.834 başlangıç önerisi kayıtla karşılaştırılır.
2. “Yeni bir paket açarken” örneğinde “bir” üzerinden taşınan belirtme adayı dışlanır. Yalın ad ile doğrudan konuşmaya giriş işareti birlikte aranır. “Araştırmadan” örneğinde “anlamış olabileceğinizi” içindeki çekim bağımsız yüklem sayılmaz. İki ayrı nesneyle art arda gelen zarf-fiiller ayrıca sınanır. Öneri değişmeden gerekçe değişirse bu bilgi ayrıca kaydedilir.
3. Yalnız önceki ertelemelerde sınırlı yeni kanıt aranır. Korumanın geri çektiği öneriler yeniden açılmaz. Tüm öneriler aday kümesinin içinde kalır.

| Kanıt | Sınır |
|---|---|
| Hareket | Ayrılma öbeği ve özne, sıfat-fiilli özne ve sağdaki yeni özne, olumsuz yan cümle veya aynı kökün ikinci yüklemde yinelenmesi |
| Nesne | Çoğul ad ve yönelme ile sağdaki yüklem veya iyelikli yer öbeği ile yeni tamlayan |
| Aktarım | Solda çekim ve bağlaç, sağda iki nokta ve konuşma çizgisi |
| Olumsuz zarf-fiil | İki virgül arasında belgisiz nesne ve mevcut zarf-fiil adayı |

Yeni kanıt araması en çok dört sözcük sola ve sekiz sözcük sağa bakar. Noktalama yalnız belirtilen yapının parçası olduğunda kullanılır. Yakın sözcüğün adayı yoksa veya korunan aralık varsa o sınırın ötesinden yeni aday türetilmez. “Kartepeye” ve ‘Pitch"ini’ kayıtlarının özgün birimleri korunur.

## Temsil ve denetim

198 ana soruda tek öneri, yalnız son etiketi farklı çift, başka çoklu öneri ve erteleme ayrı sayılır. Çiftin yalnız son etikette farklı sayılması için tam iki anahtar, aynı kök, kök türü, önceki bütün adımlar, son adım çıkış türü ve aynı son tür gerekir. Son iki etiket CONV_KEN ve COP_WHILE olmalıdır. Bu karşılaştırma işlevsel eşdeğerlik iddiası taşımaz. Etiketler birleştirilmez. P486’daki 144 çift 123 adreste bulunuyor. P484’ün seçtiği anahtar bu karşılaştırma için kural girdisi değildir.

185 eski öneri, 122 kaynak kontrolü, 20 diğer fark, 17 kaynak sınırlaması, 32 ayrı soru ve önceki 40 ek öneri izlenir. 21 “ederken” iki görev taşıdığından 198 soru yanında 177 adres ayrı sayılır. 389 sorudaki 351 tek yol, altı çoklu soru, 24 çift, 383 bağ uyumu ve altı açık ilişki ile yedi eski öneri saklanır. 63 kontrol, 95 etkin ek öneri, üç yazım ve 52 eski aday eksiği ayrı tutulur.

Bu ajan taslağı bağımsız doğruluk ölçmez. P21, etiketler ve üretim sabittir. Eğitim, kalibrasyon ve kapalı TEST kullanımı yoktur.
