# P292 · “Sorumluluğu” ve “sorumluluğunu”

[İnceleme](SONUC.md) · [Sonuç](SONUC.md) · [Kartlar](desenler.json) · [Kaynaklar](KAYNAKLAR.md) · [Sayım](summary.json)

Kartların sayıları bağlam sözcüklerini de kapsar. Ana inceleme dokuz TRAIN ve bir CALIB konumuna dayanır. Çekim yorumları ajan taslağıdır.

## D86 · Aynı -u, iki görev

[İnceleme](SONUC.md) · 2 konum

**“Bu sorumluluğu almalarına” ile “kurumların sorumluluğu olarak” aynı çekim mi?**

İlkinde alınan şey “bu sorumluluğu”. İkincisinde “sorunları” zaten gösterme eyleminin nesnesi. “Kurumların sorumluluğu” tamlama kuruyor. Kayıtlı A3 seçimi ilkinde belirtme, ikincisinde üçüncü tekil iyelik.

İki kaynak etiketi de iyelik. İki konumda da sorumlu/NOUN ile başlayan tam hedef eksik. Son ekin bağlama uyması tam yolun eşleştiği anlamına gelmiyor.

Nesneyi hangi fiilin aldığını ve tamlayanın hangi ada bağlandığını ayrı sor. Kök, türetim ve son çekim kararlarını ayrı sakla.

[İnceleme](SONUC.md) · Hedef kayıtları (yerel kayıt)

Önceki cümle ve hedef cümle

> Eğitim çocukların sadece temel hakkı değil , sorumluluğudur .  
> Bu sorumluluğu almalarına yardımcı olmalıyız .

Karşılaştırılan cümle

> Bir iktidar milletvekilinin yaşanan ekonomik sorunları bir takım bağımsız kurumların sorumluluğu olarak gösterip idarelerinin istifa etmesi gerektiğini söylemesi enflasyon yaratan mekanizmalara olan özlemin kaybolmadığını göstermektedir .

| Hedef | Kaynak | A3 seçimi | Sözlük ID’leri |
|---|---|---|---|
| 3.146.47/1 | sorumlu/NOUN + N_NESS_PLACE + POSS_3_SING | sorumluluk/NOUN + CASE_ACC | 79123, 223452 |
| 3.154.13/10 | sorumlu/NOUN + N_NESS_PLACE + POSS_3_SING | sorum/NOUN + WITH + A_NESS + POSS_3_SING | 53727, 223653, 223969, 224058 |

İki konumda da yazılış iç eğitimde görülmüş. P259’da path_count = 6, fit_path_count = 0. Kaynağın aynı yola verdiği altı etiket ile konum başına altı aday (candidate_count) ayrı sayımlardır.

Her iki cümlenin yakın sözcüklerinde kayıtlı kaynak ve seçim

| Konum | Kaynak | Seçilen |
|---|---|---|
| Bu · 3.146.47/0 | bu/DET | bu/DET |
| almalarına · 3.146.47/2 | al/VERB + VN_MA + POSS_3_PLUR + CASE_DAT | al/VERB + VN_MA + POSS_3_PLUR + CASE_DAT |
| sorunları · 3.154.13/5 | sorun/NOUN + NUMBER_PL + CASE_ACC | sorun/NOUN + NUMBER_PL + CASE_ACC |
| kurumların · 3.154.13/9 | kurum/NOUN + NUMBER_PL + CASE_GEN | kurum/NOUN + NUMBER_PL + CASE_GEN |
| olarak · 3.154.13/11 | ol/VERB + CONV_ARAK | ol/VERB + CONV_ARAK |
| gösterip · 3.154.13/12 | göster/VERB + CONV_IP | göster/VERB + CONV_IP |

## D87 · Üç nesne okuması

[İnceleme](SONUC.md) · 14 konum

**Hangi TRAIN cümlelerinde “sorumluluğu” için belirtme daha güçlü?**

