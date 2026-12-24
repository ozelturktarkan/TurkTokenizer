# P269 · Altı konumda koşul ve derecenin kapsamı

[Sonuç](SONUC.md) · Karşı okumalar (yerel kayıt) · Tüm kayıtlar (yerel kayıt) · Beş öneri (yerel kayıt)

İlk okumalar P265 ve P266’dan geliyor. P269’da eski etiketler biliniyordu. Karşı yorumları kararları yazmadan önce kaydettim. Kalın sözcük incelenen konumu gösteriyor. Alıntıların ardından gelen anlam denemelerini bu inceleme için yazdım. Bunlar kaynak örneği veya eğitim verisi sayılmıyor.

Adresteki son sayı sıfırdan başlayan sözcük dizini. P21 metin birimi ayrı. Tabloda her yolun çözümleme kimliğinden sonra kök ve ek kayıtları var. A, fiilden adlaşma ve ayrılma yolunu, Z, olumsuz zarf-fiili gösteriyor.

## B27 · söylemeden · A → Z önerisi

`1.15.390/13` · P21 birimi 26 · Rica ve ön koşul

> Sayın Müdür Bey, bana en azından biraz hak verdiğinizi gösteren bir söz **söylemeden** gitmeyin lütfen!

**Karşı okuma**

“Bir söz söylemeden önce gitmeyin” diye açılabilir. Bu durumda söz söylemek gidişin zaman sınırını kurar. “Gitmeyin” tek başına her türlü ayrılışı da yasaklıyor olabilir.

**Anlam denemesi**

“O sözü söylemezseniz lütfen gitmeyin.”

“Bana en azından biraz hak verdiğinizi gösteren bir söz” öbeği “söylemek” fiilinin nesnesi. “Biraz” hak verme derecesini sınırlıyor. Konuşan, muhatabından bu sözü söyleyip öyle gitmesini istiyor. İsteğe uyulup gidilecekse önce söz söylenmeli. Sözün söylendiği veya kişinin gittiği bilinmiyor.

Olumsuz emir, sözü söylemeksizin ayrılmayı engellemeye yönelik. “Gitmek” burada bir ayrılma yeri olarak “söz söyleme”yi almıyor. “Önce” eklemek sırayı görünür kılar ama metinde bu sözcük yok. İstenen koşul zarf-fiil okumasını destekliyor.

B30’da aktarılan olay sırasında konuşma yok. B28 ve B29’da “söylemeden geçemeyeceğiz” ayrı bir kalıp. B05 de olumsuz emir içeriyor ama mevcut hedefi doğrudan ad kökünden başlıyor.

| Yol | Parçalar | Fiziksel tanık |
|---|---|---|
| Kayıtlı A | söyle + me + den | `b207a2b8f967e77ecc4d3f03` · `ZL:21768` + `flE0004` + `hlE0026` |
| Önerilen Z | söyle + meden | `f39eadacfbc2fee8b584a325` · `ZL:21768` + `flE0087` |

Kayıtlı P15 ve P21 çözümlemeleri

- `söyle+Verb+Pos^DB+Noun+Inf2+A3sg+Pnon+Abl`
- `["söyle","VERB",[["VN_MA","NOUN"],["CASE_ABL","-"]],"NOUN"]`

Önerilen P15 ve P21 çözümlemeleri

- `söyle+Verb+Pos^DB+Adverb+WithoutHavingDoneSo`
- `["söyle","VERB",[["CONV_MADAN","ADV"]],"ADV"]`

## R023 · bulunmadan · Taban açık

`3.273.2/2` · P21 birimi 4 · Aktarılan tezde ön koşul

> 367 oy **bulunmadan** seçim gündeme bile alınamaz " tezi yargı çevreleri ile hukukçulardan destek bulmadı.

**Karşı okuma**

“367 oy bulunmadan önce” bir sürenin sonunu belirtebilir. Oyların hazır olması ile birilerinin gerekli oyları bulması farklı çözümlemeleri destekler. Cümle sonundaki “bulmadı” da yanıltabilir.

**Anlam denemesi**

“Aktarılan görüşe göre gereken oy yoksa seçim gündeme alınamaz.”

“367 oy” tezde aranan oy sayısını veriyor. “Alınamaz” bu tezin içindeki yüklem. “Destek bulmadı” ise tezin nasıl karşılandığını anlatıyor. Oy koşulunun daha önce sağlanması gerekebilir. Oyların sağlandığı, seçimin yapıldığı veya tezin geçerli olduğu çıkarılamaz.

“367 oy mevcut değilse” okuması bulun fiiline, “367 oy sağlanmadıysa” okuması bul fiilinin edilgenine uyuyor. İkisi de koşul anlatabiliyor. Dört tam yol içinde tabanı ayıracak yeterli bağlam bulamadım. İşlev için koşul okumasını kaydettim, hedefi açık bıraktım.

