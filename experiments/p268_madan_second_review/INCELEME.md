# P268 · On iki konumun karşı okumaları

[Sonuç](SONUC.md) · İlk itirazlar (yerel kayıt) · İnceleme verisi (yerel kayıt) · Öneriler (yerel kayıt)

Bu bir ajan taslağı. İlk okumalar P265 ile P266’dan geliyor. P268’de önceki etiketler biliniyordu. Her konumda önce karşı yorumu yazdım, ardından cümleyi ve iki yolu karşılaştırdım. Metinde hedef sözcük kalın. Uzun cümlelerden kesitler gösteriliyor. Tam sözcük dizileri inceleme verisinde mevcut.

Adresin son sayısı sıfırdan başlayan sözcük sırası. P21 metin birimi ayrıca gösteriliyor. Her yol için önce çözümleme kimliği, ardından kök ve ek kayıtları var.

## B06 · uygulamadan · Özne belirsiz, hedef açık

`2.1.2783/7` · P21 birimi 14 · P265 · Özne ve nesne

> Görüntülenen bir kısayol menüsü varsa, komut **uygulamadan** menüyü kapatır.

**Karşı okuma**

Komut cümlenin öznesi olabilir mi? O zaman “uygulamadan” yazılımı veya komutun geldiği yeri anlatabilir.

**Cümledeki dayanak**

“Komut uygulamak” doğal bir birlik. Bu okumada bir işlev menüyü kapatıyor ve hiçbir komutu yürütmüyor. “Komut” belirtisiz nesne, “menüyü” ise “kapatır”ın nesnesi. Cümlede menüyü kapatan tuş veya işlev adlandırılmıyor. “Komut” özne sayılırsa “uygulamadan” yazılıma bağlanabilir. Fiil okumasını daha güçlü buluyorum, ancak bu ayrımı doğrulayacak açık bir özne yok. P15’teki doğrudan yazılım adı P21’de bulunmuyor. Bu eksikliği fiil lehine kanıt saymadım.

B07’de “üretmesini ister” yazılımdan ne istendiğini bildiriyor. B06’da böyle bir bağ yok. B23 ile R080 işlem atlamanın mümkün olduğunu gösterse de B06’nın öznesini belirlemiyor.

| Yol | Parçalar | Fiziksel tanık |
|---|---|---|
| Kayıtlı | uygula + ma + dan | `783eaf5e897218398955520e` · `ZL:24856` + `flE0003` + `hlE0025` |
| Açık seçenek | uygula + madan | `553b6b8e9a86c484a311deb5` · `ZL:24856` + `flE0086` |

Kayıtlı P15 ve P21 çözümlemeleri

- `uygula+Verb+Pos^DB+Noun+Inf2+A3sg+Pnon+Abl`
- `["uygula","VERB",[["VN_MA","NOUN"],["CASE_ABL","-"]],"NOUN"]`

İncelenen zarf-fiil yolu için hedef ataması yapılmadı

- `uygula+Verb+Pos^DB+Adverb+WithoutHavingDoneSo`
- `["uygula","VERB",[["CONV_MADAN","ADV"]],"ADV"]`

P15’teki üçüncü seçenek `uygulama+Noun+A3sg+Pnon+Abl`. P21’de bu doğrudan ad yolu yok.

## B30 · söylemeden · A → Z önerisi

`3.277.17/19` · P21 birimi 38 · P265 · Sözün söylenmemesi

> … olduğunu ardından da tanımadığı saldırganın hiç bir şey **söylemeden** kendisine ateş ettiğini söyledi.

**Karşı okuma**

“Söylemeden önce” okumasıyla söz daha sonra söylenmiş olabilir. Sondaki “söyledi” bu söze mi ait?

**Cümledeki dayanak**

“Hiç bir şey” söz söyleme eyleminin nesnesi. Yan cümledeki kişi olay sırasında konuşmuyor. Sondaki “söyledi” ise olayı anlatan Çelik’e ait. Sondaki fiil, yan cümledeki kişinin daha sonra konuştuğuna kanıt sağlamıyor. Öneri aktarılan olayla sınırlı.

B27’de ayrılmadan önce söz söyleme isteği, B28 ve B29’da “söylemeden geçemeyeceğiz” kalıbı var. R105’te de bir eylemi atlama olanağı dile getiriliyor.