Sorumluluğu almak, paylaşmak ve üstünden atmak. Üçünde de nesne okuması P15’te listelenen Pnon+Acc adayıyla ifade edilebiliyor. Kaynakta işaretli P3sg+Nom yoluyla kök ve türetim aynı kalıyor.

Yalnız almak örneğinde A3 seçimi kayıtlı. Paylaşmak ve atmak için en yakın adaylar kaydedilmiş. Önceki cümledeki “çocukların” ve aynı cümledeki “Hazine’nin” ifadelerinin bağlandığı öbekler farklı.

Üç kaydı kaynak incelemesine ayır. Yakındaki bir tamlayan ya da “bu” tek başına karar vermesin. Öneriler ajan taslağıdır.

| TRAIN konumu | Kısa bağlam | Kayıtlı son çekim seçimi | Öneri gerekçesi |
|---|---|---|---|
| 3.146.47/1 | Bu sorumluluğu almalarına | CASE_ACC | “Almak”ın nesnesi “bu sorumluluğu”. Önceki cümlede çocukların sorumluluğundan söz ediliyor. Burada “çocukların”ı yeni öbeğin tamlayanı olarak taşımıyoruz. “Almalarına” üzerindeki iyelik ve yönelme ayrı. |
| 3.300.10/11 | bu sorumluluğu onunla paylaşıp paylaşamayacağınıza | — | “Paylaşmak”ın nesnesi “bu sorumluluğu”. “Onunla” paylaşımın öteki tarafını bildiriyor. Birliktelik eki tamlayan kurmuyor. |
| 3.334.33/22 | Hazine’nin … kendi üstünden sorumluluğu atmak | — | “Üstünden atmak” eyleminde atılan şey “sorumluluğu”. Yakındaki “Hazine’nin” ve “kendi” ifadeleri tek başına hedefte iyelik gerektirmiyor. “Üstünden” zaten iyelik ve ayrılma taşıyor. |

Üç ajan önerisinde (yerel kayıt) kaynak kökü ve yapım adımları korunuyor. Yalnız çekim değişiyor.

    Etiket    sorumlu+Noun+A3sg+Pnon+Nom^DB+Noun+Ness+A3sg+P3sg+Nom
    Aday      sorumlu+Noun+A3sg+Pnon+Nom^DB+Noun+Ness+A3sg+Pnon+Acc

Bu iki dizi sekiz TRAIN konumunun P15 aday listelerinde aynen bulunuyor. P15’teki diğer başlangıç sorum+Noun üzerinden With ve Ness adımlarını içeriyor. Kök gösterimi ayrıca ele alınmalı.

## D88 · Altı iyelik okuması

[İnceleme](SONUC.md) · 21 konum

**İyelik için hemen solda ilgi eki aramak yeterli mi?**

Kurumların, işin ve hükümetin tamlayanları açık. “Çaresini bulma sorumluluğu”nda adlaşmış eylem tamlamanın ilk parçası. “Çok sorumluluğu, çok sıkıntısı var” ve “siyasi sorumluluğu olmayanlar” varlık ve yokluk bildiriyor.

Beş örnek TRAIN, biri CALIB. İyelik etiketi burada tamlamanın biçimini de gösteriyor. Altı örneğin tümü için kişi sahipliği varsayılmadı.

Açık tamlayan, ad tamlaması ve varlık bildiren yapıları ayır. Araya sıfat girebilir. Sözcüğün görevini bütün öbekten değerlendir.