R022’de “eylemde bulunmak” doğrudan bulun fiilini destekliyor. R023’te böyle bir bağ yok. R128’de ön koşul benzer olsa da taban sorunu bulunmuyor.

| Yol | Parçalar | Fiziksel tanık |
|---|---|---|
| Kayıtlı A | bulun + ma + dan | `454a48cb32ad9fc3345e0afb` · `ZL:3600` + `flE0003` + `hlE0025` |
| İncelenen Z | bulun + madan | `f3ea7dfaf260e68a3ac4e0d3` · `ZL:3600` + `flE0086` |
| Diğer taban | bul + un + madan | `bb6fcf3f7f4969d7a120e0c6` · `ZL:3597` + `ctE0018` + `flE0086` |
| Diğer taban | bul + un + ma + dan | `64a7beb1d1235f38538c8339` · `ZL:3597` + `ctE0018` + `flE0003` + `hlE0025` |

Kayıtlı P15 ve P21 çözümlemeleri

- `bulun+Verb+Pos^DB+Noun+Inf2+A3sg+Pnon+Abl`
- `["bulun","VERB",[["VN_MA","NOUN"],["CASE_ABL","-"]],"NOUN"]`

Aynı tabandaki zarf-fiil seçeneği açık kaldı

- `bulun+Verb+Pos^DB+Adverb+WithoutHavingDoneSo`
- `["bulun","VERB",[["CONV_MADAN","ADV"]],"ADV"]`

Diğer iki seçenek de P15 ve P21’de var. Dördü de yalnız inceleme dosyasında tutuldu.

- `bul+Verb^DB+Verb+Pass+Pos^DB+Adverb+WithoutHavingDoneSo`
- `["bul","VERB",[["VOICE_PASS","VERB"],["CONV_MADAN","ADV"]],"ADV"]`
- `bul+Verb^DB+Verb+Pass+Pos^DB+Noun+Inf2+A3sg+Pnon+Abl`
- `["bul","VERB",[["VOICE_PASS","VERB"],["VN_MA","NOUN"],["CASE_ABL","-"]],"NOUN"]`

## R128 · çözmeden · A → Z önerisi

`2.1.706/10` · P21 birimi 20 · Üç işlem için ön koşul

> İletişim kutusunu herhangi bir eylemde bulunmadan kapatabilirsiniz, ancak çakışmayı **çözmeden** listeden çıkamaz, listeyi yenileyemez veya hesaplanan bir sütunda değişiklik yapamazsınız.

**Karşı okuma**

“Çakışmayı çözmeden önce” işlemlerin yasak olduğu dönemi gösterebilir. İlk bölümdeki kapatma izni bütün işlemleri kapsıyor veya ikinci bölümdeki kısıtlama kapatmayı da engelliyor olabilir.

**Anlam denemesi**

“Çakışma çözülmezse bu üç işlemi yapamazsınız.”

“Ancak”tan sonra listeden çıkma, listeyi yenileme ve hesaplanan sütunda değişiklik yapma birlikte kısıtlanıyor. “Çakışmayı” çözme fiilinin nesnesi. Bu üç işlemden herhangi biri için önce çözüm gerekiyor. Çözümün tek başına yeterli olduğu veya zaten gerçekleştiği söylenmiyor. Kutuyu kapatma izni ayrı.

Sıra gerekli koşuldan doğuyor. Çakışma hiç çözülmese de kısıtlama anlamlı kalıyor. “Çözmeksizin” üç yüklemi de kapsıyor. Üç işlemin hiçbiri “çözme”yi ayrılma durumunda bir tümleç olarak istemiyor. Metinde açık bir “önce” de yok.

R022 aynı cümlenin ilk bölümünde işlem atlamaya izin veriyor. R129’da aynı yazılış eleştirilen davranışın parçası. B10’da ise “etkilenmez” bir olaydan etkilenme ilişkisi kuruyor. Olumsuz yüklem tek başına karar vermiyor.

| Yol | Parçalar | Fiziksel tanık |
|---|---|---|
| Kayıtlı A | çöz + me + den | `9586e0428ba8e5cb8a680356` · `ZL:4990` + `flE0004` + `hlE0026` |
| Önerilen Z | çöz + meden | `928fa466d9ef383f528aa475` · `ZL:4990` + `flE0087` |

Kayıtlı P15 ve P21 çözümlemeleri

- `çöz+Verb+Pos^DB+Noun+Inf2+A3sg+Pnon+Abl`
- `["çöz","VERB",[["VN_MA","NOUN"],["CASE_ABL","-"]],"NOUN"]`

Önerilen P15 ve P21 çözümlemeleri