| Yol | Parçalar | Fiziksel tanık |
|---|---|---|
| Kayıtlı | söyle + me + den | `b207a2b8f967e77ecc4d3f03` · `ZL:21768` + `flE0004` + `hlE0026` |
| Öneri | söyle + meden | `f39eadacfbc2fee8b584a325` · `ZL:21768` + `flE0087` |

Kayıtlı P15 ve P21 çözümlemeleri

- `söyle+Verb+Pos^DB+Noun+Inf2+A3sg+Pnon+Abl`
- `["söyle","VERB",[["VN_MA","NOUN"],["CASE_ABL","-"]],"NOUN"]`

Önerilen P15 ve P21 çözümlemeleri

- `söyle+Verb+Pos^DB+Adverb+WithoutHavingDoneSo`
- `["söyle","VERB",[["CONV_MADAN","ADV"]],"ADV"]`

## R009 · ayırmadan · A → Z önerisi

`1.3.165/5` · P21 birimi 10 · P266 · Bakışın sürmesi

> Kuyruğunu dikmiş, gözünü Dick'ten **ayırmadan** ondan gelebilecek olası bir saldırıdan korunmak için kolluyordu …

**Karşı okuma**

Bakış biraz sonra başka yöne çevrildiyse kollama yalnızca ondan önceki zamanı anlatıyor olabilir.

**Cümledeki dayanak**

“Gözünü” nesne, “Dick’ten” ise bakışın ayrılabileceği kişiyi gösteriyor. Kendini kollayan hayvan o sırada bakışını Dick üzerinde tutuyor. “Dick’ten” kendi başına “ayırmak” fiilinin tümleci. Ana yüklem bir ayırma olayını ayrılma durumunda istemiyor. Metin, bakışın ne zaman çevrileceğini söylemiyor.

R011’de başka bir kişi ve hedefle bakış yine sürüyor. R010’da “önce” açık bir sıra kuruyor.

| Yol | Parçalar | Fiziksel tanık |
|---|---|---|
| Kayıtlı | ayır + ma + dan | `d75fe25e0e933337e26efdb9` · `ZL:1858` + `flE0003` + `hlE0025` |
| Öneri | ayır + madan | `220a65a6857ab2ffb22f381d` · `ZL:1858` + `flE0086` |

Kayıtlı P15 ve P21 çözümlemeleri

- `ayır+Verb+Pos^DB+Noun+Inf2+A3sg+Pnon+Abl`
- `["ayır","VERB",[["VN_MA","NOUN"],["CASE_ABL","-"]],"NOUN"]`

Önerilen P15 ve P21 çözümlemeleri

- `ayır+Verb+Pos^DB+Adverb+WithoutHavingDoneSo`
- `["ayır","VERB",[["CONV_MADAN","ADV"]],"ADV"]`

## R011 · ayırmadan · A → Z önerisi

`3.210.10/3` · P21 birimi 6 · P266 · Bakışın sürmesi

> Gözlerimi penaltı noktasından **ayırmadan** fısıldadığımı hatırlıyorum.

**Karşı okuma**

Fısıldama gözlerin çevrilmesinden önceki tek ana yerleştiriliyor olabilir.

**Cümledeki dayanak**

Gözler penaltı noktasında kalırken kişi fısıldıyor. “Gözlerimi” ve “penaltı noktasından” birlikte “ayırmak” fiiline bağlanıyor. Hatırlanan şey fısıldama. Bakışın yönünün değişmesi için belirlenmiş bir an yok. Yorum yalnızca fısıldama anını kapsıyor.

R009’da bakış kişinin üzerinde, burada bir noktada. R010’daki “ekmekten ayırmadan önce” ifadesinde sonraki iş açıkça belirtiliyor.

| Yol | Parçalar | Fiziksel tanık |
|---|---|---|
| Kayıtlı | ayır + ma + dan | `d75fe25e0e933337e26efdb9` · `ZL:1858` + `flE0003` + `hlE0025` |
| Öneri | ayır + madan | `220a65a6857ab2ffb22f381d` · `ZL:1858` + `flE0086` |

Kayıtlı P15 ve P21 çözümlemeleri

- `ayır+Verb+Pos^DB+Noun+Inf2+A3sg+Pnon+Abl`
- `["ayır","VERB",[["VN_MA","NOUN"],["CASE_ABL","-"]],"NOUN"]`

Önerilen P15 ve P21 çözümlemeleri

