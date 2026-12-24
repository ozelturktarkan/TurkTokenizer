# P277 · Son üç konumun inceleme kartları

[Sonuç](SONUC.md) · Karşı okumalar (yerel kayıt) · TRAIN bağlamı (yerel kayıt) · İnceleme verisi (yerel kayıt) · Kök önerisi (yerel kayıt)

Önceki etiketler ve ilk yorumlar biliniyordu. Ek bağlama bakmadan önce karşı okuma ve kararı değiştirebilecek kanıtı kaydettim. Anlam denemeleri ajan yorumudur. Aday sırası her konumun kendi eğitim aralığından geliyor. N doğrudan ad kökünden ayrılmayı, A fiilden adlaşma ile ayrılmayı, Z olumsuz zarf-fiili gösteriyor.

Adresin son sayısı kaynakta sıfırdan başlayan sözcük dizini. Aralığın sağ ucu dışarıda. Fiziksel kayıtlarda önce çözümleme kimliği, ardından kök ve ek kayıtları var.

## B05 · görüşmeden · Ön koşul ve ayrı kök önerisi

`3.319.54/1` · kaynak satırı 494421 · P21 bağlam dizini 1 · metin birimi 2

> Rehberinizle **görüşmeden** tesisten ayrılmayın.

**Karşı okuma**

“Rehberinizle görüşmeden” ifadesi önceden bilinen bir buluşmayı adlandırıyor olabilir. Adlaşma ve örtük “önce” ile bir zaman sırası kurulabilir. “Ayrılmayın” doğrudan ayrılma durumunda bir tümleç de alıyor.

**Anlam denemesi**

Rehberinizle konuşmadıysanız tesisten ayrılmayın.

“Tesisten” ayrılınan yeri bildiriyor. “Rehberinizle” ise görüşmenin diğer tarafını gösteriyor. Olumsuz emir, rehberle görüşme gerçekleşmeden ayrılmayı yasaklıyor. Görüşmenin yapıldığını veya tesisten ayrılındığını söylemiyor.

**Bağlam ne ekliyor?**

3.319.53’te “öncelikle tur rehberinizle görüşerek nedeninizi açıklayın” deniyor. Aynı muhataba aynı eylem öneriliyor. Bu cümle P265’te de görülmüştü. Burada ek olarak “görüşerek” için kaynak adayını kontrol ettim. P15’in tek adayı “görüş” fiiliyle başlıyor. B05’in kendi P15 ve P21 listelerinde de bu kökten gelen zarf-fiil mevcut.

Yönerge, görüşmeye önce yapılacak bir iş olarak da yer veriyor. “Görüşmeden önce” okuması mümkün. Ancak belirli bir toplantıyı işaret eden bir söz yok. Önceki cümlenin etiketi bu konumun doğruluğunu tek başına kanıtlamaz.

**Yol kararı**

Kayıtlı “görüşme + den” çözümlemesi doğrudan ad kökünden başlıyor. Aynı ad kökünde bir zarf-fiil yolu yok. P21’deki iki zarf-fiil adayından yalnız “görüş + meden” bu konumun P15 listesinde de var. “Gör + üş + meden” işteşlik içeriyor ve farklı bir kökten başlıyor. Öneri, kök ve tür değişikliği olarak ayrı tutuldu.

B01’de “bu görüşmeden hemen sonra” belirli bir olaya gönderme yapıyor. B04’te “görüşmeden nasıl bir sonuç” bir görüşmenin sonucuna da, görüşme yapılmamasına da bağlanabilir. B27’de “bir söz söylemeden gitmeyin” aynı ön koşul ilişkisini destekliyor. B27’nin fiil kökü zaten kayıtlıydı.

**Kararı değiştirebilecek kanıt**

Belirli bir toplantıyı gösteren bir tamlama veya ayrılınan etkinliğin görüşme olduğunu gösteren bir bağ, ad okumasını güçlendirirdi. Kök değişikliği ayrıca incelenmeden eğitim hedefi olarak kullanılmamalı.

Eğitim örneği `196671` · aralık `[886605, 886610)` · `EXACT_WORD`

| Dizin | Yol | Parçalar | P15’te var mı? | Durum |
|---:|---|---|---|---|
| 886605 | Z | gör + üş + meden | Hayır | İncelendi |
| 886606 | A | gör + üş + me + den | Hayır | İncelendi |
| 886607 | Z | görüş + meden | Evet | Kök önerisi |
| 886608 | A | görüş + me + den | Evet | İncelendi |
| 886609 | N | görüşme + den | Evet | Kayıtlı |

