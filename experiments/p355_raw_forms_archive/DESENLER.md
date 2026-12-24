# P355 · Yazım ve aday yollarını ayrı incelemek

[Sonuç](SONUC.md) · Yazım işlemleri (yerel kayıt) · Kararlar (yerel kayıt) · [Kaynaklar](KAYNAKLAR.md)

## D710 · Üç yazım, üç farklı aday durumu

[İnceleme](SONUC.md) · 3 konum

**Yazım değişirse aday listesinde ne değişir?**

“Düzenleyicisi’nde” için son aday sayısı yine sıfır. “Güvenilirlik” için sekiz aday var. “Giderirken” için altı aday da gider- fiiliyle başlıyor. İki kaynak örneğinde de geniş zaman ve zarf-fiil yolu seçilmiş.

Karşılaştırılan üç yazım da TRAIN’de ayrı adreslerde geçiyor. Sayılar mevcut kayıtları gösteriyor. Özgün sözcüğe başka bir yazımın adayını aktarmadım.

Özgün yazımı, olası değişikliğin yerini ve karşılaştırma kaydının yolunu ayrı sakla.

| Özgün | P8 satırı | P15 satırı | İlk / son | Önerilen yazım | Tanık adresi | İlk / son |
|---|---|---|---|---|---|---|
| Düzenleyici'nde | 111866 | 7207 | 2 / 0 | Düzenleyicisi'nde | 2.1.2273/3 | 2 / 0 |
| Güvenlilirlik | 151176 | 9803 | 0 / 0 | Güvenilirlik | 2.1.393/0 | 8 / 8 |
| giderken | 204673 | 13300 | 6 / 8 | giderirken | 2.1.1723/3 | 4 / 6 |

İlk sayı önbellekteki ilk çözümleme sayısıdır. İkinci sayı son aday listesinin uzunluğudur. Her iki sütun da kendi yazımına aittir.

## D711 · Yardım metni nerede görüntüleniyor?

[İnceleme](SONUC.md) · 226 konum

**“Düzenleyici’nde” içinde hangi parça eksik olabilir?**

Grup İlkesi Nesne ile başlayan diğer on araç adının tamamında -si var. Altısında belirtme, ikisinde bulunma, birinde ilgi eki onu izliyor. Yalın “Düzenleyicisi açılır” örneğinde de -si korunuyor. Bu yüzden kesmenin önüne si eklenmesini tercih ettim.

Kısa örnekte P8 alanı “?”. Dört kaynak adayı da bulunma hâlini destekliyor. İkisi ikinci tekil iyelik, ikisi sıra dışı bir kök gerektiriyor. “Okuyun” emrinden iyelik çıkarmadım.

Başlığın değişmeyen bölümünü farklı hâllerde karşılaştır. Özgün etiketi boş tut.