- `ayır+Verb+Pos^DB+Adverb+WithoutHavingDoneSo`
- `["ayır","VERB",[["CONV_MADAN","ADV"]],"ADV"]`

## R012 · bakmadan · A → Z önerisi

`3.101.105/5` · P21 birimi 10 · P266 · İki yöne de bakmama

> Ne rakibe, ne hakeme **bakmadan** yerden kalkıp, topla oyuna devam etmek istiyor …

**Karşı okuma**

“Ne … ne …” olumsuzluğu zaten veriyorsa “bakmadan” ikinci bir olumsuzluk doğurabilir. Bakma sonradan gerçekleşecek bir aşama da olabilir.

**Cümledeki dayanak**

“Ne rakibe, ne hakeme” iki yönü sıralıyor. Her ikisi de “bakmak” fiiline bağlanıyor. Anlatılan istek, iki tarafa da bakmaksızın yerden kalkıp oyuna devam etmek. “Ne … ne …” ile olumsuz biçimin birlikte kullanımı alışılmadık. Bu durum bir bakma olayından ayrılma ilişkisi kurmuyor. Sonraya bırakılan bir bakış da belirtilmiyor. Yalnız istek yorumlanıyor, oyuncunun ne yaptığı çıkarılmıyor.

R013’te “önce” var. R014’te ölçütü önemsememe, R015 ve R016’da kalıplaşmış kullanım ayrıca ele alınmalı.

| Yol | Parçalar | Fiziksel tanık |
|---|---|---|
| Kayıtlı | bak + ma + dan | `0d8bcbcb0d08da1965f4d1c1` · `ZL:2132` + `flE0003` + `hlE0025` |
| Öneri | bak + madan | `4208d8085c79190378eed173` · `ZL:2132` + `flE0086` |

Kayıtlı P15 ve P21 çözümlemeleri

- `bak+Verb+Pos^DB+Noun+Inf2+A3sg+Pnon+Abl`
- `["bak","VERB",[["VN_MA","NOUN"],["CASE_ABL","-"]],"NOUN"]`

Önerilen P15 ve P21 çözümlemeleri

- `bak+Verb+Pos^DB+Adverb+WithoutHavingDoneSo`
- `["bak","VERB",[["CONV_MADAN","ADV"]],"ADV"]`

## R022 · bulunmadan · A → Z önerisi

`2.1.706/5` · P21 birimi 10 · P266 · Bir işlemi atlayabilme

> İletişim kutusunu herhangi bir eylemde **bulunmadan** kapatabilirsiniz, ancak çakışmayı çözmeden listeden çıkamaz, …

**Karşı okuma**

Kutu bir işlemden önce kapatılıyor olabilir. “Bulun-” için bul fiilinin edilgen yolu da aday.

**Cümledeki dayanak**

“Herhangi bir eylemde bulunmak” bir işlem yapmayı anlatıyor. “Kapatabilirsiniz” işlemi yapmaksızın kutuyu kapatmaya izin veriyor. “Bulun” kökünü korudum. “Bir eylemde” ifadesi, bulunan bir nesneyi göstermiyor. “Bul” kökünden edilgen okumaya geçmek “eylemde bulunmak” bağını koparıyor. Cümle işlemi daha sonra yapacağını söylemiyor.

R128’de “çıkamaz” ayrı bir koşul kuruyor. R023’te de gerekli oy miktarı var. B23’te kutu, kaydetme atlanarak kapatılıyor.

| Yol | Parçalar | Fiziksel tanık |
|---|---|---|
| Kayıtlı | bulun + ma + dan | `454a48cb32ad9fc3345e0afb` · `ZL:3600` + `flE0003` + `hlE0025` |
| Öneri | bulun + madan | `f3ea7dfaf260e68a3ac4e0d3` · `ZL:3600` + `flE0086` |

Kayıtlı P15 ve P21 çözümlemeleri

- `bulun+Verb+Pos^DB+Noun+Inf2+A3sg+Pnon+Abl`
- `["bulun","VERB",[["VN_MA","NOUN"],["CASE_ABL","-"]],"NOUN"]`

Önerilen P15 ve P21 çözümlemeleri

- `bulun+Verb+Pos^DB+Adverb+WithoutHavingDoneSo`
- `["bulun","VERB",[["CONV_MADAN","ADV"]],"ADV"]`