- `çöz+Verb+Pos^DB+Adverb+WithoutHavingDoneSo`
- `["çöz","VERB",[["CONV_MADAN","ADV"]],"ADV"]`

## R068 · harcamadan · A → Z önerisi

`3.184.5/9` · P21 birimi 18 · Para miktarına sınır

> Kış bakımı için gerekli kontrollerin bir çoğunu fazla para **harcamadan** siz de yapabilirsiniz.

**Karşı okuma**

Kontroller tümüyle ücretsiz yapılabilir veya masraf çıkmadan önce tamamlanabilir. “Fazla” sözü harcamanın tümünü dışlıyor olabilir.

**Anlam denemesi**

“Kontrollerin çoğunu az para harcayarak da yapabilirsiniz.”

“Fazla” para miktarını sınırlıyor. Kontrollerin çoğunu yapabilmek için yüksek bir harcama gerekmiyor. Az para harcamak da hiç para harcamamak da cümleyle bağdaşır. Gerçek bir ödeme veya ilerideki bir masraf bildirilmemiş.

“Fazla para harcamaksızın” kontrolün nasıl yapılabileceğini koruyor. Yüklem bir harcama olayından ayrılma istemiyor. İşi bir harcama tarihinden önce tamamlama zorunluluğu da yok.

R091’de “hiç yağ” bu adımda yağ eklemeyi tümüyle dışlıyor. R068’de sınır yüksek harcamaya ilişkin. R069 aynı belgedeki yakın anlatım.

| Yol | Parçalar | Fiziksel tanık |
|---|---|---|
| Kayıtlı A | harca + ma + dan | `5a7a8810d21788f6d30de974` · `ZL:9513` + `flE0003` + `hlE0025` |
| Önerilen Z | harca + madan | `50b30af8e06bfb7baf231db8` · `ZL:9513` + `flE0086` |

Kayıtlı P15 ve P21 çözümlemeleri

- `harca+Verb+Pos^DB+Noun+Inf2+A3sg+Pnon+Abl`
- `["harca","VERB",[["VN_MA","NOUN"],["CASE_ABL","-"]],"NOUN"]`

Önerilen P15 ve P21 çözümlemeleri

- `harca+Verb+Pos^DB+Adverb+WithoutHavingDoneSo`
- `["harca","VERB",[["CONV_MADAN","ADV"]],"ADV"]`

## R069 · harcamadan · A → Z önerisi

`3.184.10/8` · P21 birimi 16 · Para miktarına sınır

> Ancak, bu kontrollerin bir çoğunu fazla para **harcamadan** kolayca siz de yapabilirsiniz.

**Karşı okuma**

“Kolayca” sözü önceki kullanımın anlamını değiştirebilir. İkinci cümle aynı metindeki ilk önerinin yeniden söylenişi de olabilir.

**Anlam denemesi**

“Bu kontrollerin çoğunu düşük masrafla kolayca yapabilirsiniz.”

Yapılabilecek iş, sözü edilen kontrollerin çoğunu yerine getirmek. “Kolayca” kontrollerin yapılmasını niteliyor. “Fazla” ise harcanacak paranın miktarına bağlanıyor. Kolaylık ücretsiz olmayı gerektirmiyor. Bir ödeme yapılacağı veya bir işlem sırası belirtilmiyor.

Bir miktar ödemeye izin veren “fazla para harcamaksızın” yorumu cümleye uyuyor. “Kolayca”yı kaldırınca maliyet sınırı kalıyor. Harcama burada kaynak veya zaman sınırı olarak kullanılmıyor.

R068 ile hedefi içeren altı sözcük ve cümle sonu ortak. İki ayrı konuma öneri yazdım. Belge içindeki tekrarı tek karşılaştırma grubu olarak tuttum.

| Yol | Parçalar | Fiziksel tanık |
|---|---|---|
| Kayıtlı A | harca + ma + dan | `5a7a8810d21788f6d30de974` · `ZL:9513` + `flE0003` + `hlE0025` |
| Önerilen Z | harca + madan | `50b30af8e06bfb7baf231db8` · `ZL:9513` + `flE0086` |

Kayıtlı P15 ve P21 çözümlemeleri

- `harca+Verb+Pos^DB+Noun+Inf2+A3sg+Pnon+Abl`
- `["harca","VERB",[["VN_MA","NOUN"],["CASE_ABL","-"]],"NOUN"]`

Önerilen P15 ve P21 çözümlemeleri

- `harca+Verb+Pos^DB+Adverb+WithoutHavingDoneSo`
- `["harca","VERB",[["CONV_MADAN","ADV"]],"ADV"]`

## R110 · uzatmadan · A → Z önerisi

`3.46.15/2` · P21 birimi 4 · Eylemin derecesine sınır