**2.1.10/3**
> Grup İlkesi Nesne [Düzenleyici'nde] görüntülenen yardım metnini okuyun .

İyelik taşımayan bir ad için “Düzenleyici’de” düşünülebilir. Bu başlıkta böyle bir kayda rastlanmadı. Kısa biçimdeki dört kaynak adayı arasında seçim yapmadım. Tam biçim için de P21’de son yol yok.

| Öbek | İlk ve son sözcük adresi |
|---|---|
| Grup İlkesi Nesne Düzenleyici'nde | 2.1.10/0 – 2.1.10/3 |
| görüntülenen | 2.1.10/4 – 2.1.10/4 |
| yardım metnini | 2.1.10/5 – 2.1.10/6 |
| okuyun | 2.1.10/7 – 2.1.10/7 |

| Özgün sözcük için kaynak adayı | Neden seçilmedi? |
|---|---|
| Düzenleyic+Noun+Prop+A3sg+P3sg+Loc | Son i’yi iyelik sayıyor ve Düzenleyic kökünü gerektiriyor. Dört düz biçim ve “düzenleyicide” örneğinde i, -yici içinde. Bu araç için böyle bir kök desteklenmiyor. |
| Düzenleyici+Noun+Prop+A3sg+P2sg+Loc | “Senin düzenleyicin” okuması -n + -de gerektirir. Okuyun emrinin muhatabı var, ancak araçla ikinci tekil kişi arasında iyelik bağı gösterilmiyor. |
| Düzenleyiç+Noun+Prop+A3sg+P3sg+Loc | Düzenleyiç kökü, ç → c değişimi ve iyelik için -i gerektiriyor. Aynı adlı araçta düzenle- fiilinden -yici ile türetim destekleniyor. |
| düzenleyi+Noun+A3sg+Pnon+Nom^DB+Noun+Agt+Prop+A3sg+P2sg+Loc | düzenleyi adından türetim ve ikinci tekil iyelik gerektiriyor. Ne bu kökü ne de bu kişiyi aynı adın diğer örnekleri destekliyor. |

## D712 · Aynı bulunma biçimi üç başlıkta

[İnceleme](SONUC.md) · 108 konum

**Tam yazımın P21’de bir yolu var mı?**

İki “Grup İlkesi Nesne”, üç “Kayıt” ve iki “Kayıt Defteri” örneğinin sonunda “Düzenleyicisi’nde” var. Yedi kaynak da düzenle + yici + si + nde okumasını veriyor. P21’de bu yazım için iki ilk çözümleme ve sıfır son yol var.

“Metin düzenleyicide” iyeliksiz bir karşılaştırma. Bu cümledeki “Düzenleyici’de” seçeneği için aynı başlıkta tanık bulamadım. Kesmeli biçimin neden elendiğine dair yeni bir deney yapılmadı.

İki doğrudan tanığı beş başka başlıktan ayır. Aynı yazımın tek önbellek satırını yedi bağımsız başarısızlık sayma.

| Adres | Başlık | P21 son aday sayısı |
|---|---|---|
| 2.1.2273/3 | Grup İlkesi Nesne Düzenleyicisi'nde | 0 |
| 2.1.5557/1 | Kayıt Düzenleyicisi'nde | 0 |
| 2.1.5562/1 | Kayıt Düzenleyicisi'nde | 0 |
| 2.1.5565/2 | Kayıt Defteri Düzenleyicisi'nde | 0 |
| 2.1.5570/1 | Kayıt Düzenleyicisi'nde | 0 |
| 2.1.5577/2 | Kayıt Defteri Düzenleyicisi'nde | 0 |
| 2.1.6011/3 | Grup İlkesi Nesne Düzenleyicisi'nde | 0 |

**2.1.2102/3**
> Grup İlkesi Nesne [Düzenleyicisi] açılır .

Düzenle + yici + si · 203180 + 224312 + 224066

**2.1.6513/8**
> Kod bu alanda düzenlenemediğinden , komut dosyalarınızı metin [düzenleyicide] yazmanız ve karşıya yüklemeniz gerekir .

düzenle + yici + de · 203182 + 224312 + 223500

## D713 · Güvenlilirlik içindeki ilk l

[İnceleme](SONUC.md) · 271 konum

**Hangi harfin çıkarılması diğer başlıkları veriyor?**

“Güven”den hemen sonraki l çıkarılınca “Güvenilirlik” kalıyor. On bir başka başlığın dokuzu “İzleyicisi”, ikisi “İzleyicisi’nin” ile sürüyor. Hedefte “İzleyicisi’ni” kullanma eyleminin nesnesi.

Bu on bir kaydın hiçbirinde aynı belirtme biçimi yok. İlk sözcüğün karşılaştırma yolu yanında duran “İzleyicisi’ni” için eksik yolu tamamlamıyor.

İlk sözcükteki yazım ile başlığın sonundaki iyelik ve belirtme eklerini ayrı incele.

**2.1.2607/0**
> [Güvenlilirlik] İzleyicisi'ni kullanabilir .

Bu, yazım önerisi. Yazarın niyeti doğrulanamadı. İlk sözcük için bulunan yol, ikinci sözcüğün kesmeli biçimindeki aday eksikliğini gidermiyor.

| Öbek | İlk ve son sözcük adresi |
|---|---|
| Güvenlilirlik İzleyicisi'ni | 2.1.2607/0 – 2.1.2607/1 |
| İzleyicisi'ni | 2.1.2607/1 – 2.1.2607/1 |
| kullanabilir | 2.1.2607/2 – 2.1.2607/2 |

| Adres | İlk sözcük | Son sözcük | Son sözcüğün aday sayısı |
|---|---|---|---|
| 2.1.393/0 | Güvenilirlik | İzleyicisi | 6 |
| 2.1.395/0 | Güvenilirlik | İzleyicisi | 6 |
| 2.1.1397/6 | Güvenilirlik | İzleyicisi | 6 |
| 2.1.2458/0 | Güvenilirlik | İzleyicisi'nin | 0 |
| 2.1.2459/6 | Güvenilirlik | İzleyicisi | 6 |
| 2.1.2466/0 | Güvenilirlik | İzleyicisi | 6 |
| 2.1.2607/0 | Güvenlilirlik | İzleyicisi'ni | 0 |
| 2.1.5617/0 | Güvenilirlik | İzleyicisi | 6 |
| 2.1.5655/0 | Güvenilirlik | İzleyicisi | 6 |
| 2.1.5684/0 | Güvenilirlik | İzleyicisi | 6 |
| 2.1.5685/0 | Güvenilirlik | İzleyicisi | 6 |
| 2.1.5687/10 | Güvenilirlik | İzleyicisi'nin | 0 |

## D714 · Aynı cümlede iki Güvenilirlik

[İnceleme](SONUC.md) · 456 konum

**İzleyicisi dışında bu yazım nerede geçiyor?**

2.1.5684’te hem “Güvenilirlik İzleyicisi” hem “Güvenilirlik Hatası Olayları” geçiyor. Büyük harfle başlayan 17 tam eşleşmenin 11’i araç başlığında, altısı başka adlarda. On yedisi de aynı kaynak anahtarını taşıyor.

İki küçük harfli kullanım ve çekimli biçimler 17 sayısına dahil edilmedi. Güven + il + ir + lik yolu kaynakla uyumlu. Sekiz adaydan hangisini bir modelin seçeceğini ölçmedim.

Aynı cümlede geçen iki sözcüğü ayrı adreslerde izle. Aynı belgeyi bağımsız değerlendirme sayma.

> [Güvenilirlik] İzleyicisi sıkça Güvenilirlik Hatası Olayları bildiriyorsa , işletim sisteminizin kararlılığını geliştirmek üzere hangi önlemleri alabileceğinize karar vermek için , sağladığı verileri kullanın .

**Aynı cümlede ikinci konum**
> Güvenilirlik İzleyicisi sıkça [Güvenilirlik] Hatası Olayları bildiriyorsa , işletim sisteminizin kararlılığını geliştirmek üzere hangi önlemleri alabileceğinize karar vermek için , sağladığı verileri kullanın .

Güvenilirlik için kaynak yolu · Güven + il + ir + lik · 219689 + 222991 + 223250 + 223954

## D715 · Hata Ayıklama olaylarını kim kullanıyor?

[İnceleme](SONUC.md) · 129 konum

**“Sorunları” hangi eyleme bağlanıyor?**

Geliştiriciler programla ilgili sorunları çözerken Hata Ayıklama olaylarını kullanıyor. Kaynakta “olayları” iyelikli yalın, “sorunları” belirtme hâlinde. 2.1.6103’te de çalışma olayları bir sorunu incelemek ve tanılamak için kullanılıyor.

2.1.6094’te “olayları” saklama eyleminin nesnesi, kullanılan şey günlük. Aynı cümlede olayları ve kullanılır geçmesi tek başına görev belirlemiyor.

Edilgen yüklemin öznesini, işi yapanı ve yan eylemin nesnesini ayrı işaretle.

**2.1.6106/8**
> Hata Ayıklama olayları geliştiriciler tarafından programla ilgili sorunları [giderken] kullanılır .

“Sorunları” iyelikli özne olarak yorumlanırsa sorunların kendiliğinden geçmesi düşünülebilir. Kaynaktaki belirtme etiketi ve teknik bağlam nesne okumasını destekliyor. Kaynakta gider adı ve git- fiili var. Gider- fiiliyle kurulan yolu başka yazıma taşımadım.

| Öbek | İlk ve son sözcük adresi |
|---|---|
| Hata Ayıklama olayları | 2.1.6106/0 – 2.1.6106/2 |
| geliştiriciler tarafından | 2.1.6106/3 – 2.1.6106/4 |
| programla ilgili sorunları | 2.1.6106/5 – 2.1.6106/7 |
| giderken | 2.1.6106/8 – 2.1.6106/8 |
| kullanılır | 2.1.6106/9 – 2.1.6106/9 |

**2.1.6094/9**
> İletilenOlaylar günlüğü , uzak bilgisayarlardan toplanan olayları saklamak için [kullanılır] .

**2.1.6103/10**
> Çalışma olayları bir sorunu veya durumu incelemek ve tanılamak için [kullanılır] .

**2.1.6106/9**
> Hata Ayıklama olayları geliştiriciler tarafından programla ilgili sorunları giderken [kullanılır] .

## D716 · Sorun giderme ailesi

[İnceleme](SONUC.md) · 342 konum

**Gider- fiilini hangi örnekler destekliyor?**

“Sorun…” ile “gider…” yan yana 22 kez geçiyor. Hedef dışındaki 21 konumun tamamında kaynak gider- fiili. “Sorunları gidermek” nesneyi, “sorunlarını giderirken” ve “sorunu giderirken” eki doğrudan destekliyor.

22 konum 21 cümlede. Bir cümlede iki “sorun giderme” var. “Sorunları giderirken” dizisi bire bir geçmiyor. İki tür kanıtı bir araya getirerek yorum yaptım.

Önce aynı nesneyi alan fiili, sonra bu fiilin aynı görevdeki çekimini karşılaştır.

| Adres | Bitişik iki sözcük | Kaynak anahtarı |
|---|---|---|
| 2.1.584/6 | sorun giderme | gider/VERB + VN_MA |
| 2.1.584/11 | sorun giderme | gider/VERB + VN_MA |
| 2.1.1218/1 | Sorun gidermek | gider/VERB + INF_MAK |
| 2.1.1395/14 | sorun giderme | gider/VERB + VN_MA |
| 2.1.1412/11 | sorun giderme | gider/VERB + VN_MA |
| 2.1.1723/3 | sorunlarını giderirken | gider/VERB + TAM_AOR + CONV_KEN |
| 2.1.1808/2 | sorunu gidermek | gider/VERB + INF_MAK |
| 2.1.1824/3 | sorunu giderirken | gider/VERB + TAM_AOR + CONV_KEN |
| 2.1.3464/8 | sorunu gidermek | gider/VERB + INF_MAK |
| 2.1.3889/5 | sorunlarını gidermek | gider/VERB + INF_MAK |
| 2.1.4014/3 | sorunumu gideremezse | gider/VERB + ABILITY + POLARITY_NEG + TAM_AOR + COP_COND + AGR_3_SING |
| 2.1.4054/5 | sorunu gidermezse | gider/VERB + POLARITY_NEG + TAM_AOR + COP_COND + AGR_3_SING |
| 2.1.5463/5 | sorunları gidermek | gider/VERB + INF_MAK |
| 2.1.5595/13 | sorunlarını gidermede | gider/VERB + VN_MA + CASE_LOC |
| 2.1.5600/10 | sorun giderme | gider/VERB + VN_MA |
| 2.1.5686/2 | sorun giderme | gider/VERB + VN_MA |
| 2.1.5688/10 | sorunu gidermek | gider/VERB + INF_MAK |
| 2.1.5976/13 | sorun giderme | gider/VERB + VN_MA |
| 2.1.6106/8 | sorunları giderken | gider/NOUN + CONV_KEN |
| 2.1.6182/17 | sorun gidermek | gider/VERB + INF_MAK |
| 2.1.6737/2 | sorun giderme | gider/VERB + VN_MA |
| 2.1.6757/9 | sorun giderme | gider/VERB + VN_MA |

**2.1.1723/3**
> Ağ erişimi sorunlarını [giderirken] veya sistem gereksinimleriniz değiştiğinde ya da diğer zorlama istemcilerini kullanarak sistem durumu ilkelerini zorlamak istediğinizde , zorlama istemcilerini devre dışı bırakmanız gerekebilir .

**2.1.1824/3**
> Ancak bir sorunu [giderirken] birden fazla bilgisayardaki çeşitli günlüklerde depolanmış olayları incelemeniz gerekebilir .

**2.1.5463/5**
> Yeni yüklenen hizmetlere yönelik sorunları [gidermek] için , önceden belirlenmiş donanım profilleriyle bağlantılı olarak Hizmetler ek bileşenini kullanabilirsiniz .

**2.1.5595/13**
> Bu , özellikle birden fazla bina veya yöneticiye sahip bir kuruluşta yazıcı sorunlarını [gidermede] kullanılabilir .

## D717 · Gid + er + ken ve gider + ir + ken

[İnceleme](SONUC.md) · 447 konum

**Giderken için mevcut bir adayı seçmek yeterli mi?**

P322 diğer 22 “giderken / Giderken” konumunda git- fiilini tercih etmişti. Teknik cümledeki sekiz adayın kökleri gider adı veya git- fiili. “Giderirken” için ayrı önbellek kaydında gider- fiili, geniş zaman ve -ken birlikte var.

Kaynakta gider adına ait yolun bulunması, teknik anlamı karşıladığını göstermiyor. Öteki 22 okuma yeniden sayılmadı.

Tercihi tek başına “giderken” yazımına yayma. Kaynağa farklı yazımın kimliklerini bağlama.

| Yazım | Kanonik yol | Yüzeyler | Kimlikler |
|---|---|---|---|
| giderken | gider/NOUN + COP_WHILE → ADV | gider + ken | 217683 + 222925 |
| giderken | git/VERB + TAM_AOR + COP_WHILE → ADV | gid + er + ken | 217817 + 224233 + 222925 |
| giderken | gider/NOUN + CONV_KEN → ADV | gider + ken | 217683 + 223366 |
| giderken | git/VERB + TAM_AOR + CONV_KEN → ADV | gid + er + ken | 217817 + 224233 + 223366 |
| giderken | git/VERB + PART_AOR + COP_WHILE → ADV | gid + er + ken | 217817 + 223246 + 222925 |
| giderken | git/VERB + PART_AOR + COP_WHILE → ADV | gid + er + ken | 217817 + 223246 + 222925 |
| giderken | git/VERB + PART_AOR + CONV_KEN → ADV | gid + er + ken | 217817 + 223246 + 223366 |
| giderken | git/VERB + PART_AOR + CONV_KEN → ADV | gid + er + ken | 217817 + 223246 + 223366 |
| giderirken | gider/VERB + TAM_AOR + COP_WHILE → ADV | gider + ir + ken | 217695 + 224237 + 222925 |
| giderirken | gider/VERB + TAM_AOR + CONV_KEN → ADV | gider + ir + ken | 217695 + 224237 + 223366 |
| giderirken | gider/VERB + PART_AOR + COP_WHILE → ADV | gider + ir + ken | 217695 + 223250 + 222925 |
| giderirken | gider/VERB + PART_AOR + COP_WHILE → ADV | gider + ir + ken | 217695 + 223250 + 222925 |
| giderirken | gider/VERB + PART_AOR + CONV_KEN → ADV | gider + ir + ken | 217695 + 223250 + 223366 |
| giderirken | gider/VERB + PART_AOR + CONV_KEN → ADV | gider + ir + ken | 217695 + 223250 + 223366 |

“Giderken” için sekiz kanonik aday altı farklı kimlik dizisine karşılık geliyor. “Giderirken” için öneriye dayanak olan anahtar · gider/VERB + TAM_AOR + CONV_KEN · 217695 + 224237 + 223366

## D718 · Bir yazıma iki ekleme noktası

[İnceleme](SONUC.md) · 7 konum

**Aynı sözcük iki farklı ekleme ile oluşabiliyorsa sınırı nasıl seçeriz?**

“Düzenleyici” sonundaki i’den önce “is” veya sonra “si” eklemek aynı sonucu veriyor. Benzer biçimde “gide”den sonra “ri” veya “gider”den sonra “ir” eklenebilir. Yalın başlıktaki -si ve gider- fiilinin geniş zaman çekimi ikinci sınırları destekliyor.

Bu eşdeğerlik bir karakter işlemiyle ilgili. Karşılaştırılan biçimler P15 içinde gözlendi. Özgün metinde değişiklik yapılmadı.

Harf işlemini ileri ve geri denetle. Ek sınırını başlığın diğer biçimleriyle veya fiilin aday yoluyla gerekçelendir.

| Özgün | Aralık | Çıkan | Giren | Sonuç | Sınır tercihi |
|---|---|---|---|---|---|
| Düzenleyici'nde | [10, 10) | ∅ | is | Düzenleyicisi'nde | Eşdeğer harf işlemi |
| Düzenleyici'nde | [11, 11) | ∅ | si | Düzenleyicisi'nde | Tercih |
| Güvenlilirlik | [5, 6) | l | ∅ | Güvenilirlik | Tercih |
| giderken | [4, 4) | ∅ | ri | giderirken | Eşdeğer harf işlemi |
| giderken | [5, 5) | ∅ | ir | giderirken | Tercih |

Aralıklar sözcük içinde sıfırdan başlar. Son sınır hariçtir. Seçilen üç sınırın gerekçeleri şunlar.

**Düzenleyici'nde** · Yalın araç adında da yer alan Düzenleyici tabanının sonu, kesmenin hemen önü.

**Güvenlilirlik** · Güven sözcüğünden sonra gelen ilk l. Bu tek harf çıkarılınca güven + il + ir + lik dizisi görülüyor.

**giderken** · Gider- fiilinin sonu ve -ken öncesi. Geniş zaman -ir parçası aynı sözcükte iki kez doğrudan tanıklı.

## D719 · Kalan on iki -madan ve -meden örneği

[İnceleme](SONUC.md) · 161 konum

**Önce sözcüğü ek seçiminde ne kadar yardımcı oluyor?**

On konumda -madan veya -meden biçimini “önce” izliyor. İki başka örnekte “komut uygulamadan” ve “367 oy bulunmadan” var. İlkinde eyleyen, ikincisinde taban sorusu taşındı.

Bu kayıtlar P277 ve P279’da görülmüştü. P355’te yeni karar verilmedi.

Zaman ilişkisini, ek ayrımını ve özne ya da taban sorusunu ayrı kaydet.

| Adres | Önceki kart | Bağlam | Önceki durum |
|---|---|---|---|
| 2.1.2067/5 | R118 | diğer güncelleştirmeleri yüklemeden önce veya | OPEN_TIME |
| 2.1.2950/7 | B09 | temel diske dönüştürmeden önce verileri | OPEN_TIME |
| 2.1.3789/1 | B15 | Verileri sıralamadan önce önlerindeki | OPEN_TIME |
| 2.1.4266/4 | R081 | ve bilgisayarı kapatmadan önce açık | OPEN_TIME |
| 2.1.482/1 | B08 | Diskleri dönüştürmeden önce , | OPEN_TIME |
| 2.1.5449/4 | R104 | hizmeti görevi silmeden önce belirtilen | OPEN_TIME |
| 2.1.6155/3 | R120 | aygıtı yeniden yüklemeden önce bilgisayarınızı | OPEN_TIME |
| 2.1.6734/6 | R083 | , bilgisayarınızı kapatmadan önce de | OPEN_TIME |
| 2.1.820/2 | R101 | Bir sertifikayı silmeden önce , | OPEN_TIME |
| 2.1.821/1 | R102 | Sertifikayı silmeden önce yedekleme | OPEN_TIME |
| 2.1.2783/7 | B06 | , komut uygulamadan menüyü kapatır | HOLD_SUBJECT |
| 3.273.2/2 | R023 | 367 oy bulunmadan seçim gündeme | HOLD_BASE |

Bu arşiv TRAIN üzerindeki ajan taslağıdır. Kartların bağlamları kesişebilir. Etiket, kaynak ve model değişikliği yapılmadı.