| Adres | Bölüm | Kısa bağlam | İyelik için dayanak |
|---|---|---|---|
| 3.154.13/10 | TRAIN | sorunları … kurumların sorumluluğu olarak gösterip | “Göstermek”in nesnesi “sorunları”. “Kurumların” tamlayanı “sorumluluğu”na bağlanıyor. “Olarak” ile kurulan öbek sorunların kime yüklendiğini anlatıyor. |
| 3.265.31/9 | CALIB | hükümetin sorumluluğu olduğundan | “Hükümetin” ile “sorumluluğu” tamlama kuruyor. “Olduğundan” ayrı bir çekim taşıyor. |
| 3.5.88/1 | TRAIN | çok sorumluluğu, çok sıkıntısı var | “Var” ile kurulan paralel öbekte “sıkıntısı” aynı iyelik ilişkisini açıkça gösteriyor. “Çok” kendi başına seçim ölçütü olamaz. |
| 3.65.39/2 | TRAIN | çaresini bulma sorumluluğu … herkese düşüyor | “Çaresini bulma” adlaşmış eylemi sorumluluğun içeriğini belirtiyor. “Herkese düşüyor”un öznesi bütün öbek. -u tamlama eki işlevinde. |
| 3.315.14/5 | TRAIN | bu işin siyasi sorumluluğu bizdedir | “İşin” tamlayanıyla baş ad arasına “siyasi” sıfatı girmiş. “Bizdedir” yüklem. Baş adın -u eki iyelik bildiriyor. |
| 3.315.15/1 | TRAIN | siyasi sorumluluğu olmayanların | “Siyasi sorumluluğu olmayanlar” ifadesi bir niteliğin yokluğunu anlatıyor. “Olmayanların” sonundaki tamlayan eki sonraki “söyledikleri”ne bağlanıyor. |

“Bu işin siyasi sorumluluğu” ile “bu sorumluluğu paylaşmak” farklı öbekler kuruyor. İlkinde “bu”, “iş”i belirliyor. İkincisinde “bu”, nesne olan “sorumluluğu”nu belirliyor.

## D89 · Kök ve son ek denetimi

[İnceleme](SONUC.md) · 10 konum

**Sorumluluğ + u aynı göründüğünde neyi karşılaştırıyoruz?**

Kilitli ID tablosunda aynı -u yüzeyi belirtmede 223452, üçüncü tekil iyelikte 224058. Ana kaynağın on konumunda altışar aday bildirilmiş. Kaynak sorumlu/NOUN + N_NESS_PLACE başlangıcını istiyor ve tam yol onunda da eksik.

Yedi iç eğitim konumunda en yakın üç yol var. İki iç değerlendirme ve bir CALIB konumunda seçim kayıtlı. Bu üç son ek bağlam yorumuyla uyumlu. Hiçbir konumda eksik kaynak yolunu A3 seçim hatası saymadık.

Önce hedef yola erişimi kontrol et. Çekimi ayrıca karşılaştır. Kısmi listeyi tam aday kümesi, sözlük ID dizisini de A2 kabulü sayma.

| Konum | Bölüm | Kaynakta son çekim | Kayıtlı son çekim seçimi | Bağlam yorumu |
|---|---|---|---|---|
| 3.146.47/1 | İç değerlendirme | POSS_3_SING | CASE_ACC | Belirtme |
| 3.300.10/11 | İç eğitim | POSS_3_SING | — | Belirtme |
| 3.334.33/22 | İç eğitim | POSS_3_SING | — | Belirtme |
| 3.154.13/10 | İç değerlendirme | POSS_3_SING | POSS_3_SING | Üçüncü tekil iyelik |
| 3.265.31/9 | CALIB | POSS_3_SING | POSS_3_SING | Üçüncü tekil iyelik |
| 3.5.88/1 | İç eğitim | POSS_3_SING | — | Üçüncü tekil iyelik |
| 3.65.39/2 | İç eğitim | POSS_3_SING | — | Üçüncü tekil iyelik |
| 3.315.14/5 | İç eğitim | POSS_3_SING | — | Üçüncü tekil iyelik |
| 3.315.15/1 | İç eğitim | POSS_3_SING | — | Üçüncü tekil iyelik |
| 3.166.15/14 | İç eğitim | POSS_3_SING + CASE_ACC | — | Üçüncü tekil iyelik + belirtme |

Çizgi, konuma ait seçimin aktarılmadığını gösterir. Kaynak tam yolu her konumda sorumlu/NOUN + N_NESS_PLACE ile başlıyor. Aşağıda yalnız kayıtlı fiziksel yollar var.