**Tam anahtarlar ve parçalar**

- `886605` · `["gör","VERB",[["VOICE_RECIP","VERB"],["CONV_MADAN","ADV"]],"ADV"]`
  - P15 · Bu konumun kaynak adayları arasında yok.
  - `5a512574db1e8452217449e7` · `ZL:8889` + `ctE0004` + `flE0087`
- `886606` · `["gör","VERB",[["VOICE_RECIP","VERB"],["VN_MA","NOUN"],["CASE_ABL","-"]],"NOUN"]`
  - P15 · Bu konumun kaynak adayları arasında yok.
  - `e7bec7ba5902b2e010940ff2` · `ZL:8889` + `ctE0004` + `flE0004` + `hlE0026`
- `886607` · `["görüş","VERB",[["CONV_MADAN","ADV"]],"ADV"]`
  - P15 · `görüş+Verb+Pos^DB+Adverb+WithoutHavingDoneSo`
  - `1fbaf6295875cc07ea91e9b6` · `ZL:8910` + `flE0087`
- `886608` · `["görüş","VERB",[["VN_MA","NOUN"],["CASE_ABL","-"]],"NOUN"]`
  - P15 · `görüş+Verb+Pos^DB+Noun+Inf2+A3sg+Pnon+Abl`
  - `31287af0992d501c1f4ac57a` · `ZL:8910` + `flE0004` + `hlE0026`
- `886609` · `["görüşme","NOUN",[["CASE_ABL","-"]],"NOUN"]`
  - P15 · `görüşme+Noun+A3sg+Pnon+Abl`
  - `9a8f57fb2b96592ae93f34fd` · `ZL:8909` + `hlE0026`

## B06 · uygulamadan · “Komut” özne mi, nesne mi?

`2.1.2783/7` · kaynak satırı 153907 · P21 bağlam dizini 7 · metin birimi 14

> Görüntülenen bir kısayol menüsü varsa, komut **uygulamadan** menüyü kapatır.

**Karşı okuma**

“Komut” özne ise menü bir komutla kapatılıyor ve “uygulamadan” yazılımı gösterebilir. Belirtisiz nesne ise menü bir komut yürütülmeksizin kapanıyor.

**Anlam denemesi**

Daha güçlü okumada menü, bir komut yürütülmeksizin kapanıyor.

“Komut uygulamak” doğal bir fiil öbeği. “Komut” belirtisiz nesne, “menüyü” ise “kapatır”ın belirtili nesnesi olabilir. Öte yandan “komut” yalın biçimde olduğu için özne de olabilir. “Uygulamadan” o zaman yazılıma bağlanabilir. Kaynaktaki yalın durum etiketi tek başına bu iki görevi ayırmıyor.

**Bağlam ne ekliyor?**

2.1.2784’te düzenleme modunun iptalinden söz ediliyor. 2.1.3335 düzenleme modunun Esc ile iptalini, 2.1.4417 ise kısayol menülerinden komut yürütmeyi anlatıyor. Bu iki örnek de komutu nesne olarak okuma yorumuyla uyumlu. Ancak uzak cümlelerdeki tuş veya işlevin B06’nın öznesi olduğunu gösteren doğrudan bir bağlantı yok.

2.1.2782 başka bir seçeneği tıklamayı anlatıyor. 2.1.2785’te konu mutlak değere geçiyor. Birbirini izleyen satırların aynı başlığa veya özneye bağlı olduğunu varsaymadım.

**Yol kararı**

P15’te “uygulama” adından başlayan bir aday da var. P21’de yalnız “uygula” fiilinin iki yolu bulunuyor. Yazılım adı seçeneğinin P21’de eksik olması, burada doğru yolun zarf-fiil olduğunu göstermez. P268’deki açık karar korundu.

B07’de “uygulamadan … üretmesini ister” yazılımdan bir iş istendiğini gösteriyor. B23 ve R080’de kaydetme ve kapatma işlemlerinden hangisinin atlandığı değişiyor. Bu örnekler komut atlama yorumunu mümkün kılıyor fakat menüyü kapatan özneyi belirlemiyor.

**Kararı değiştirebilecek kanıt**

