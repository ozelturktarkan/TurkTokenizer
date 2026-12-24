# P420 · Tamlayanın türü ve fiilimsinin kişi uyumu

17 Aralık 2026 · [P419 koşu incelemesi](../p419_bas_ve_fiilimsi/KOSU-INCELEMESI.md) · Kayıtlı adaylar (yerel kayıt) · [Karar kodu](uyum.py) · [Çalıştırma kılavuzu](README.md)

**Bir ilgi eki okumasına uyan iyelikli ad bulmak, tamlayanın cümledeki görevini tek başına belirlemiyor.** Özellikle “benim” örneğinde aynı yazım iki sözcük türü taşıyor. “İşlerin” örneğinde ise aynı ilgi yolu iki ayrı başla uyumlu. Bunlar için farklı kanıtlar gerekiyor.

Aşağıdaki kayıtlar P418 ve P419’un mevcut adaylarından incelendi. Yorumlar geliştirme amaçlı ajan taslağıdır. P420’nin ölçümü kullanıcı koşusundan sonra [sonuçta](SONUC.md) yer alacak.

## Dört örnekte neyi sınayacağız?

| Konum ve alıntı | Önceki varsayımın dayanağı | Ek bağlam kanıtı |
|---|---|---|
| 2.1.2004/10–11 · “dizin hizmeti” | “diz” adının ilgi hâli ile “hizmet” adının üçüncü kişi iyeliği | “Dizin” aynı zamanda doğrudan yalın ad. Hemen sağındaki iyelikli adla belirtisiz tamlama kurabilir. Bu okuma “dizin hizmeti erişim denetimi kategorisini” dizisiyle uyumlu. |
| 2.1.6122/2–3 · “daraltmak için diski” | “iç” kökünün ilgi hâli ve “disk” adının iyelikli okuması | “Daraltmak” mastar, “için” ilgeç, “diski” ise aynı kökten belirtme hâli ile “biçimlendirmeye” bağlanabilir. Üç işareti birlikte arıyoruz. |
| 3.148.7/8–11 · “benim suç duyurusunda bulunmamı” | “ben” adının ilgi hâli, “duyuru” adının üçüncü kişi iyeliği ve bulunma hâli | “Suç duyurusu” kendi içinde tamlama. Birinci kişi zamiri “benim”, sağdaki “bulunmamı” ile uyuşuyor. P418’de iki fiil kökü yolunda da VN_MA, POSS_1_SING ve CASE_ACC var. |
| 3.352.6/24–26 · “işlerin rayına gireceğini” | “İş” adının çoğul ilgi yolu, “ray” adının üçüncü kişi iyeliği ve yönelme hâli | Aynı “işlerin” anahtarı “gireceğini”nin üçüncü kişi iyeliği taşıyan sıfat-fiil yoluna da uyuyor. “Rayına girmek” kalıbı değerlendirilmeden tek baş seçilmemeli. |

## Ortak karar

**T · Sözcük türü.** Tamlayanın yalın ad, ilgeç ve kişi zamiri alternatiflerini kendi anahtarlarıyla sakla. Yalın ad için yazımla aynı kökü, diğer ilgi okumasından farklı bir kökü ve bitişik üçüncü kişi iyeliğini birlikte iste. İlgeç için sol komşuda mastar ve sağ komşuda aynı ad kökünün iyelik ile belirtme hâli seçeneklerini ara. Yalnız bir ilgeç veya zamir adayı olması yeterli sayılmaz.

**K · Aynı ilgi anahtarına uyan iki baş.** Mevcut başın iyeliği ve dış hâli ile sağındaki fiilimsinin iyeliğini incele. Her iki çiftte tamlayan anahtarı birebir aynıysa ve kişi uyumu iki başta da sağlanıyorsa birden fazla olasılık kalır. P418’de kayıtlı iki ucu koru. Farklı anahtarlardan uygun parçaları birleştirme.

**TK · İki denetim ve zamir etkileşimi.** Ad okuması yakın başla eşleşirken, aynı kökün birinci veya ikinci kişi zamir okuması sağdaki fiilimsiyle eşleşebilir. Yakın başın hemen solunda yalın bir ad ve başta üçüncü kişi iyeliği ile dış hâl bulunması, iç tamlama olasılığını destekler. Bu durumda zamire uymayan yerel ilişkiyi askıya al. Uzak adayın hangi kişiyle uyumlu olduğunu kaydet. Koşu bu ilişkiyi doğru etiket olarak yazmaz.

## Sınırlar

- Sağdaki fiilimsi, mevcut başın hemen ardından gelmeli ve aynı tamlayana ait P418 çiftinde bulunmalı. Aradaki sözcüklerin konumları doğrulanır. Eşgüdüm, eksik arama, birden çok tamlayan, zincir veya örtüşme engelini aşan adaylar kullanılmaz.
- İlk sürümde VN_MA, PART_DIK ve PART_FUT sonrasındaki iyelik incelenir. İyelik ile fiilimsi arasına yalnız ZERO_NOUN girebilir. Bu dar kapsam daha uzun yan cümleleri kaçırabilir.
- Önceden kapanan uzak bir çift yalnız rakip okuma kanıtı olarak gösterilebilir. Aday üretimi veya yeniden seçim yapılmaz. Eski bir varsayımın askıya alınması o örneğin çözüldüğü anlamına gelmez.
- Konumlar eşleme ve raporlama için kullanılır. Karar kodunda bu dört örneğe ait adres, sözcük listesi veya kaynak etiketi yoktur. Kurallar bu örnekler incelenerek geliştirildiğinden sonuçlar bağımsız bir genelleme ölçümü oluşturmaz.
