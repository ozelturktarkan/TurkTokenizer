# P314 · Kapanma Olayı İzleyicisi ve Olay İzleyicisi

[İnceleme](SONUC.md) · [Sonuç](SONUC.md) · [Kartlar](desenler.json) · [Kaynaklar](KAYNAKLAR.md) · [Sayım](summary.json)

D300’deki 15 uzun ve iki kısa ad ana incelemeyi oluşturuyor. Aynı adres başka kartlarda da görünebilir. Köşeli ayraçlar incelenen sözcüğü gösteriyor. Adresten sonraki sözcük indisi sıfırdan başlıyor. Öneriler uygulanmamış ajan taslağıdır.

## D300 · Kapanma Olayı İzleyicisi ve Olay İzleyicisi

[İnceleme](SONUC.md) · 17 konum

**Adın başı ve sonundaki ekler birlikte nasıl değişiyor?**

15 uzun adda yedi yalın, dört ilgi, üç yönelme ve bir belirtme var. İki kısa adın biri belirtme almış, diğerinin ardından hakkında geliyor. Son sözcükte izle + yici + si korunuyor.

17 konum tek belgedeki 16 farklı metne ait. 2.1.5531 ve 2.1.5537 aynı cümle. İki adresi koruduk, metni bir kez saydık. Araç adlarının aynı programa gönderme yaptığı kesinleşmedi.

Önce bütün adı belirle. İç tamlamanın iyeliğini, adın dış hâlini ve cümledeki işini ayrı kaydet.

| Son sözcük | Uzun ad | Kısa ad | Dış hâl | Hedef anahtarı |
|---|---|---|---|---|
| İzleyicisi | 7 | 1 | Yalın | izle/VERB + V_AGENT + POSS_3_SING → NOUN |
| İzleyicisi'nin | 4 | 0 | İlgi | izle/VERB + V_AGENT + POSS_3_SING + CASE_GEN → NOUN |
| İzleyicisi'ne | 3 | 0 | Yönelme | izle/VERB + V_AGENT + POSS_3_SING + CASE_DAT → NOUN |
| İzleyicisi'ni | 1 | 1 | Belirtme | izle/VERB + V_AGENT + POSS_3_SING + CASE_ACC → NOUN |

P8 seçimleri (yerel kayıt) · Kararlar ve ad sınırları (yerel kayıt) · P299 ve P313 karşılaştırmaları (yerel kayıt)

Her örnekteki kaynak yorumu, etiketin izin verdiği ayrımı gösteriyor. Aday anahtarları ayrıca karşılaştırıldı. Bu incelemede model seçimi ölçülmedi.

## D301 · Kapanma Olayı içindeki -ı

[İnceleme](SONUC.md) · 52 konum

**Uzun addaki Olayı, kısa addaki Olay ile neden aynı biçimde değil?**

15 uzun adın hepsinde “Kapanma” eylem adı ve “Olayı” içteki tamlamanın iyelikli başı. “İzleyicisi” dış tamlamanın başı. İki kısa adda “Olay” iyeliksiz, “İzleyicisi” yine -si taşıyor.

P299’un Kapanma Olayı içeren 16 konumundan biri P313’teki “Görüntüleyicisi” örneği. Bu karşılaştırma 17 hedefin dışında tutuldu. “Olayı” üzerindeki -ı burada nesne belirtmiyor.

Kapanma sözcüğünü kaldırınca Olayı biçiminin de değiştiğine dikkat et. Kısa adı yalnız bir sözcük eksilterek türetme.

| Örnek | Kaynak etiketi | P21’de eşleşen yol | Kimlikler |
|---|---|---|---|
| Kapanma · 2.1.2441/6 | kapa+Verb^DB+Verb+Pass+Pos^DB+Noun+Inf2+A3sg+Pnon+Nom | Kapa + n + ma | [15021, 223013, 223150] |
| Olayı · 2.1.2441/7 | olay+Noun+A3sg+P3sg+Nom | Olay + ı | [38586, 224054] |
| İzleyicisi · 2.1.2441/8 | izle+Verb+Pos^DB+Noun+Agt+A3sg+P3sg+Nom | İzle + yici + si | [12715, 224312, 224066] |
| Olay · 2.1.5546/0 | olay+Noun+A3sg+Pnon+Nom | Olay | [38586] |
| İzleyicisi · 2.1.5546/1 | izle+Verb+Pos^DB+Noun+Agt+A3sg+P3sg+Nom | İzle + yici + si | [12715, 224312, 224066] |

“Kapanma” için kaynakta olumsuz emir seçeneği de var. “Kapanma Olayı”nın başında eylem adı olarak yer alıyor. P15 etiketi kapa- fiilinden edilgenlik ve eylem adı ekleriyle çözümleme yapıyor. Burada ayrı bir çatı düzeltmesi önermedik.

## D302 · Yalın uzun ad · yedi özne