B06’ya doğrudan bağlı bir tuş başlığı veya aynı işlemi öznesiyle anlatan bir yönerge fiil okumasını güçlendirir. Komutu özne yapan ve kaynak yazılımı açıkça belirten bir anlatım ise ad adayını yeniden incelemeyi gerektirir.

Eğitim örneği `72136` · aralık `[324398, 324400)` · `EXACT_WORD`

| Dizin | Yol | Parçalar | P15’te var mı? | Durum |
|---:|---|---|---|---|
| 324398 | Z | uygula + madan | Evet | İncelendi |
| 324399 | A | uygula + ma + dan | Evet | Kayıtlı |

**Tam anahtarlar ve parçalar**

- `324398` · `["uygula","VERB",[["CONV_MADAN","ADV"]],"ADV"]`
  - P15 · `uygula+Verb+Pos^DB+Adverb+WithoutHavingDoneSo`
  - `553b6b8e9a86c484a311deb5` · `ZL:24856` + `flE0086`
- `324399` · `["uygula","VERB",[["VN_MA","NOUN"],["CASE_ABL","-"]],"NOUN"]`
  - P15 · `uygula+Verb+Pos^DB+Noun+Inf2+A3sg+Pnon+Abl`
  - `783eaf5e897218398955520e` · `ZL:24856` + `flE0003` + `hlE0025`

Yalnız P15 adaylarında bulunan doğrudan ad çözümlemesi `uygulama+Noun+A3sg+Pnon+Abl`. P21’e yeni aday eklenmedi.

## R023 · bulunmadan · Ön koşul belirgin, fiil tabanı belirsiz

`3.273.2/2` · kaynak satırı 455332 · P21 bağlam dizini 2 · metin birimi 4

> “… 367 oy **bulunmadan** seçim gündeme bile alınamaz” tezi yargı çevreleri ile hukukçulardan destek bulmadı.

**Karşı okuma**

“367 oy” hazır bulunan bir sayıyı da, birilerinin sağlaması gereken oyları da anlatabilir. “Bulunmadan önce” okuması koşul ile zaman sırasını birbirine yaklaştırır.

**Anlam denemesi**

Aktarılan teze göre gereken oy koşulu sağlanmazsa seçim gündeme alınamaz.

Alıntı 3.273.1’de başlıyor. 3.273.2’de “alınamaz” tezin içindeki kısıtlamayı, “destek bulmadı” ise tepkileri anlatıyor. 3.273.3 sayının gerekli görüldüğünü yeniden aktarıyor. Bu anlatım ön koşulu destekliyor. Koşulun gerçekleştiği sonucunu vermiyor.

**Bağlam ne ekliyor?**

3.273.3’teki yeterlilik vurgusu, söz konusu sayıda oyun mevcut olması yorumuna uyuyor. 3.273.15–17’de “oy gerekir”, “Bulunamazsa” ve “oy aranır” ifadeleri geçiyor. P15, “Bulunamazsa” için “bulun” kökünü işaretlemiş. Aynı listede “bul” fiilinin edilgeni de var.

3.273.5 ve 3.273.14’te başka bir görüş aktarılıyor. Sonraki bölümdeki oylama bağlamını alıntıdaki gündeme alma koşuluyla özdeşleştirmedim. Oy sayısı ile katılımcı sayısı da birbirinin yerine konmadı. İnceleme yalnız metindeki anlatımla sınırlı.

**Yol kararı**

“Oy mevcut değilse” doğrudan “bulun” fiiline, “oy sağlanmadıysa” ise “bul + un” edilgen yoluna uyuyor. Dört adayın tümü P15 ve P21’de bulunuyor. Kayıtlı tabanı korumak mümkün olsa da iki yorum farklı olaylara işaret ediyor. Kaynağın aynı tercihi başka bir yerde tekrarlaması bağımsız bir doğrulama sağlamıyor. P269’daki açık karar korundu.

R022’de “eylemde bulunmak” doğrudan fiili destekliyor. R128’de “çözmeden … çıkamaz” bir ön koşul bildiriyor. İkisi de R023’te oyların hazır olmasıyla birilerinin oy sağlaması arasındaki ayrımı çözmüyor.

**Kararı değiştirebilecek kanıt**

Aynı tezi yeniden anlatırken oyların mevcut olduğunu açıkça belirten bir ifade veya oyları kimin sağladığını söyleyen bir cümle iki taban arasında karar vermeye yardım eder.

