# P466 · Arayüz etiketini yönergeden ayırma

## Deney düzeni

[P465’teki dörtlü planın](../p465_eylem_adi_tamlama/DORTLU-PLAN.md) ilk paketinde P406, P407, P408, P409 ve P412 arşivleri kullanılır. Daha önce görülmüş TRAIN cümlelerinde arşiv beklentileri ajan taslağıdır. Aday durumu sınırlı olduğu için her dalın bağlam kararı ve P21 yolu ayrı raporlanır.

| Dal | Ana konum | Bağ için aranan kanıt |
|---|---:|---|
| K07.1 · Seçilen etiket | 5 | Bir “Konuşma Tanıma’yı”, iki “Tanımla’yı” ve iki “Aç’ı” için ad aralığı, belirtme biçimi ve hemen sağdaki seçme veya tıklama eylemi |
| K07.2 · İşlem ortamı | 3 | “Konuşma Tanıma’da” ve iki “Düzenleyicisi’nde” için aracın sonu, bulunma biçimi ve sağdaki kullanım ya da bulunma yüklemi |
| K07.3 · Araca bağlı tamlayan | 3 | “Tanıma’nın” ve iki “Okuyucusu’nun”dan üçüncü kişi iyeliği taşıyan fiilimsiye yönelen ilgi bağı |
| K07.4 · Doğrudan yönerge | 3 | “Açın” ve iki “açın” için önceki belirtme biçimli adın sınırı ve tümce sonunda ikinci çoğul kişi emri |

Beş tıklama dışı belirtme örneği K07.1’in yanlış etkinleşmesini denetler. “Tek Oturum Açma’nın … etkinleştirilmesini” farklı bir adla aktarım kontrolüdür. İkisi de ana sonuçtan ayrı tutulur. İki “Aç’ı tıklatın” ile iki küçük harfli “açın” aynı metinlerin tekrarlarıdır. 14 ana konumun 12 farklı metni ayrıca sayılır.

## Algoritma ve sınırlar

P453’ün aday önbelleği ve yalnız gerekirse donmuş P21 kullanılır. Birim sınırları sabittir. Aynı grup içinde boşlukla ayrılmış büyük harfli bitişik sözcükler kesmeye kadar ad aralığı adayı verir. Bu bir sezgiseldir. Başta büyük harfli sıfat, tek sözcüklü araç veya kesmesiz ad için genelleme yapılmaz. Aracın çok sözcüklü olması ve eylem adı ya da araç adı ile uyumlu son biçim aranır. Eş yazımlı fiziksel yerleri kesin ayırdığı varsayılmaz.

Tıklama için komşu eylem, ortam için en çok on, ilgi için en çok sekiz birim ileri taranır. Eylem kanıtı tek adaydan gelir. Noktalama, bağlaç, farklı grup veya başka bir kesmeli ad geçilmez. Ortamdan hemen sonraki tek virgül istisnadır. Emrin yönettiği adın hedef konumu, emirden önceki kesmeli sözcüktür. Belirtme biçimini gösteren yüzey aralığı, adın aday listesi boşken de korunabilir. Olumsuz ve tekil emirler bu dar denemenin dışındadır.

Hedef adresi ve arşiv beklentisi taramadan sonra açılır. Bağ uyumu için dal, adın iki sınırı, adın tüm sözcükleri ve karşı uç aynı olmalıdır. Bir aday yoksa bağ önerisi izde kalır. P416 kuralıyla uyumlu tam yol ve tam kaynak desteği ayrı sayılır. Bir kaynak anahtarı yokken seçiciye hata yazılmaz. Tümceyi paylaşan ek öneriler ayrıca listelenir. Arşiv ile güncel fiziksel aday farkları görünür kalır.

Arşivde K07.2’nin üç hedefinde de aday listesi boş. K07.3’te “Tanıma’nın” için liste boş, “Okuyucusu’nun” için ilgi adayı var ancak kökü kaynakla farklı. K07.4’te “Açın”ın eski kaynak anahtarı özel ad, P408 tercihi emir. İkisi ayrı tutulur. Yapay olumlu ve karşıt örnekler dalı sınar, doğal aday eksikliklerinin paydasına girmez.

Kayıtlar üretime uygulanmaz. Üç yazım ve 52 eski aday eksikliği ayrı kalır. Eğitim, kalibrasyon ve kapalı TEST kullanılmaz. Kısmi kanıt ve açık kalan sorunlar koşu sonrasında P438’e göre dal bazında değerlendirilecektir.