[İnceleme](SONUC.md) · 66 konum

**Yalın araç adı hangi yargının öznesi?**

Beş konumda etkinleştirme ile ilgili edilgen bir yapıya bağlanıyor. Diğer ikisinde araç neden kaydediyor veya kayıt defteri değerini sıfırlayamıyor. 2.1.5522’de “Olay Günlüğü hizmetini” kullanarak kaydı yapan araç açıkça görülüyor.

Etkinleştirildiğinde ile kurulan üç zaman öbeğinde sonraki yargının öznesi değişebiliyor. Aynı cümlede insanlardan söz edilmesi araç adının özne görevini ortadan kaldırmıyor.

Eylemleri ayrı ayrı incele. Özellikle özne ile yüklem arasına giren zaman öbeğinin kendi öznesini ayır.

### 2.1.2441/8 · Değeri sıfırlayamayan araç

> Uzak kayıt defteri erişimi olmadan , Kapanma Olayı [İzleyicisi] siz bir neden girdikten sonra bu kayıt defteri anahtarı değerini uzaktan sıfırlayamaz .

“Siz bir neden girdikten sonra” zaman öbeğinde özne “siz”. Ana cümledeki “sıfırlayamaz”ın öznesi İzleyicisi, nesnesi “kayıt defteri anahtarı değerini”.

Kaynak yorumu · İzle + yici + si  
Bağlantı · sıfırlayamaz · 2.1.2441/20  
P21 hedefi · izle/VERB + V_AGENT + POSS_3_SING → NOUN  
Kayıtlı eşleşme · [12715, 224312, 224066]

### 2.1.5511/2 · İlk koşulun öznesi

> Kapanma Olayı [İzleyicisi] etkinleştirilmişse ve bilgisayar kullanıcı bir neden girmeden yeniden başlamış veya kapanmışsa , yeniden başlamanın ardından ilk oturum açan yerel Users grubu üyesinden olay için bir neden girmesi istenir .

Etkinleştirilmiş olan araç. Bilgisayarın yeniden başlaması ve kullanıcıdan neden istenmesi ayrı yargılar. Uzun adın sonunda dış hâl eki yok.

Kaynak yorumu · İzle + yici + si  
Bağlantı · etkinleştirilmişse · 2.1.5511/3  
P21 hedefi · izle/VERB + V_AGENT + POSS_3_SING → NOUN  
Kayıtlı eşleşme · [12715, 224312, 224066]

### 2.1.5522/2 · Kapanma nedenini kaydeden araç

> Kapanma Olayı [İzleyicisi] her kapatma veya yeniden başlatmanın nedenini Olay Günlüğü hizmetini kullanarak kaydeder .

Uzun ad, cümlenin sonundaki “kaydeder”in öznesi. Kaydedilen şey kapanma veya yeniden başlatma nedeni. “Olay Günlüğü hizmetini” ise “kullanarak”ın nesnesi.

Kaynak yorumu · İzle + yici + si  
Bağlantı · kaydeder · 2.1.5522/13  
P21 hedefi · izle/VERB + V_AGENT + POSS_3_SING → NOUN  
Kayıtlı eşleşme · [12715, 224312, 224066]

### 2.1.5531/2 · Etkinleştirme zamanı

> Kapanma Olayı [İzleyicisi] etkinleştirildiğinde kullanıcılar bir neden belirtmedikçe bilgisayarı kapatamaz veya yeniden başlatamaz .

“İzleyicisi” edilgen zaman öbeğinin öznesi. Kullanıcılar sonraki yargının öznesi. Bulunma eki zaman bildiren “etkinleştirildiğinde” üzerinde.

Kaynak yorumu · İzle + yici + si  
Bağlantı · etkinleştirildiğinde · 2.1.5531/3  
P21 hedefi · izle/VERB + V_AGENT + POSS_3_SING → NOUN  
Kayıtlı eşleşme · [12715, 224312, 224066]

### 2.1.5534/2 · Koşul gerçekleşince istenen açıklama

> Kapanma Olayı [İzleyicisi] etkinleştirildiğinde , bilgisayarı yeniden başlattığınızda veya kapattığınızda bir neden belirtmeniz istenir .

Etkinleştirilen araç. Yeniden başlatma veya kapatma sırasında neden belirtmesi istenen ise okuyucu. “Belirtmeniz” üzerindeki kişi eki ayrı yargıya ait.

Kaynak yorumu · İzle + yici + si  
Bağlantı · etkinleştirildiğinde · 2.1.5534/3  
P21 hedefi · izle/VERB + V_AGENT + POSS_3_SING → NOUN  
Kayıtlı eşleşme · [12715, 224312, 224066]

### 2.1.5537/2 · Tekrarlanan zaman öbeği

> Kapanma Olayı [İzleyicisi] etkinleştirildiğinde kullanıcılar bir neden belirtmedikçe bilgisayarı kapatamaz veya yeniden başlatamaz .