Eğitim örneği `182324` · aralık `[825650, 825654)` · `EXACT_WORD`

| Dizin | Yol | Parçalar | P15’te var mı? | Durum |
|---:|---|---|---|---|
| 825650 | Z | bul + un + madan | Evet | İncelendi |
| 825651 | A | bul + un + ma + dan | Evet | İncelendi |
| 825652 | Z | bulun + madan | Evet | İncelendi |
| 825653 | A | bulun + ma + dan | Evet | Kayıtlı |

**Tam anahtarlar ve parçalar**

- `825650` · `["bul","VERB",[["VOICE_PASS","VERB"],["CONV_MADAN","ADV"]],"ADV"]`
  - P15 · `bul+Verb^DB+Verb+Pass+Pos^DB+Adverb+WithoutHavingDoneSo`
  - `bb6fcf3f7f4969d7a120e0c6` · `ZL:3597` + `ctE0018` + `flE0086`
- `825651` · `["bul","VERB",[["VOICE_PASS","VERB"],["VN_MA","NOUN"],["CASE_ABL","-"]],"NOUN"]`
  - P15 · `bul+Verb^DB+Verb+Pass+Pos^DB+Noun+Inf2+A3sg+Pnon+Abl`
  - `64a7beb1d1235f38538c8339` · `ZL:3597` + `ctE0018` + `flE0003` + `hlE0025`
- `825652` · `["bulun","VERB",[["CONV_MADAN","ADV"]],"ADV"]`
  - P15 · `bulun+Verb+Pos^DB+Adverb+WithoutHavingDoneSo`
  - `f3ea7dfaf260e68a3ac4e0d3` · `ZL:3600` + `flE0086`
- `825653` · `["bulun","VERB",[["VN_MA","NOUN"],["CASE_ABL","-"]],"NOUN"]`
  - P15 · `bulun+Verb+Pos^DB+Noun+Inf2+A3sg+Pnon+Abl`
  - `454a48cb32ad9fc3345e0afb` · `ZL:3600` + `flE0003` + `hlE0025`

## Karşılaştırmada kullanılan sekiz konum

R022 ve R128 aynı cümlede iki farklı sözcük. Aşağıdaki konumlardan hiçbiri P277 için yeni öneri sayılmadı.

| Kayıt | Kaynak adresi | Bağlamdan kesit | Önceki değerlendirme |
|---|---|---|---|
| B01 | `3.52.88/1` | Bu **görüşmeden** hemen sonra Ahmet Yıldırım, … | P267 · Ad işlevi |
| B04 | `3.255.29/8` | … Cumhurbaşkanı Sezer, Talabani ile **görüşmeden** nasıl bir sonuç almayı düşünüyorsunuz … | P267 · İki okuma açık |
| B27 | `1.15.390/13` | … hak verdiğinizi gösteren bir söz **söylemeden** gitmeyin lütfen! | P269 · Ön koşul |
| B07 | `2.1.6577/19` | … erişim denetimi istediğinde Yetkilendirme Yöneticisi **uygulamadan** başarılı ve başarısız denetimleri üretmesini … | P267 · Doğrudan ad yolu eksik |
| B23 | `2.1.1921/2` | Yaptığınız değişiklikleri **kaydetmeden** iletişim kutusunu kapatmak için tıklatın … | P267 · Kaydetmeyi atlama |
| R080 | `2.1.1922/2` | İletişim kutusunu **kapatmadan** yaptığınız tüm değişiklikleri kaydetmek için … | P267 · Kapatmayı atlama |
| R022 | `2.1.706/5` | İletişim kutusunu herhangi bir eylemde **bulunmadan** kapatabilirsiniz, ancak çakışmayı çözmeden … | P268 · Eylemde bulunmak |
| R128 | `2.1.706/10` | … bulunmadan kapatabilirsiniz, ancak çakışmayı **çözmeden** listeden çıkamaz, listeyi yenileyemez … | P269 · Çözüm ön koşulu |

Kartlardaki adaylar, P267 aday arşivi (yerel kayıt) ve P265–P266 konum kayıtlarına dayanıyor. Bağlam dosyası (yerel kayıt) üç hedef dahil 16 TRAIN cümlesini, kaynak kayıt numaralarını ve ilgili sözcüklerin kaynak etiketlerini saklıyor. Önceki ve sonraki cümleler inceleme için kullanıldı. Bunların modele girdi olarak verildiği varsayılmadı.