| Konum | Kayıt türü | Kanonik yol | Parçalar | ID dizisi |
|---|---|---|---|---|
| 3.146.47/1 | A3 seçimi | sorumluluk/NOUN + CASE_ACC | sorumluluğ + u | 79123, 223452 |
| 3.154.13/10 | A3 seçimi | sorum/NOUN + WITH + A_NESS + POSS_3_SING | sorum + lu + luğ + u | 53727, 223653, 223969, 224058 |
| 3.265.31/9 | A3 seçimi | sorumluluk/NOUN + POSS_3_SING | sorumluluğ + u | 79123, 224058 |
| 3.300.10/11 | Yakın aday | sorumluluk/NOUN + POSS_3_SING | sorumluluğ + u | 79123, 224058 |
| 3.300.10/11 | Yakın aday | sorumluluk/NOUN + CASE_ACC | sorumluluğ + u | 79123, 223452 |
| 3.300.10/11 | Yakın aday | sorumlu/ADJ + A_NESS + POSS_3_SING | sorumlu + luğ + u | 53742, 223969, 224058 |

[İnceleme](SONUC.md) için üç yakın yol gösterildi. Diğer beş iç eğitim “sorumluluğu” konumunda da ilk iki kayıt aynı iki ID dizisini taşıyor. Her satır kendi konumundaki kayıttan alındı. ID tablosu denetimi yalnız parçaların ham yazılışını doğruluyor.

## D90 · İyelik ve belirtme birlikte

[İnceleme](SONUC.md) · 4 konum

**“Televizyonların sorumluluğunu, daha doğrusu sorumsuzluğunu” nasıl ayrılıyor?**

Her iki ad da “televizyonların” ile tamlama kuruyor ve “unutmamak”ın nesnesi oluyor. Üçüncü tekil iyelikte sorumluluğ + u + nu, ikinci tekil iyelikte sorumluluğ + un + u aynı yazılışa ulaşıyor. İki yolda da son işlem belirtme.

İlk ad için kaynak köküyle tam yol eksik. “Sorumsuzluğunu” için sorum + WITHOUT + A_NESS ile başlayan kaynak yolu üstveride var. Bu iki konuma ait bir A3 seçimi aktarılmadı.

İyelik kişisini ve durumu iki ayrı alanda koru. Kayıtlı üçüncü tekil yolda belirtme parçası “nu”. Bağlayıcı n için ayrı bir fiziksel ID ekleme.

> Tabii bu noktada bu yalan haberi alt yazılarla ve canlı haberlerle duyuran yerel televizyonların sorumluluğunu , daha doğrusu sorumsuzluğunu da unutmamak gerek .

| Kayıtlı yakın aday | Fiziksel parçalar | ID dizisi |
|---|---|---|
| sorumluluk/NOUN + POSS_3_SING + CASE_ACC | sorumluluğ + u + nu | 79123, 224058, 223475 |
| sorumluluk/NOUN + POSS_2_SING + CASE_ACC | sorumluluğ + un + u | 79123, 224047, 223452 |
| sorumlu/ADJ + A_NESS + POSS_2_SING + CASE_ACC | sorumlu + luğ + un + u | 53742, 223969, 224047, 223452 |

Üçüncü tekil okumada sözlük parçası **nu**. Dilbilgisel gösterimde **-u-n-u** içindeki n iki ünlünün arasında. İkinci tekil okumada n ilk ekin içinde kalıyor. Üçüncü tekili destekleyen açık tamlayan “televizyonların”.

| Adres | Kaynak tam yolu | Kayıt |
|---|---|---|
| 3.166.15/14 | sorumlu/NOUN + N_NESS_PLACE + POSS_3_SING + CASE_ACC | P21’de altı aday, tam yol yok |
| 3.166.15/18 | sorum/NOUN + WITHOUT + A_NESS + POSS_3_SING + CASE_ACC | Üstveride dört aday, tam yol var |