P21’in dört adayı arasında `bul + VOICE_PASS` ile başlayan iki yol da var. Öneride `bulun` kökü korunuyor. R128 aynı cümlede 10. dizinde, P21 birimi 20.

## R087 · kaybetmeden · A → Z önerisi

`3.24.12/2` · P21 birimi 4 · P266 · Ümidin korunması

> Ama ümitlerimizi **kaybetmeden** mücadelemize devam edeceğiz.

**Karşı okuma**

“Ümitleri kaybetmeden önce” mücadele için bir son tarih koyuyor olabilir.

**Cümledeki dayanak**

“Ümitlerimizi” kaybetme fiilinin nesnesi. Konuşanlar mücadeleyi sürdürme niyetleriyle birlikte ümitlerini koruyacaklarını da dile getiriyor. Gelecek zaman bir niyeti bildiriyor. Ümitlerin yitirileceği belirli bir son an verilmiyor. Mücadelenin sonucuna ilişkin çıkarım yapmıyorum.

R088’de korunmuş bir özellik geçmişe dönük anlatılıyor. R084–R086’daki “zaman” ve “vakit” ile kurulan hız anlamı burada yok.

| Yol | Parçalar | Fiziksel tanık |
|---|---|---|
| Kayıtlı | kaybet + me + den | `1f4cfba89b9dac8687697e8a` · `ZL:12594` + `flE0004` + `hlE0026` |
| Öneri | kaybet + meden | `45c611f73998c313227e2eba` · `ZL:12594` + `flE0087` |

Kayıtlı P15 ve P21 çözümlemeleri

- `kaybet+Verb+Pos^DB+Noun+Inf2+A3sg+Pnon+Abl`
- `["kaybet","VERB",[["VN_MA","NOUN"],["CASE_ABL","-"]],"NOUN"]`

Önerilen P15 ve P21 çözümlemeleri

- `kaybet+Verb+Pos^DB+Adverb+WithoutHavingDoneSo`
- `["kaybet","VERB",[["CONV_MADAN","ADV"]],"ADV"]`

## R088 · kaybetmeden · A → Z önerisi

`3.165.48/5` · P21 birimi 10 · P266 · Özgünlüğün korunması

> Ancak günümüze özgünlüğünden hiçbir şey **kaybetmeden** ulaşan tek kilise Debre Birhan Selasiye Kilisesi.

**Karşı okuma**

“Özgünlüğünden” bir kaynak gösterdiğine göre ikinci ayrılma yorumu da gerekebilir. Kayıp yalnızca daha sonraya bırakılmış olabilir.

**Cümledeki dayanak**

“Özgünlüğünden hiçbir şey” olası kaybın hangi özellikten ve ne miktarda olacağını ifade ediyor. Kilisenin günümüze ulaşırken bu özelliğini koruduğu söyleniyor. “Özgünlüğünden” kaybetme fiiline bağlanıyor. “Günümüze” varış zamanını gösteriyor. Kaybın daha sonra gerçekleşeceği yönünde bir bilgi yok.

R087 geleceğe ilişkin bir niyet, R088 bugüne kadar korunduğu söylenen bir özellik. R084–R086’daki hız yorumunu bu iki kullanıma taşımadım.

| Yol | Parçalar | Fiziksel tanık |
|---|---|---|
| Kayıtlı | kaybet + me + den | `1f4cfba89b9dac8687697e8a` · `ZL:12594` + `flE0004` + `hlE0026` |
| Öneri | kaybet + meden | `45c611f73998c313227e2eba` · `ZL:12594` + `flE0087` |

Kayıtlı P15 ve P21 çözümlemeleri

- `kaybet+Verb+Pos^DB+Noun+Inf2+A3sg+Pnon+Abl`
- `["kaybet","VERB",[["VN_MA","NOUN"],["CASE_ABL","-"]],"NOUN"]`

Önerilen P15 ve P21 çözümlemeleri

- `kaybet+Verb+Pos^DB+Adverb+WithoutHavingDoneSo`
- `["kaybet","VERB",[["CONV_MADAN","ADV"]],"ADV"]`

## R092 · koymadan · A → Z önerisi

`3.350.4/6` · P21 birimi 12 · P266 · Sermaye koymadan finansman

> Türkiye de yerleşmiş uygulama şirkete sermaye **koymadan** borçlanma yoluyla finansman sağlamaktır.

**Karşı okuma**

