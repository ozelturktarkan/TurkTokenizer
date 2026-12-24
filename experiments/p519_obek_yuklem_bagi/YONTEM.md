# P519 · Önceden belirlenen karşılaştırma

## Girdiler ve yöntemler

P514’ün 19.252 konumunda P518’in `previous` alanındaki P517 kişi işareti kullanılır. P518’in birleşik kararı 62 kişi uyumu kaybettiğinden P519 başlangıcı olarak taşınmaz. P518’in `local` işareti, ham TRAIN birimleri ve P508’in özgün adayları kullanılır. 807 önceki adres dışarıda kalır. İyelik çiftleri P514’le doğrulanır. Eksiz zarfı ve ikinci ile üçüncü tekil iyelik çiftini birlikte içeren 2.339 konum aynı kurala girer.

| Yöntem | Karar |
|---|---|
| `local` | P518’in kayıtlı yerel zarf önerisi |
| `edge` | Yerel öneriye ek olarak öbek sınırı bulunan ve kişi veya ad engeli bulunmayan yerlerde zarf |
| `joint` | Ana yöntem. Yeni zarf önerisi için öbek sınırıyla uyumlu yüklem kanıtı gerekir. Eşitlik hâlindeki ad rakibi ayrıca değerlendirilir. |

Kural adres, örnek grubu, kaynak çözümü, eski seçici kararı veya hedef sözcük listesi almaz. Grup bilgileri veri bütünlüğünü denetlemekte ve kapanmış izleri ölçmekte kullanılır. Sonuçlar daha önce görülmüş iç TRAIN verisine aittir. Özellikle 13 odak örneği tasarım sırasında incelendi.

## Yüklemi arama

Hedeften sonra en çok 24 birim izlenir. Güçlü noktalama ve alıntı sınırları geçilmez. Parantez içindeki adaylar atlanır. Hemen sağdaki virgül öbek sınırı olabilir. Bir sonraki ara virgül, öncesinde fiilimsi rakibi olmayan çekim varsa taramayı keser. İkinci ara virgülde tarama sonlanır.

Bütün adayları çekimli olan ilk sözcük tercih edilir. Salt emir yeterli değildir. Bir sözcüğün fiilimsi veya ad okuması da varsa ara konumda geçilir. Kapanmış cümlenin sonunda çekim rakipli olsa da kaydedilir. Örneğin “başlamaya hazırlanıyor” içinde ilk sözcüğün eylem adı okuması sonraki çekimin değerlendirilmesine izin verir. Tarama penceresinin bitmesi cümle sonu sayılmaz.

Çekim bulunmadığında belirleyicinin ardından gelen yalın ad veya sağdaki ilgi ekli bir adın ardından gelen üçüncü tekil iyelikli ad, cümle sonunda ad yüklemi adayıdır. “Necip Alp aslında Erol Evcil’in büyük dayısı” örneğinde bu olasılık önemlidir. Bu yordam sözdizimsel bağı kesinleştirmez.

## Öbek ve bağ koşulları

- İç iyelik ve dış ilginin soldaki bütün adaylarda bulunması ya da sayı ve ad dizisi, hedefin hemen sağındaki virgülle birlikte öbek sınırı oluşturabilir. Yüklemle hedef arasında ayrıca bir sözcük aranır.
- Sayı ve ad ardından gelen bulunma hâli için yüklemden önce yakın belirtme hâli adayı aranır. Sayı ile ad birlikteliği tek başına zaman anlamını göstermez.
- Büyük harfle başlayan iki yalın özel ad adayı ardından gelen bulunma hâli için ad yüklemi veya yakın durum ekli ögeyle fiilimsi ve yüklem birlikteliği aranır.
- İç iyelikli tamlayandan sonraki bulunma ya da ayrılma hâlinde araya fiilimsi giriyorsa yakın belirtme, yönelme veya ilgi hâli olan öge ve yüklem aranır.
- Önceki ikinci tekil, ilgi hâlindeki zamir olasılığı, farklı dış hâller veya ayrı bir iyeliksiz ad yolu yeni zarf önerisini engeller. Başka belgelerdeki yazım sıklığı veya virgül örnekleri kullanılmaz.

## “Gönlünce” ve ad olasılığı

Bir sözcük cümlede zarf görevinde kullanılırken iyelik ve hâl ekleri taşıyabilir. Eşitlik hâlinde tek bir doğrudan ad çifti varsa ve solda yalın özne adayı bulunuyorsa arada en fazla bir zarf adayına izin verilir. Önceden kişi işareti yoksa ve hemen sağdaki sözcüğün bütün yolları üçüncü tekil çekimle bitiyorsa aynı çiftin üçüncü tekil ad anahtarı önerilir. Yeterli çekim kanıtı yoksa bu koşuldaki eski zarf önerisi geri çekilir.

Bu, öznenin iyelik sahibi olabileceğine dair sınırlı bir varsayımdır. Özne ve sahip farklı olabilir. Doğru ad anahtarı, hatalı öneri ve çekimserlik ayrı raporlanır. Yeni bir ad uyumu 1.834 eski uyumdaki kaybı telafi etmiş sayılmaz.

## Sonucu değerlendirme

Yeni zarf anahtarı kişi ipucunu yalnız karşılaştırmada geri çeker. Tam öneri yoksa eski kişi işareti korunur. Tam anahtar ve kişi ayrı ölçülür. Yerel yöntemdeki 12 çelişki, yalnız kaynak zarfı önerildiğinde giderilmiş sayılır. 41 doğru zarf anahtarının, 112 ve toplam 1.834 eski kişi uyumunun kayıpları ayrı izlenir. Örtüşmeler çıkarılmış 2.216 konum ana panelin alt kümesidir. 2.173 karşılaştırma konumundaki yeni yanlışlar ve 257 önceki doğru seçime ters düşen öneriler kaydedilir.

Kapsam veya dosya tutarsızlığı koşuyu durdurur. Yöntemin başarısız olması sonuç yazımını engellemez. Ajan taslağıdır. P21, sözlük, etiketler, fiziksel seçimler ve eski deneyler sabit kalır. Eğitim, kalibrasyon, DEV, kapalı TEST ve ağ sorgusu yoktur.