“Sorumsuzluğunu” için P21 üstverisi

| Kanonik yol | Kaynakla eşleşme |
|---|---|
| sorum/NOUN + WITHOUT + A_NESS + POSS_2_SING + CASE_ACC | hayır |
| sorum/NOUN + WITHOUT + A_NESS + POSS_3_SING + CASE_ACC | evet |
| sorumsuz/ADJ + A_NESS + POSS_2_SING + CASE_ACC | hayır |
| sorumsuz/ADJ + A_NESS + POSS_3_SING + CASE_ACC | hayır |

## D91 · BOUN tanıkları

[İnceleme](SONUC.md) · 7 konum

**Dış TRAIN’de hangi biçimler aynı çekim ayrımını gösteriyor?**

Bir “sorumluluğu” özne olarak işaretlenmiş. Beş “sorumluluğunu” örneğinin üçünde iyelik, belirtme ve nesne bağı birlikte. İkisinde Case=Nom kayıtlı. “Sorumluğu” kaynakta yazım hatası olarak işaretlenen ayrı bir kayıt.

Yalnız birebir yazılışları altı tanığa kattık. Yazım kontrolünü ve BOUN etiketlerini ana TRAIN sayımına eklemedik. IMST TRAIN’de iki hedef yazılış bulunmadı.

Dış kaynakta lemma, biçim özellikleri, sözdizimsel bağ ve ham yazımı birlikte sakla. Bu tanıklar P21 seçim sayılmaz.

| BOUN adresi | Sözcük | İyelik | Durum | Bağ → üst sözcük | Değerlendirme |
|---|---|---|---|---|---|
| bio_512@48 | sorumluluğu | 3. tekil | Nom | nsubj → devredildi | Uyumlu okuma |
| news_1458@176 | sorumluğu | 3. tekil | Nom | advcl → özetledi | Yazım kontrolü |
| bio_527@43 | sorumluluğunu | 3. tekil | Acc | obj → üstlendim | Uyumlu okuma |
| ess_164@109 | sorumluluğunu | 3. tekil | Nom | obl → duyan | Durum incelemesi |
| bio_118@18 | sorumluluğunu | 3. tekil | Acc | obj → alıp | Uyumlu okuma |
| news_836@76 | sorumluluğunu | 3. tekil | Acc | obj → oluşturur | Uyumlu okuma |
| ess_316@86 | sorumluluğunu | 3. tekil | Nom | conj → zorunluluğunu | Durum incelemesi |

“Bu sorumluluğu almalarına” ile “Aracın tüm teknik sorumluluğunu alıp” aynı fiili kullanıyor. İkincide “aracın” tamlayanı bulunduğu için nesne hem iyelik hem belirtme taşıyor. Fiil tek başına iyeliği belirlemiyor.

- bio_512@48 · “Deponun sorumluluğu … devredildi.” Tamlayan açık ve yüklem edilgen. Kaynakta baş ad özne, iyelik var, belirtme yok.
- news_1458@176 · “Yayıncılık sorumluğu” kaydında kaynak yazım notu “sorumluluğu” diyor. Bu ayrı bir yazım kontrolü. Yüzeye ek harf eklenmedi.
- bio_527@43 · “Ev sorumluluğunu üstlendim.” “Ev” tamlamanın içeriğini belirtiyor. “Üstlendim” tüm öbeği nesne olarak alıyor.
- bio_118@18 · “Aracın tüm teknik sorumluluğunu alıp” sözünde tamlayan iki sözcük ötede. “Alıp”ın nesnesi iyelikli öbek. Aynı almak fiili, “bu sorumluluğu almak”taki yalın gövdeden farklı bir çekimle kullanılıyor.
- news_836@76 · “Daha bilinçli canlıların sorumluluğunu oluşturur.” Tamlayan “canlıların”, yüklem “oluşturur”. İyelik ve belirtme birlikte.

## D92 · Duyma fiiliyle iki uyuşmazlık

[İnceleme](SONUC.md) · 8 konum