2.1.5531 ile aynı cümle. Zaman öbeğinin öznesi araç, sonraki yargıda kullanıcılar özne. İkinci adres korunuyor, metin sayısında bir kez yer alıyor.

Kaynak yorumu · İzle + yici + si  
Bağlantı · etkinleştirildiğinde · 2.1.5537/3  
P21 hedefi · izle/VERB + V_AGENT + POSS_3_SING → NOUN  
Kayıtlı eşleşme · [12715, 224312, 224066]

### 2.1.5539/10 · Etkinleştirilebilen araç

> Yerel bilgisayarın Grup İlkesi ayarları düzenlenerek bu bilgisayarda Kapanma Olayı [İzleyicisi] etkinleştirilebilir .

Grup İlkesi ayarlarının düzenlenmesi yöntemi, “bu bilgisayarda” yeri bildiriyor. Yalın araç adı edilgen yüklemin öznesi.

Kaynak yorumu · İzle + yici + si  
Bağlantı · etkinleştirilebilir · 2.1.5539/11  
P21 hedefi · izle/VERB + V_AGENT + POSS_3_SING → NOUN  
Kayıtlı eşleşme · [12715, 224312, 224066]

## D303 · İzleyicisi’nin · dört ilgi bağı

[İnceleme](SONUC.md) · 42 konum

**En yakın iyelikli sözcük her zaman doğru bağlantı mı?**

İki araç adı “kaydetmesi”ne, biri “etkinleştirildiği”ne, biri “uyaracağını”ya bağlı. 2.1.2440/6 örneğinde “uyaracağını” araç adından 13 sözcük ileride. Aradaki “girmesi için” uyarının amacını anlatıyor.

Uyarılan kullanıcı bilgiyi giriyor. “Kaydetmesi” örneklerinde ise kaydı yapan araç. “Etkinleştirildiği” edilgen sıfat-fiili bilgisayar adını niteliyor.

Ek uyumunu denetledikten sonra kimin ne yaptığını cümledeki diğer ögelerle karşılaştır. Aradaki amaç öbeğini ve asıl yargıyı ayır.

### 2.1.2440/6 · Kullanıcıyı uyaran araç