Şirketler önce borçlanıp sonra sermaye koyuyor olabilir. “Koymadan” yalnızca sırayı bildirebilir.

**Cümledeki dayanak**

“Şirkete” ve “sermaye” koyma fiiline bağlanıyor. “Borçlanma yoluyla” o işlemde finansmanın nasıl sağlandığını açıklıyor. İşlem, şirkete sermaye eklenmeksizin tarif ediliyor. Cümle iki aşamalı bir takvim vermiyor. Daha sonra sermaye konulup konulmadığı bilinmiyor. Öneri açıklanan finansman biçimini kapsıyor.

R091’de yağın eklenmemesini “hiç” belirginleştiriyor. R092’de “hiç” yok. Borçlanma seçeneğinin belirtilmesi, sermaye eklememe yorumunu destekliyor. R099’un taban sorusu ayrıca duruyor.

| Yol | Parçalar | Fiziksel tanık |
|---|---|---|
| Kayıtlı | koy + ma + dan | `e80ea6b3fc88d917143561fd` · `ZL:13893` + `flE0003` + `hlE0025` |
| Öneri | koy + madan | `f3f3a491f0ad2819431b962a` · `ZL:13893` + `flE0086` |

Kayıtlı P15 ve P21 çözümlemeleri

- `koy+Verb+Pos^DB+Noun+Inf2+A3sg+Pnon+Abl`
- `["koy","VERB",[["VN_MA","NOUN"],["CASE_ABL","-"]],"NOUN"]`

Önerilen P15 ve P21 çözümlemeleri

- `koy+Verb+Pos^DB+Adverb+WithoutHavingDoneSo`
- `["koy","VERB",[["CONV_MADAN","ADV"]],"ADV"]`

## R098 · kıpırdamadan · A → Z önerisi

`1.15.286/1` · P21 birimi 2 · P266 · Başlangıçta hareketsizlik

> Hiç **kıpırdamadan** Müdür Bey'i dinlemeye koyuldu : - Tek kelime …

**Karşı okuma**

“Dinlemeye koyuldu” yalnızca başlangıç anını belirtiyor. Kıpırdamak daha sonraki eylem olabilir.

**Cümledeki dayanak**

“Hiç” hareket etmeme anlamını güçlendiriyor. Kişi Müdür Bey’i dinlemeye başlarken hareketsiz. “Koyuldu” bu başlangıcı belirliyor. Başlangıçtan sonra hareket mümkün. Metin ilk kıpırdanışı bir zaman sınırı olarak vermiyor. Hareketsizliği bütün konuşmaya yaymadım.

R097’de “duruyordu” süren bir hali gösteriyor. R098’de eşlik eden durum yalnız dinlemenin başlangıcı için açık.

| Yol | Parçalar | Fiziksel tanık |
|---|---|---|
| Kayıtlı | kıpırda + ma + dan | `9afc835739d8b0937637d206` · `ZL:13041` + `flE0003` + `hlE0025` |
| Öneri | kıpırda + madan | `aa46e9dc4494dc1921b88653` · `ZL:13041` + `flE0086` |

Kayıtlı P15 ve P21 çözümlemeleri

- `kıpırda+Verb+Pos^DB+Noun+Inf2+A3sg+Pnon+Abl`
- `["kıpırda","VERB",[["VN_MA","NOUN"],["CASE_ABL","-"]],"NOUN"]`

Önerilen P15 ve P21 çözümlemeleri

- `kıpırda+Verb+Pos^DB+Adverb+WithoutHavingDoneSo`
- `["kıpırda","VERB",[["CONV_MADAN","ADV"]],"ADV"]`

## R129 · çözmeden · A → Z önerisi

`3.245.8/7` · P21 birimi 14 · P266 · Varsayılan davranış

> İstenen hiçbir şey üretmeden, milletin meselelerini **çözmeden** değerler üzerinden kutuplaşma, zıtlaşma yaratarak bedava oy …

**Karşı okuma**

Sorunlar seçimden sonra çözülecekse “çözmeden” zaman veya ön koşul bildiriyor olabilir.

**Cümledeki dayanak**

“Üretmeden” ile “çözmeden” aynı görevi üstleniyor. Yapılmayan iki işin karşısında “yaratarak” ile tarif edilen davranış var. Üçü de “oy alalım” sözüne bağlanıyor. Konuşan kişi bir tutumu eleştiriyor. Cümleden oy alındığı, sorunun sonra çözüldüğü veya çözümün oylamanın ön koşulu olduğu çıkarılamıyor.