> Lafı fazla **uzatmadan** bu yazıyı sizinle paylaşmak istiyorum …

**Karşı okuma**

“Lafı uzatmadan” kalıp halinde “hemen” anlamı verebilir. Bu durumda “fazla” yalnızca vurgu olabilir. Paylaşmadan önce konuşma tümüyle kesiliyor da olabilir.

**Anlam denemesi**

“Sözü kısa tutup yazıyı paylaşmak istiyorum.”

“Lafı” nesne. “Fazla” uzatma eyleminin derecesine bağlanıyor. Konuşan, sözü gereğinden çok uzatmaksızın yazıyı paylaşmak istediğini bildiriyor. Kısa bir giriş mümkün. Metin sessiz kalmayı gerektirmiyor. İstek dile getiriliyor, paylaşmanın tamamlandığı söylenmiyor.

Asıl konuya geçiş kalıbı olarak da okunabiliyor. “Fazla” çıkarıldığında uzatmanın hangi ölçüde sınırlandığı daha az açık. Sözün uzunluğunu sınırlama işlevi zarf-fiili destekliyor. Kayıtlı uza kökü ve ettirgenlik eki korunuyor.

R109’da “uzatmadan önce” açıkça sıra bildiriyor. R068 ve R069’da sınır para miktarıyla ilgili. R110’da bu sınır eylemin derecesine uygulanıyor.

| Yol | Parçalar | Fiziksel tanık |
|---|---|---|
| Kayıtlı A | uza + t + ma + dan | `89b9f0075a17d31f8ae6f2d1` · `ZL:24887` + `ctE0025` + `flE0003` + `hlE0025` |
| Önerilen Z | uza + t + madan | `2bed805fc8614d6a38c22eee` · `ZL:24887` + `ctE0025` + `flE0086` |
| Diğer taban | uzat + madan | `cad264bebc6468970e55e08c` · `ZL:27713` + `flE0086` |
| Diğer taban | uzat + ma + dan | `8ba3b8620a1933e7e81fbee6` · `ZL:27713` + `flE0003` + `hlE0025` |

Kayıtlı P15 ve P21 çözümlemeleri

- `uza+Verb^DB+Verb+Caus+Pos^DB+Noun+Inf2+A3sg+Pnon+Abl`
- `["uza","VERB",[["VOICE_CAUS","VERB"],["VN_MA","NOUN"],["CASE_ABL","-"]],"NOUN"]`

Önerilen P15 ve P21 çözümlemeleri

- `uza+Verb^DB+Verb+Caus+Pos^DB+Adverb+WithoutHavingDoneSo`
- `["uza","VERB",[["VOICE_CAUS","VERB"],["CONV_MADAN","ADV"]],"ADV"]`

P21’de ayrıca doğrudan “uzat” kökünden başlayan iki yol var. P15’in bu konumdaki aday listesinde ikisi de yok. Öneride `uza + VOICE_CAUS` korunuyor.

- `["uzat","VERB",[["CONV_MADAN","ADV"]],"ADV"]`
- `["uzat","VERB",[["VN_MA","NOUN"],["CASE_ABL","-"]],"NOUN"]`

## R068 ile R069 arasındaki örtüşme

İki cümle 3.184 belgesinin 5. ve 10. cümleleri. Aşağıdaki parçalar arşivdeki yazımı koruyor.

| Konum | Başlangıç | Ortak altı sözcük | Araya giren sözcük | Ortak son |
|---|---|---|---|---|
| R068 | Kış bakımı için gerekli | kontrollerin bir çoğunu fazla para harcamadan | — | siz de yapabilirsiniz. |
| R069 | Ancak, bu | kontrollerin bir çoğunu fazla para harcamadan | kolayca | siz de yapabilirsiniz. |

Bağlam imzaları farklı. Hedefi içeren altı sözcük ve son üç sözcük aynı. İki konum ayrı tutuldu ve tek bir yakın tekrar grubu olarak işaretlendi.

## Yalnız karşılaştırma için kullanılan konumlar

| Konum | Adres | İşlevi |
|---|---|---|
| B30 | `3.277.17/19` | Olay sırasında konuşmama |
| B28 | `3.162.15/29` | Söylemeden geçememe kalıbı |
| B29 | `3.162.27/43` | B28 ile aynı belgedeki kalıp |
| B05 | `3.319.54/1` | Ön koşul ve farklı kök |
| R022 | `2.1.706/5` | Kapatma izni ve bulun fiili |
| R091 | `3.196.87/16` | Hiç yağ eklememe |
| R109 | `1.11.225/12` | Önce ile açık sıra |
| R129 | `3.245.8/7` | Eleştirilen davranışta atlanan eylem |
| B10 | `2.1.3409/5` | Olumsuz yüklemle ad işlevi |
