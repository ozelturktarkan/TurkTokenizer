# P521 · Karşılaştırma yöntemi

## Girdiler ve kapsam

P21 kilidini, P520 inceleme makbuzunu ve sabitlenmiş dosyaları doğrula. P508 önbelleğinde eksiksiz aranan yazımlardan özgün P21 yollarını al. P501 sınırlarını ve işaretlerini TRAIN sırasıyla karşılaştır. 27.512 cümle ve 364.498 kaynak konumu boyunca P502’nin 18 kısmi dalını ve P514–P519 kişi ve zarf aşamalarını P520 ile aynı kapsamda yeniden hesapla.

Her uygun konumda E kararıyla birlikte kararın girdilerini P520 izleriyle eşleştir. Boş girdilerin konumları da uygunluk listesinde kayıtlıdır. Farkta koşu durur. Etiketler, kayıtlı seçici, korunan adresler ve P520’nin sonuç tabloları karar işlevine verilmez. P520 izleri yalnız yeniden üretim denetimini sağlar.

Bir konumda yalnızca tek dal öneri verdiyse ve bu dal aşağıdaki dört daldan biriyse yeni karşılaştırma yapılır. Adres listesiyle karar zorlanmaz. Çoklu dal bağı ve diğer dallar kapsam dışı değişiklik kontrolündedir. 100 çelişkinin 49’u dal oyları, 40’ı kişi ile zarf ayrımı, 11’i kök ile dış hâl ayrımı kaynaklıdır. İlk iki grup ana grubun dışındadır. Üç grupta da eski çelişki işareti saklanır. Son 11 konumda rakiplerin dayanakları ayrıca yazılır.

## Ortak algoritma

Her P21 anahtarının kökü, başlangıç türü, sıralı ekleri ve son türü birlikte incelenir. Karşılaştırma tam anahtar düzeyindedir. Farklı anahtarlardan ek veya tür birleştirilmez. Sınır, komşuluk ve bağın yönü denetlenir. Başka bir sözcüğe geçerken korunmuş aralıklar aşılmaz.

| Dal | İlk denetim | Rakip kanıtı |
|---|---|---|
| K02.2 | Belirleyiciden sonra çekimli tür adı, çoğul–iyelik–hâl sırası | Tek kişi ekine karşı yüzeyi tam karşılayan eksiz tür adı. Daha geniş koşulda diğer tek çekimler ve ad önündeki niteleyiciler |
| K04.2 | Soldaki ilgi ekli yol ve dış hâlsiz üçüncü kişi iyeliği | Sağda ad başıyla desteklenen eksiz sıfat veya belirleyici. Daha geniş koşulda kısa kökte üçüncü kişi iyeliği ve belirtme, yüklem önünde aynı kökün belirtme rakibi |
| K15.3 | -CA ile biten sıfat yolu ve sağda ad başı | Türkçe harf dönüşümüyle yüzeyi karşılayan eksiz ad, sıfat, zarf veya ilgeç. Geniş koşulda -ınca zarf-fiili de sınanır |
| K16.2 | Fiil kökü, gelecek sıfat-fiili ve varsa ardından iyelik. En çok yedi komşu içinde kesintisiz ad başı | Aynı kök ve önceki ek zincirinde kişi uyumlu çekimli gelecek veya aynı ek dizisinde adlaşmış yol. Bağlı başın zamir, zarf, ilgeç, eylem adı veya yüklem olasılığı ayrı sınanır |

Dar koşul yeni tek öneri için her eski adayın aynı tek rakibi güçlü biçimde desteklemesini ister. Geniş koşul ek kanıtlara da izin verir. Rakip belirsizse geniş koşulda tek öneri ertelenebilir. Yeterli ortak kanıtı olmayan çoklu liste korunur. P517’nin etkin kişi kısıtıyla çelişen bir rakip seçilemez. Eski bir doğruyu sırf kaynakta doğru olduğu için sabitleyen bir işlem yoktur. Denetimler genel hipotezlerdir, her bağlamda doğru oldukları varsayılmaz.

## Ölçüm ve teslim

Önce karar izini kapat ve özetini kaydet. Ardından P435 kayıtlarında cümle, sıra, belge, imza ve yazımı denetle. Ana grupta ve tüm alanda adaylar arasında kaynağı olan tek önerilerin uyumunu hesapla. Eksik aday ve diğer kapsam dışı kaynaklar yanlış sayılmaz. Eski tek yanlışın doğruya dönmesi, sessiz kalması ve başka bir yanlışa dönüşmesi ayrı tutulur. Çokludan tek öneriye geçişler, kaybolan doğru yollar ve eski doğru seçiciye karşı yeni risk ayrı gösterilir.

Ana gruptaki 5.038 eski doğru ve 2.192 yanlış için dayanak P520 E’dir. Panelde 1.834 eski kişi uyumu, 41 yerel zarf uyumu ve 257 eski doğru seçim önceki kayıtlarından ayrıca ölçülür. E koşulu zaten 10 yerel zarfı kaybetmiş ve iki panel seçimine ters düşmüştür. P521’in kaybını hesaplarken E’de var olan kayıp ve riskler yeni sayılmaz.

Bir koşulun doğruluk oranı sessiz kalarak yükselebilir. Öneri sayısı, doğrudan düzeltme, yeni yanlış, kayıp ve seçici riskini birlikte değerlendir. Her rapor yalnız inceleme içindir. Kayıtlı etiket ya da model çıktısı üzerine yazılmaz.