**“Kendi sorumluluğunu az buçuk duyan” ve “zorunluluğunu, sorumluluğunu duymaktan” neden ayrıca incelenmeli?**

İlkinde kaynak “buçuk” sözcüğünü nesne, “sorumluluğunu”nu obl olarak vermiş. “Az buçuk” birlikte derece bildirebilir. İkincide “zorunluluğunu” belirtmeli nesne. Ona bağlanan “sorumluluğunu” için yalın durum yazılı.

İki hedefte de üçüncü tekil iyelik işaretli. Belirtme önerisi ajan yorumudur. İkinci örnekte conj bağı durum etiketinden ayrı değerlendirilmeli. İlk eş parçanın kaynak lemması “zorunlulık” olarak korunuyor.

Önce hangi öbeğin nesne olduğunu belirle. Eş görevli iki sözcüğün durumlarını karşılaştır. Yazılış, lemma ve bağımlılık değişikliklerini ayrı incele.

### ess_164@109

> Bu yüzden, niçin böyle olmuştur, neden böyle olmuştur ya da gerçekten böyle midir, gibi soruları olan, kendi sorumluluğunu az buçuk duyan herkes dinlenilmeğe, en azından sessizce izlenilmeğe değer kazanmıştır.

“Kendi sorumluluğunu az buçuk duyan” öbeğinde kaynak “sorumluluğunu” için yalın durum ve obl, “buçuk” için belirtme ve obj veriyor. “Az buçuk”un derece zarfı, “sorumluluğunu”nun nesne olması daha olası. Durum ve bağımlılık birlikte incelenmeli.

| Yüzey | Kaynak lemma | Özellikler | Bağ | Üst sözcük |
|---|---|---|---|---|
| kendi | kendi | Case=Nom&#124;Number=Sing&#124;Number[psor]=Sing&#124;Person=3&#124;Person[psor]=3&#124;PronType=Prs&#124;Reflex=Yes | nmod:poss | sorumluluğunu |
| sorumluluğunu | sorumluluk | Case=Nom&#124;Number=Sing&#124;Number[psor]=Sing&#124;Person=3&#124;Person[psor]=3 | obl | duyan |
| az | az | _ | advmod | buçuk |
| buçuk | buçuk | Case=Acc&#124;Number=Sing&#124;Person=3 | obj | duyan |
| duyan | duy | Polarity=Pos&#124;Tense=Pres&#124;VerbForm=Part | conj | olan |

### ess_316@86

> Anlatmayı, uyandırmayı sürdürebilmek için, ayakta-diri kalmayı becerme zorunluluğunu, sorumluluğunu duymaktan...

“Zorunluluğunu, sorumluluğunu duymaktan” dizisinde ikinci sözcük ilkine conj ile bağlı. İlk sözcükte belirtme ve obj kayıtlı. İkinci sözcükteki yalın durumun aynı nesne görevine uyup uymadığı incelenmeli. Bağlama ilişkisi korunabilir.

| Yüzey | Kaynak lemma | Özellikler | Bağ | Üst sözcük |
|---|---|---|---|---|
| zorunluluğunu | zorunlulık | Case=Acc&#124;Number=Sing&#124;Number[psor]=Sing&#124;Person=3&#124;Person[psor]=3 | obj | duymaktan |
| sorumluluğunu | sorumluluk | Case=Nom&#124;Number=Sing&#124;Number[psor]=Sing&#124;Person=3&#124;Person[psor]=3 | conj | zorunluluğunu |
| duymaktan | duy | Case=Abl&#124;Number=Sing&#124;Person=3&#124;Polarity=Pos&#124;VerbForm=Vnoun | root | ROOT |

İki dış etiket için Case=Acc okuması incelemeye alındı. İlkinde “az buçuk”un öbek yapısı ayrıca kontrol edilmeli. İkincide durum ve bağ ayrı incelenmeli. İki dış öneri (yerel kayıt) ile özgün BOUN blokları (yerel kayıt) ayrı saklanıyor.