R128’de “çözmeden … çıkamaz” açık bir zorunluluk getiriyor. R022 o cümlede izin verilen başka bir işlemi anlatıyor.

| Yol | Parçalar | Fiziksel tanık |
|---|---|---|
| Kayıtlı | çöz + me + den | `9586e0428ba8e5cb8a680356` · `ZL:4990` + `flE0004` + `hlE0026` |
| Öneri | çöz + meden | `928fa466d9ef383f528aa475` · `ZL:4990` + `flE0087` |

Kayıtlı P15 ve P21 çözümlemeleri

- `çöz+Verb+Pos^DB+Noun+Inf2+A3sg+Pnon+Abl`
- `["çöz","VERB",[["VN_MA","NOUN"],["CASE_ABL","-"]],"NOUN"]`

Önerilen P15 ve P21 çözümlemeleri

- `çöz+Verb+Pos^DB+Adverb+WithoutHavingDoneSo`
- `["çöz","VERB",[["CONV_MADAN","ADV"]],"ADV"]`

## R134 · çıkmadan · A → Z önerisi

`3.95.10/34` · P21 birimi 68 · P266 · Bir süre dışarı çıkmama

> … Mahkum evi ' tabir edilen yerlerde hiç dışarıya **çıkmadan** aylarca, bazen yıllarca zorunlu ikamet ettirilir.

**Karşı okuma**

Aylarca içeride kalma, ilk dışarı çıkıştan önceki zaman aralığını tanımlıyor olabilir. “Çıkma” adı da denenebilir.

**Cümledeki dayanak**

“Dışarıya” çıkma yönünü, “hiç” o hareketin gerçekleşmediğini gösteriyor. “Aylarca, bazen yıllarca” ikamet süresini belirtiyor. Bu süre boyunca dışarı çıkılmadığı anlatılıyor. İlk çıkışa ilişkin bir tarih veya sonraki adım verilmiyor. Yön ve olumsuzluk fiile bağlanıyor. “Çıkma” adından ya da sıfatından başlayan diğer iki aday için cümlede dayanak yok.

R132 ve R136–R138’de “önce” açık. R135, R139 ve R140’ta da zaman ilişkisi inceleniyor. R133’teki ruh hali ayrı bir anlam taşıyor.

| Yol | Parçalar | Fiziksel tanık |
|---|---|---|
| Kayıtlı | çık + ma + dan | `07313dc3073fffbec2e802d4` · `ZL:4697` + `flE0003` + `hlE0025` |
| Öneri | çık + madan | `3b2f1ae2b4d4bb32358a9198` · `ZL:4697` + `flE0086` |

Kayıtlı P15 ve P21 çözümlemeleri

- `çık+Verb+Pos^DB+Noun+Inf2+A3sg+Pnon+Abl`
- `["çık","VERB",[["VN_MA","NOUN"],["CASE_ABL","-"]],"NOUN"]`

Önerilen P15 ve P21 çözümlemeleri

- `çık+Verb+Pos^DB+Adverb+WithoutHavingDoneSo`
- `["çık","VERB",[["CONV_MADAN","ADV"]],"ADV"]`

Diğer iki yol `çıkma / ADJ` ve `çıkma / NOUN` ile başlıyor. Öneri `çık / VERB` kökünü koruyor.

## Aynı yazılışın diğer konumları

Her satır P267 arşivindeki (yerel kayıt) aynı yazılışları kapsıyor. Sağ sütuna bu aşamada yeni hedef yazılmadı. R091 ile R097’nin önceki önerileri P267’de duruyor.

| Yazılış | P268’de incelenen | Yalnız karşılaştırılan |
|---|---|---|
| uygulamadan | B06 | B07 |
| söylemeden | B30 | B27, B28, B29 |
| ayırmadan | R009, R011 | R010 |
| bakmadan | R012 | R013, R014, R015, R016 |
| bulunmadan | R022 | R023 |
| kaybetmeden | R087, R088 | R084, R085, R086 |
| koymadan | R092 | R091 |
| kıpırdamadan | R098 | R097 |
| çözmeden | R129 | R128 |
| çıkmadan | R134 | R132, R133, R135, R136, R137, R138, R139, R140 |