> Kayıt defteri anahtarı değeri Kapanma Olayı [İzleyicisi'nin] beklenmedik yeniden başlama veya kapanma hakkında bilgileri girmesi için kullanıcıyı ne zaman uyaracağını belirtir .

“Ne zaman uyaracağını” eyleminin öznesi araç. Aradaki “bilgileri girmesi için” amaç bildiriyor. Bilgileri girmesi beklenen kişi, uyarılan kullanıcı. Kayıt defteri anahtarı değeri ise uyarının zamanını belirtiyor.

Kaynak yorumu · İzle + yici + si + nin  
Bağlantı · uyaracağını · 2.1.2440/19  
P21 hedefi · izle/VERB + V_AGENT + POSS_3_SING + CASE_GEN → NOUN  
Kayıtlı eşleşme · Yol yok

### 2.1.5518/2 · Bilgileri kaydeden araç

> Kapanma Olayı [İzleyicisi'nin] bilgileri kaydetmesi için uzak bilgisayarda Uzak Kayıt Defteri hizmetinin etkinleştirilmiş olması gerekir .

“İzleyicisi’nin bilgileri kaydetmesi” içinde araç özne. “Kaydetmesi” üzerindeki -si bu bağı kuruyor. Daha sonra gelen “hizmetinin … olması” ayrı bir ilgi ve iyelik bağlantısı.

Kaynak yorumu · İzle + yici + si + nin  
Bağlantı · kaydetmesi · 2.1.5518/4  
P21 hedefi · izle/VERB + V_AGENT + POSS_3_SING + CASE_GEN → NOUN  
Kayıtlı eşleşme · Yol yok

### 2.1.5530/2 · Aynı amaç, farklı ana yargı

> Kapanma Olayı [İzleyicisi'nin] bilgileri kaydetmesi için uzak bilgisayarda Uzak Kayıt Defteri hizmeti etkinleştirilmiş olmalıdır .

Amaç 2.1.5518 ile aynı. Araç bilgileri kaydediyor. Bu kez “Uzak Kayıt Defteri hizmeti etkinleştirilmiş olmalıdır” biçiminde bağımsız ana yargı var.

Kaynak yorumu · İzle + yici + si + nin  
Bağlantı · kaydetmesi · 2.1.5530/4  
P21 hedefi · izle/VERB + V_AGENT + POSS_3_SING + CASE_GEN → NOUN  
Kayıtlı eşleşme · Yol yok

### 2.1.5541/2 · Bilgisayarı niteleyen sıfat-fiil

> Kapanma Olayı [İzleyicisi'nin] etkinleştirildiği bilgisayarı çok sayıda insan kullanıyorsa , yeni program yüklemesi nedeniyle yeniden başlatma gerektiğinde açıklama alanına uygulamanın adını girmek gibi nedenlerin nasıl belgelendirileceğiyle ilgili yönergeler hazırlayabilirsiniz .

Araç, “etkinleştirildiği” sıfat-fiilinin ilgi ekli öznesi. Sıfat-fiil “bilgisayarı” sözcüğünü niteliyor. Bilgisayar, insanların kullandığı nesne.

Kaynak yorumu · İzle + yici + si + nin  
Bağlantı · etkinleştirildiği · 2.1.5541/3  
P21 hedefi · izle/VERB + V_AGENT + POSS_3_SING + CASE_GEN → NOUN  
Kayıtlı eşleşme · Yol yok

| 2.1.2440 içindeki sözcük | İşlev |
|---|---|
| İzleyicisi’nin | Uyaran araç |
| girmesi | Kullanıcının yapması beklenen işlem |
| kullanıcıyı | Uyarılan kişi |
| uyaracağını | Uyarma zamanı bilgisini taşıyan yan cümle |
| belirtir | Ana yargı |

## D304 · İzleyicisi’ne · giriş hedefi

[İnceleme](SONUC.md) · 24 konum

**Adın yönelme eki hangi eyleme bağlanıyor?**

Bir örnekte bilgiler araca kaydediliyor. Diğer ikisinde bir kullanıcıdan veya grup üyesinden araca neden girmesi isteniyor. “Kullanıcıdan” ve “üyesinden” istek yöneltilen kişiyi, “İzleyicisi’ne” veri girişinin hedefini bildiriyor.

Görevler eyleme göre değişiyor. “İzleyicisi’nin bilgileri kaydetmesi” örneğinde araç kaydı yapan, “İzleyicisi’ne bilgileri kaydederken” örneğinde ise kaydın hedefi.

Benzer eylem köklerinde -nin ve -ne karşılaştırması yap. İlgi ekli özne ile yönelme ekli hedefi ayrı tut.

### 2.1.5514/6 · Bilginin kaydedileceği hedef

> En iyi yöntem olarak Kapanma Olayı [İzleyicisi'ne] bilgileri kaydederken standart nedenleri kullanın .

“Bilgileri” kaydedilen şey, “İzleyicisi’ne” bilginin kaydedileceği hedef. İkinci nesne “standart nedenleri”, “kullanın” emrine bağlı.

Kaynak yorumu · İzle + yici + si + ne  
Bağlantı · kaydederken · 2.1.5514/8  
P21 hedefi · izle/VERB + V_AGENT + POSS_3_SING + CASE_DAT → NOUN  
Kayıtlı eşleşme · Yol yok

### 2.1.5532/20 · Kullanıcıdan istenen giriş

> Bilgisayar elektrik kesintisi veya donanım hatası nedeniyle beklenmedik biçimde kapanır veya yeniden başlarsa , bilgisayar yeniden başladığında kullanıcıdan Kapanma Olayı [İzleyicisi'ne] bir neden girmesi istenir .

Giriş yapması istenen kişi “kullanıcıdan” sözcüğüyle belirtiliyor. Girilecek şey bir neden. Yönelme eki, nedenin girileceği aracı gösteriyor.

Kaynak yorumu · İzle + yici + si + ne  
Bağlantı · girmesi · 2.1.5532/23  
P21 hedefi · izle/VERB + V_AGENT + POSS_3_SING + CASE_DAT → NOUN  
Kayıtlı eşleşme · Yol yok

### 2.1.5538/26 · Grup üyesinden istenen giriş

> Bilgisayar elektrik kesintisi veya donanım hatası nedeniyle beklenmedik biçimde kapanır veya yeniden başlarsa , yeniden başlamanın ardından ilk oturum açan yerel Users grubu üyesinden Kapanma Olayı [İzleyicisi'ne] bir neden girmesi istenir .

İlk oturum açan yerel Users grubu üyesinden neden girmesi isteniyor. Veri girişinin hedefi yine araç. 2.1.5532’deki “kullanıcıdan” yerini daha uzun bir kişi öbeğine bırakmış.

Kaynak yorumu · İzle + yici + si + ne  
Bağlantı · girmesi · 2.1.5538/29  
P21 hedefi · izle/VERB + V_AGENT + POSS_3_SING + CASE_DAT → NOUN  
Kayıtlı eşleşme · Yol yok

| Ad | Bağlantı | İşlev |
|---|---|---|
| İzleyicisi'nin | kaydetmesi | Kaydı yapan |
| İzleyicisi'ne | kaydederken | Kaydın hedefi |

## D305 · İzleyicisi’ni kullanma hakkında

[İnceleme](SONUC.md) · 34 konum

**Kullanma olumsuz emir olabilir mi?**

İki araç adının ardından da “kullanma hakkında” geliyor. Kullanma burada üzerine bilgi verilen eylem. Kaynak seçeneklerinde olumsuz emir de var. “Hakkında” eylem adı okumasını destekliyor. Her iki araç adı kullanmanın nesnesi.

Bu belgede tam “kullanma” yazılışına sahip 20 konumun altısında hemen ardından “hakkında” geliyor. Yirmisinde de kaynak eylem adı seçmiş. Bu dağılım başka bir cümlede emir olasılığını dışlamaz.

Eylemin nesnesini ve sonraki konu bildirimini birlikte incele. Tek başına “-ma” biçiminden emir kararı çıkarma.

### 2.1.5533/2 · Uzun adı taşıyan kullanma konusu

> Kapanma Olayı [İzleyicisi'ni] kullanma hakkında daha fazla bilgi için aşağıdaki konulara bakın .

“Kapanma Olayı İzleyicisi’ni” kullanma eyleminin nesnesi. “Kullanma hakkında” işlemi konu yapıyor. Asıl yönerge cümle sonundaki “aşağıdaki konulara bakın”.

Kaynak yorumu · İzle + yici + si + ni  
Bağlantı · kullanma · 2.1.5533/3  
P21 hedefi · izle/VERB + V_AGENT + POSS_3_SING + CASE_ACC → NOUN  
Kayıtlı eşleşme · Yol yok

| Kullanma hakkında · adres | Bağlam | P15 |
|---|---|---|
| 2.1.1503/3 | Diğer tarama programlarını [kullanma] hakkında bilgi için , tarayıcınız ile gel | kullan+Verb+Pos^DB+Noun+Inf2+A3sg+Pnon+Nom |
| 2.1.2153/3 | Bu iletişim kutusunu [kullanma] hakkında daha fazla bilgi için bkz . | kullan+Verb+Pos^DB+Noun+Inf2+A3sg+Pnon+Nom |
| 2.1.2423/4 | Yerel Kullanıcılar ve Gruplar'ı [kullanma] hakkında ipuçları için bkz . | kullan+Verb+Pos^DB+Noun+Inf2+A3sg+Pnon+Nom |
| 2.1.2453/2 | Komut dosyalarını [kullanma] hakkında daha fazla bilgi için , bkz . | kullan+Verb+Pos^DB+Noun+Inf2+A3sg+Pnon+Nom |
| 2.1.5524/2 | Olay İzleyicisi'ni [kullanma] hakkında daha fazla bilgi için bkz . | kullan+Verb+Pos^DB+Noun+Inf2+A3sg+Pnon+Nom |
| 2.1.5533/3 | Kapanma Olayı İzleyicisi'ni [kullanma] hakkında daha fazla bilgi için aşağıdaki  | kullan+Verb+Pos^DB+Noun+Inf2+A3sg+Pnon+Nom |

| Kullanma · kullan- köklü yollar | Yüzey | Kimlikler |
|---|---|---|
| kullan/VERB + POLARITY_NEG + TAM_IMP + AGR_2_SING → VERB | kullan + ma + ∅ + ∅ | [23600, 223888, 224146, 223829] |
| kullan/VERB + VN_MA → NOUN | kullan + ma | [23600, 223150] |

Kaynakta iki “kullanma” konumu da Inf2 taşıyor. P21’deki altı yolun ikisi kullan- köklü. Diğer dört yol kul adından başlıyor.

## D306 · İzleyicisi ve Görüntüleyicisi

[İnceleme](SONUC.md) · 35 konum

**İki kısa İzleyicisi kaydı, Olay Görüntüleyicisi ile ilişkilendirilebilir mi?**

2.1.5524, Olay Görüntüleyicisi ile sistem günlüğünde arama anlatıldıktan hemen sonra geliyor. 2.1.5546’dan iki satır önce yine Olay Görüntüleyicisi’nde günlükler gözden geçiriliyor. İki kısa kullanım da bilgi yönlendirmesi.

İki “bkz.” cümlesinde bağlantının hedefi yok. 2.1.5543’teki uzun Görüntüleyicisi adı veri sağlayanı gösteriyor. Adların bağlamları kesişiyor, ancak hangi kullanımların aynı aracı anlattığı kesinleşmiyor.

Özgün adları ayrı tut. Olası ad eşleştirmesini bağlam notu olarak sakla. Bir adı diğerine otomatik dönüştürme.

### 2.1.5524/1 · Kısa adı taşıyan kullanma konusu

> Olay [İzleyicisi'ni] kullanma hakkında daha fazla bilgi için bkz .

“Olay İzleyicisi’ni” kullanma eyleminin nesnesi. “Hakkında” kullanma öbeğini izliyor. Bir önceki satır Olay Görüntüleyicisi ile günlük incelemeyi anlatıyor. Yönlendirmenin hedefi yazılmamış.

Kaynak yorumu · İzle + yici + si + ni  
Bağlantı · kullanma · 2.1.5524/2  
P21 hedefi · izle/VERB + V_AGENT + POSS_3_SING + CASE_ACC → NOUN  
Kayıtlı eşleşme · Yol yok

### 2.1.5546/1 · Doğrudan araç hakkında

> Olay [İzleyicisi] hakkında daha fazla bilgi için bkz .

“Olay İzleyicisi” doğrudan “hakkında”ya bağlanıyor. Arada “kullanma” bulunmuyor. Bu yüzden araç adında belirtme eki yok. “Bkz.” sonrasında hedef yazılmamış.

Kaynak yorumu · İzle + yici + si  
Bağlantı · hakkında · 2.1.5546/2  
P21 hedefi · izle/VERB + V_AGENT + POSS_3_SING → NOUN  
Kayıtlı eşleşme · [12715, 224312, 224066]

### Kapanma Olayı · eylem karşılaştırması

İzleyicisi neden kaydediyor. Görüntüleyicisi veri sağlıyor. İki ifade benzer bir görev alanına işaret ediyor. Kaynak hangi programı kastettiğini eşitleyen bir açıklama vermiyor.

> 2.1.5522/2 · Kapanma Olayı [İzleyicisi] her kapatma veya yeniden başlatmanın nedenini Olay Günlüğü hizmetini kullanarak kaydeder .

> 2.1.5543/2 · Kapanma Olayı [Görüntüleyicisi] tarafından sağlanan verileri kullanarak , sistem ortamınızın bütün bir görünümünü elde edebilirsiniz .

### Olay · kullanma yönlendirmesi

Sistem günlüğü ve olay deseni arama yönergesinin ardından “Olay İzleyicisi’ni kullanma hakkında” geliyor. İki ad da belirtme ekli.

> 2.1.5523/1 · Olay [Görüntüleyicisi'ni] , sistem günlüğünü açıp , sık gerçekleşen sistemi yeniden başlatma ve kapatmaların nedenini bulmak üzere bir olay deseni aramak için kullanabilirsiniz .

> 2.1.5524/1 · Olay [İzleyicisi'ni] kullanma hakkında daha fazla bilgi için bkz .

### Olay · konu yönlendirmesi

Günlükleri gözden geçirme yönergesi ile “Olay İzleyicisi hakkında” arasında bir açıklama cümlesi var. Araç önce ortam, sonra konu olarak geçiyor.

> 2.1.5544/11 · Bilgisayarı yeniden başlatma ve kapatma desenlerini tanımlamak için belirli aralıklarla Olay [Görüntüleyicisi'nde] olay günlüklerini gözden geçirin .

> 2.1.5546/1 · Olay [İzleyicisi] hakkında daha fazla bilgi için bkz .

2.1.5544 ile 2.1.5546 arasındaki cümle de konuyu sürdürüyor.

> Bu bilgiler sistem sorunlarını belirlemek için bir başlangıç noktası olarak işe yarar .

Bu sıralama metin içindeki yakınlığı gösterir. İki yönlendirmenin bağlantı hedefi korunmadığı için ad eşdeğerliği kararı verilmedi.

## D307 · Girmesi, kaydetmesi ve uyaracağını

[İnceleme](SONUC.md) · 27 konum

**İyelik taşıyan eylemler arasında seçimi ne destekliyor?**

“Girmesi” ve “kaydetmesi” birer eylem adı. “Uyaracağını” ayrıca belirtme taşıyor ve “belirtir”e bağlanıyor. Etkinleştirildiği örneğinde sıfat-fiilin nitelediği açık ad “bilgisayarı”.

Girmesi ve kaydetmesi için mevcut tek yollar, yazılışların tam sıklık kayıtlarıyla eşleşiyor. Bu konumlarda ayrı bir eğitim üstverisi yok. Biçim uyumu tek başına eylemdeki kişiyi belirlemiyor.

Kaynak etiketini ve mevcut fiziksel yolu birlikte kontrol et. Sözcüğe ait sayımlardan bir model seçimi çıkarma.

| İlişkili sözcük | P15 çözümlemesi | Uyumlu yol | Kanıt |
|---|---|---|---|
| uyaracağını · 2.1.2440/19 | uyar+Verb+Pos^DB+Noun+FutPart+A3sg+P3sg+Acc | uyar + acağ + ı + nı | Üstveri |
| sıfırlayamaz · 2.1.2441/20 | sıfırla+Verb^DB+Verb+Able+Neg+Aor+A3sg | sıfırla + ya + ma + z + ∅ | Üstveri |
| etkinleştirilmişse · 2.1.5511/3 | etkin+Adj^DB+Verb+Become^DB+Verb+Caus^DB+Verb+Pass+Pos+Narr+Cond+A3sg | etkin + leş + tir + il + miş + se + ∅ | Üstveri |
| kaydederken · 2.1.5514/8 | kaydet+Verb+Pos+Aor^DB+Adverb+While | kayded + er + ken | Üstveri |
| kaydetmesi · 2.1.5518/4 | kaydet+Verb+Pos^DB+Noun+Inf2+A3sg+P3sg+Nom | kaydet + me + si | Önbellek ve tam sıklık |
| kaydeder · 2.1.5522/13 | kaydet+Verb+Pos+Aor+A3sg | kayded + er + ∅ | Üstveri |
| kaydetmesi · 2.1.5530/4 | kaydet+Verb+Pos^DB+Noun+Inf2+A3sg+P3sg+Nom | kaydet + me + si | Önbellek ve tam sıklık |
| etkinleştirildiğinde · 2.1.5531/3 | etkin+Adj^DB+Verb+Become^DB+Verb+Caus^DB+Verb+Pass+Pos^DB+Noun+PastPart+A3sg+P3sg+Loc | etkin + leş + tir + il + diğ + i + nde | Üstveri |
| girmesi · 2.1.5532/23 | gir+Verb+Pos^DB+Noun+Inf2+A3sg+P3sg+Nom | gir + me + si | Önbellek ve tam sıklık |
| kullanma · 2.1.5533/3 | kullan+Verb+Pos^DB+Noun+Inf2+A3sg+Pnon+Nom | kullan + ma | Üstveri |
| etkinleştirildiğinde · 2.1.5534/3 | etkin+Adj^DB+Verb+Become^DB+Verb+Caus^DB+Verb+Pass+Pos^DB+Noun+PastPart+A3sg+P3sg+Loc | etkin + leş + tir + il + diğ + i + nde | Üstveri |
| etkinleştirildiğinde · 2.1.5537/3 | etkin+Adj^DB+Verb+Become^DB+Verb+Caus^DB+Verb+Pass+Pos^DB+Noun+PastPart+A3sg+P3sg+Loc | etkin + leş + tir + il + diğ + i + nde | Üstveri |
| girmesi · 2.1.5538/29 | gir+Verb+Pos^DB+Noun+Inf2+A3sg+P3sg+Nom | gir + me + si | Önbellek ve tam sıklık |
| etkinleştirilebilir · 2.1.5539/11 | etkin+Adj^DB+Verb+Become^DB+Verb+Caus^DB+Verb+Pass+Pos^DB+Verb+Able+Aor+A3sg | etkin + leş + tir + il + ebil + ir + ∅ | Üstveri |
| etkinleştirildiği · 2.1.5541/3 | etkin+Adj^DB+Verb+Become^DB+Verb+Caus^DB+Verb+Pass+Pos^DB+Adj+PastPart+P3sg | etkin + leş + tir + il + diğ + i | Üstveri |
| kullanma · 2.1.5524/2 | kullan+Verb+Pos^DB+Noun+Inf2+A3sg+Pnon+Nom | kullan + ma | Üstveri |
| hakkında · 2.1.5546/2 | hak+Noun+A3sg+P3sg+Loc | hakk + ı + nda | Üstveri |
| girmesi · 2.1.2440/14 | gir+Verb+Pos^DB+Noun+Inf2+A3sg+P3sg+Nom | gir + me + si | Önbellek ve tam sıklık |

Uyaracağını için P21 değişiklik dosyasının 3700. satırı kullanıldı. Üst önbellekle dört yolun anahtar ve parçaları aynı.

## D308 · Kesmeli ve kesmesiz İzleyicisini

[İnceleme](SONUC.md) · 54 konum

**Belirtme ekinin kendisi eksik yolu açıklıyor mu?**

17 hedefin sekiz yalın konumunda altışar aday var. Kaynakla eşleşen yol İzle + yici + si. Dokuz kesmeli konumda son yol yok. “Performans İzleyicisini başlatın” örneğinde İzle + yici + si + ni yolu mevcut ve anahtarı iki kesmeli belirtme örneğinin beklediğiyle aynı.

Performans örneği başka bir araç adı. Karşılaştırma aynı çekimin kesmesiz biçimde sunulabildiğini gösteriyor. Bütün ara analizlerin neden elendiği kayıtlı değil. 54 aile konumu içinde 17 hedef de var.

Sözcüğün yazılışını, kaynak etiketini, hedef anahtarını ve fiziksel yolu ayrı karşılaştır. Aday yokluğunu seçici hatası sayma.

| Yazılış | Hedef konum | P15 seçeneği | İlk çözümleme | Son yol | Eşleşen yol |
|---|---|---|---|---|---|
| İzleyicisi | 8 | 3 | 6 | 6 | İzle + yici + si |
| İzleyicisi'nin | 4 | 2 | 2 | 0 | Yol yok |
| İzleyicisi'ne | 3 | 1 | 2 | 0 | Yol yok |
| İzleyicisi'ni | 2 | 1 | 2 | 0 | Yol yok |
| İzleyicisini | 0 | 1 | 6 | 6 | İzle + yici + si + ni |

| Yalın İzleyicisi için aday | Parçalar | Kimlikler | Kaynak |
|---|---|---|---|
| izle/VERB + V_AGENT + POSS_3_SING → NOUN | İzle + yici + si | [12715, 224312, 224066] | Eşleşiyor |
| izle/VERB + V_INHERENT + ZERO_NOUN + POSS_3_SING → NOUN | İzle + yici + si | [12715, 223416, 224066] | — |
| iz/PROPN + MAKE + V_AGENT + POSS_3_SING → NOUN | İz + le + yici + si | [300119, 223569, 224312, 224066] | — |
| iz/NOUN + MAKE + V_INHERENT + ZERO_NOUN + POSS_3_SING → NOUN | İz + le + yici + si | [12587, 223569, 223416, 224066] | — |
| iz/PROPN + MAKE + V_INHERENT + ZERO_NOUN + POSS_3_SING → NOUN | İz + le + yici + si | [300119, 223569, 223416, 224066] | — |
| iz/NOUN + MAKE + V_AGENT + POSS_3_SING → NOUN | İz + le + yici + si | [12587, 223569, 224312, 224066] | — |

| Belirtme karşılaştırması | Kaynak | Hedef anahtarı | Son yol sayısı |
|---|---|---|---|
| İzleyicisi'ni · 2.1.5533/2 | izle+Verb+Pos^DB+Noun+Agt+Prop+A3sg+P3sg+Acc | izle/VERB + V_AGENT + POSS_3_SING + CASE_ACC → NOUN | 0 |
| İzleyicisi'ni · 2.1.5524/1 | izle+Verb+Pos^DB+Noun+Agt+Prop+A3sg+P3sg+Acc | izle/VERB + V_AGENT + POSS_3_SING + CASE_ACC → NOUN | 0 |
| İzleyicisini · 2.1.2464/1 | izle+Verb+Pos^DB+Noun+Agt+A3sg+P3sg+Acc | izle/VERB + V_AGENT + POSS_3_SING + CASE_ACC → NOUN | 6 |

Kesmesiz belirtme örneğinin son ek kimliği 223472. Özel ad bilgisiyle gelen kesmeli yazılışta da son beklenen olay CASE_ACC. Fiziksel yol bulunmadığından kesmeli yazılışa kimlik atamadık.

## D309 · Performans ve Güvenilirlik İzleyicisi

[İnceleme](SONUC.md) · 60 konum

**Aynı son sözcüğü kullanan diğer araçlarda hangi değişkenleri ayırmalıyız?**

18 Performans, 11 Güvenilirlik ve bir “Güvenlilirlik” biçimi var. Performans grubunda kesmesiz “İzleyicisini” geçiyor. 2.1.2607’deki “Güvenlilirlik İzleyicisi’ni” örneğinde iki sözcük için de NO_NATIVE_PATH var.

Fazladan görünen l ilk kaynakta da mevcut. Yazımı değiştirmedik. Bu kart 30 araç adının her iki sözcüğünü gösteriyor. 60 adres, 60 ayrı araç kullanımı anlamına gelmiyor.

İlk sözcüğün olası yazım farkını son sözcükteki kesme ve belirtme sorunundan ayır. Önce 29 düzenli yazılışı, sonra tek farklı örneği incele.

| Önceki sözcük | Yazılış | Konum | NO_NATIVE_PATH |
|---|---|---|---|
| Performans | İzleyicisi'nde | 6 | 6 |
| Performans | İzleyicisi | 10 | 0 |
| Performans | İzleyicisini | 1 | 0 |
| Performans | İzleyicisi'ndeki | 1 | 1 |
| Güvenilirlik | İzleyicisi | 9 | 0 |
| Güvenilirlik | İzleyicisi'nin | 2 | 2 |
| Güvenlilirlik | İzleyicisi'ni | 1 | 1 |

| Adres | Bağlam | P15 kaynak etiketi | P21 kaydı |
|---|---|---|---|
| 2.1.2464/1 | Performans [İzleyicisini] başlatın ve Veri Toplayıcı Gr | izle+Verb+Pos^DB+Noun+Agt+A3sg+P3sg+Acc | Aday üstverisi |
| 2.1.2607/0 | [Güvenlilirlik] İzleyicisi'ni kullanabilir . | güvenlilir+Noun+A3sg+Pnon+Nom^DB+Noun+Ness+A3sg+Pnon+Nom | NO_NATIVE_PATH |
| 2.1.2607/1 | Güvenlilirlik [İzleyicisi'ni] kullanabilir . | izle+Verb+Pos^DB+Noun+Agt+Prop+A3sg+P3sg+Acc | NO_NATIVE_PATH |

[Kaynak ve yöntem](KAYNAKLAR.md) · Aday kanıtı (yerel kayıt) · [Sonuç](SONUC.md)
