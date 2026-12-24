# P526 · Yöntem ve sayım

## Başlangıç

Temel karar, P525’in 20261222T164222397799Z koşusundaki ek öneridir. Hazırlıkta P525 inceleme makbuzu, koşu kimliği, girdi ve paket özetleri, 18 önceki çıktı ve inceleme grupları denetlenir. Kullanıcı koşusunda kararlı P21 kilidi doğrulanır. P501 gözlemleri, P508 adayları ve mevcut TRAIN üzerinden P521–P525 kararları aynı sıra ile yeniden hesaplanır. Her cümlenin uygun konum dizini ve dolu izlerde P525’in bütün alanları saklanan karşılıklarıyla eşleşmelidir.

Karar işlevi P525 ek önerisinin P524 ortak yolundan ayrıldığı 644 konumda çalışır. Her iki yol da mevcut P21 adaylarıdır. Hedefin adresi, kaynak etiketi, seçici tercihi ve değerlendirme grubu kural seçmek için kullanılmaz. Eşleşme karşılaştırması tarama izleri kapandıktan sonra yapılır.

## Karar koşulları

- **ek25** P525 temelidir.
- **dar26** güçlü öbek kanıtı varsa tek ve izinli rakip yola geçer.
- **ek26** aynı kararları içerir. Daha belirsiz öbek okumalarını da sınar. Seçilebilir tek rakip yoksa her iki koşul P525 kararını saklar. Sessizliğe dönüş ve aday ekleme yoktur.

Bağlam en fazla iki sola ve dört sağa uzanır. P502 komşuluk bilgisi, öbek sınırı, noktalama ve belirli bağlaçlar pencereyi keser. Ekler aynı çözümleme yolunda aranır. Çeşitli komşu adaylarının bulunması o komşunun çözümünün kesinleştiği anlamına gelmez. Bu nedenle farklı kanıt düzeylerinin maliyeti ayrı ölçülür.

1. K04.2’de ilgi ekli ad ve ilgeç rakibi birlikte incelenir. İşaret sözü, amaç öbeği, emir, ol- yüklemi, belirleyici ve niteleyici dizisi aranır. İyelik ve belirtme rollerinin karışabileceği yerlerde P525’in adayıyla önceki iyelik yolu veya eksiz rakip karşılaştırılır.
2. K16.2’de fiille yarışan çoğul ad, ad-fiilin çoğul ve dış hâli, uzak yüklem ve araya giren niteleyici aranır. Ayrı bir yüklem bulunmadan çekimli fiil okuması da olan çoğul baş, yalnız ek koşulda sınanır.
3. K02.2’de ardışık ayrılma ve yönelme, belirleyicili sıfat ve eksiz sıfatla yarışan sıfat-fiil değerlendirilir.
4. K15.3’te özel adın yanında unvan, tekrarlanan niteleyici ve eşitlik ekine rakip yumuşamış yönelme biçimi incelenir.

## Kontroller

- 11.613 ana konumun ayrık sayımı 6.586 koruma, 56 odak, 5 eksik, 982 değişmeyen yanlış, 8 eski kaynak uyuşmazlığı ve 3.976 diğer konumdur. Son grup 3.933 çoklu, 11 çelişki ve kalan 32 puanlanamayan tek öneriden oluşur.
- 644 etkin konumda 41 kayıp + 15 başka yanlış + 583 önceki kazanım + 5 eksik yer alır. Beş eksiklik dört kök ve bir tür eksiğidir. Bu beşinde karar izlenir, düzeltme veya kayıp sayılmaz.
- 6.586 eşleşmenin 583’ü yeniden değerlendirilir. Diğer 6.003’ü yapısal olarak sabit kalır. 284.294 dış konumda değişim kabul edilmez. Önerisiz konumlar da tam sayımdadır.
- Önceki incelemenin dokuz kaynak örneği hem kazanım hem kayıp içerir. Karşılaştırma için ayrı tabloya yazılır. Sekiz eski olası etiket farkı, 17 risk, 100 çelişki, 1.834 kişi, 41 zarf ve 257 seçici kontrolü ayrıca izlenir. Bu alt gruplar örtüşebilir.

## Yorum

Kaynakla birebir eşleşen tek öneri doğrudur. Geri kazanım, P525’te kaybedilmiş doğrunun yeniden eşleşmesidir. Diğer düzeltmeler P525’te farklı bir yanlış yola geçen 15 konumdan gelir. Net değişim bu iki sayının toplamından yeni kayıplar çıkarılarak bulunur. Farklı bir yanlışa geçiş ve puanlanamayan değişim ayrı sayılır. Kayıplar rapora yazılır. Veri, yol, kapsam veya sayaç tutarsızlığı koşuyu durdurur.

19 dosyanın özeti koşu makbuzuna yazılır. Koşu sonu denetimi P525 izleriyle ve kaynak tablosuyla karşılaştırmayı yeni karar üretmeden yapar. Kaynak uyumu aynı TRAIN üzerindeki geliştirme ölçüsüdür. Bağımsız doğruluk iddiası, otomatik etiket değişimi, üretime aktarma, A1–A2–A3 eğitimi, DEV ve kapalı TEST kullanımı yoktur.
