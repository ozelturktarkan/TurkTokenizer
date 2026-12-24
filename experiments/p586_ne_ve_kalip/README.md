# P586 · Ne, her ne kadar ve bağlaçlar

`BASLAT.cmd` iki kolu aynı koşuda yerel CPU ile karşılaştırır. P585 geniş kolu başlangıçtır. P584 geniş kolu, iki eski kayıpta geri alınacak çözümlemenin ve token dizisinin referansıdır.

## Kapsam

74 cümledeki 82 konumun 68'i DEV, 14'ü P225 verisindedir. Yazıma göre 67 “ne”, 12 “Ne” ve üç “NE” vardır. P585'teki dağılım 71 doğru, altı yanlış ve beş belirsizdir. Önceki eşitlik taramasına giren 36 konum ile kalan 46 konum birlikte incelenir. P578 havuzunda 507 aday vardır.

- **Kalıp kolu** “her ne kadar” içindeki eksiz ad seçimini inceler. Soldaki belirleyiciyi, sağdaki ilgeci ve aynı öbekte koşuldan sonra gelen “de / da” bağlacını arar. Yalnız P584'teki zamir seçimi P585'te ada dönmüşse ve eski tekil yol hâlâ mevcutsa o karara dönebilir.
- **Bağlam kolu** aynı kalıp denetimine ek olarak “ne … ne de” için ortak ad, yüklem ve önceden desteklenen ikinci bağlaç arar. Bitişik “nede” yazımı yalnız iki yönelme ve iki geniş zaman yüklemiyle birlikte ilk sözcük için ipucu olabilir. Yazım, birim sınırı ve “nede”nin çözümlemesi sabit kalır. Derece zarfı için sıfatla birlikte çoğul ad yüklemi ve çoğul zamir aranır. BPE komşusunun kayıtlı sıfat adayı ek destek verebilir. Komşunun rotası değişmez.
- İki kol aynı P585 bağlamını görür. Öneriler birbirini etkilemez. Aday yoksa, fiziksel yol tekil değilse veya ek kanıt yetersizse seçim korunur. Konum adresleri ve referans etiketleri seçimde kullanılmaz.

## Ölçüm

Karar izleri kapandıktan sonra 2.497 cümledeki 28.450 konum karşılaştırılır. P585'in 21 değişiminden iki kayıp ve bir bağlaç kazanımı 82 konumun içindedir. Diğer 18 kazanım ile “ay”, “sorun” ve “marka” karşıt örnekleri de ayrı izlenir. 22.159 doğru, 27 engel ve 489 tarihsel eşleşme durum, çözümleme ve kimlik dizileriyle denetlenir. P585'te kazanılan 19 doğru zaten 22.159'un içindedir. Belirsiz beş konumdaki bir değişim ayrıca sayılır.

Koşu başlangıcında dosya makbuzları, P21 kilidi, eski denetimler ve yeni yapay karşıt örnekler sınanır. `status.json` aşamayı gösterir. Başlatılınca `runs/<koşu>/run.log` oluşturulur. Kesintide aynı başlatıcı geçerli bir iz makbuzu varsa ölçümden devam eder. Tamamlanmış sonuçlar yeniden açılışta doğrulanır.

`SONUC.md` kol karşılaştırmasını gösterir. Koşu dizininde `inceleme_82.tsv`, `adaylar_507.tsv`, `geri_alma_2.tsv`, `diger_yanlis_4.tsv`, `p585_degisiklik_21.tsv`, `kazanim_19.tsv`, `karsit_3.tsv`, `degisimler.tsv`, `kayiplar.tsv` ve koruma tabloları yer alır. `sonuclar.json` sayımları, `receipt.json` dosya özetlerini saklar.

DEV ve P225 örnekleri kural geliştirmede görüldü. Bu karşılaştırma regresyon denetimidir. Kapalı TEST kullanılmaz. Eğitim, kalibrasyon, etiket düzenleme veya yayın değişikliği yapılmaz.
