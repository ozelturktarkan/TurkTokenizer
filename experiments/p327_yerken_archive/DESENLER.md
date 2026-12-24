# P327 · Yedi yerken örneğinde nesne ve zaman ilişkisi

[İnceleme](SONUC.md) · [Sonuç](SONUC.md) · [Kartlar](desenler.json) · [Kaynaklar](KAYNAKLAR.md) · [Sayım](summary.json)

D430 içinde 7 hedef var. Diğer kartlar komşu sözcükleri de kapsıyor. Aynı adres başka kartlarda da görünebilir. Köşeli ayraçlar incelenen sözcüğü gösteriyor. Adreste eğik çizgiden sonraki sözcük sırası sıfırdan başlıyor. Öneriler uygulanmamış ajan taslağıdır.

## D430 · Yerken biçiminin yedi kullanımı

[İnceleme](SONUC.md) · 7 konum

**Yer adı ve ye- fiili nasıl ayırt ediliyor?**

Beş belgede yedi farklı metin var. Dört konumda belirtme eki, ikisinde belirtme eki almayan bir yiyecek öbeği, birinde önceki cümlelerin sağladığı nesne var. Yedisinde de ye- fiili önerildi.

Kaynak her seferinde yer adını seçmiş. İki seçenek de P15 ve P21 içinde mevcut. Öneriler henüz uygulanmadı.

Önce kimin ne yediğini ve yemek sırasında ne olduğunu belirle. Nesneyi bulmak için gerekirse önceki cümleye dön.

| TRAIN adresi | Yiyen | Nesneye ilişkin ipucu | İlişkili yargı | Adres |
|---|---|---|---|---|
| 1.5.229/2 | Anne | belirtme eki | Papazı seyrediyor | 1.5.229/4 |
| 1.9.210/5 | anlatıcı ve Joe | dilim ve tereyağlı ekmek | iğne ağzımıza gelirdi | 1.9.210/7 |
| 1.9.222/10 | anlatıcı ve Joe | belirtme eki | lokmalarımızı karşılaştırmamız | 1.9.222/27 |
| 1.9.262/13 | Joe | belirtme eki | rahatsız ve düşünceliydi | 1.9.262/17 |
| 1.13.49/13 | sofrayı hayal eden kadın | belirtme eki | hoş sözleri düşünüyordu | 1.13.49/24 |
| 3.199.19/7 | okura yöneltilen siz | yiyecek listesi | kendinizi evinizde hissedeceksiniz | 3.199.19/10 |
| 3.298.135/6 | kalorilere bakan kişi | bir şey ve içerken | kalorilere bakmadan duramayan biri | 3.298.135/16 |

Karar dosyasında (yerel kayıt) phrase_span seçilen kesitin karakter aralığını, left hemen önceki sözcüğü, cue bağlam ipucunu ve anchor ilişkili ifadenin bir sözcüğünü gösteriyor. support ek kanıtların adreslerini içeriyor. Bir cümlede birden fazla yargı varsa bağlantı bunlardan yalnız birini gösterebilir.

| Adres | P8 satırı | P15 satırı | Sol sözcük | Dayanak | Dayanağın kaynak etiketi |
|---|---|---|---|---|---|
| 1.5.229/2 | 32085 | 2483 | kahvaltısını | 1.5.229/1 | kahvaltı+Noun+A3sg+P3sg+Acc |
| 1.9.210/5 | 57870 | 4397 | ve | 1.9.208/5 | ekmek+Noun+A3sg+Pnon+Nom |
| 1.9.222/10 | 58066 | 4409 | dilimlerimizi | 1.9.222/9 | dilim+Noun+A3pl+P1pl+Acc |
| 1.9.262/13 | 58697 | 4449 | yemeğini | 1.9.262/12 | yemek+Noun+A3sg+P3sg+Acc |
| 1.13.49/13 | 74663 | 5118 | etini | 1.13.49/12 | et+Noun+A3sg+P3sg+Acc |
| 3.199.19/7 | 404891 | 21876 | tatlısı | 3.199.19/6 | tat+Noun+A3sg+Pnon+Nom^DB+Adj+With^DB+Noun+Zero+A3sg+P3sg+Nom |
| 3.298.135/6 | 474256 | 24916 | şey | 3.298.135/5 | şey+Noun+A3sg+Pnon+Nom |

## D431 · Kahvaltısını ve yemeğini yerken

[İnceleme](SONUC.md) · 115 konum

**Yeme eylemi aynı cümledeki hangi yargıyla ilişkili?**

Anne kahvaltısını yerken Papazı seyrediyor. Joe yemeğini yerken rahatsız ve düşünceli. İlkinde iki belirtme eki ayrı fiillerle, ikincisinde zarf-fiil bir durumla ilişkili.

P322’nin dile giderken kararı önceki cümlede. Yavaşça ayrı bir komşu. Bunlar yedi yeni öneriye eklenmedi.

En yakın belirtme ekli sözcüğü ve sonraki yüklemi birlikte oku. Ara cümle içindeki durum bildiren yüklemi de dikkate al.

### 1.5.229/2 · Anne kahvaltısını yerken

> Anne kahvaltısını [yerken] Papazı seyrediyor , gözleriyle ona birşey soruyor , onu inceliyor , onu anlıyordu .

Kahvaltısını yemek, Papazı seyretmek ve ona bakmak aynı kişinin eylemleri. İlk belirtme eki kahvaltıya, ikincisi seyredilen kişiye ait. Önceki iki cümle yemek ve kahve bağlamını kuruyor.

### 1.9.262/13 · ateşin yanında yavaşça yemeğini yerken

> Joe bunun yarısı kadarla kurtuldu çünkü sırasını savmıştı - ateşin yanında yavaşça yemeğini [yerken] durumdan rahatsız ve düşünceliydi - .

Ateşin yanında konumu, yavaşça yemenin biçimini, yemeğini ise yenen şeyi bildiriyor. İki çizgi arasındaki ara cümle Joe’nun yemek sırasındaki durumunu anlatıyor.

**Kahvaltı sahnesinin önceki iki cümlesi**

**1.5.227**

> Yemek bitinceye ve kahve içilinceye kadar kimse konuşmadı .

**1.5.228**

> Yalnız çiğnenen yemeğin ezilişi , dile giderken soğutulan kahvenin köpürtüsü işitiliyordu .

[İnceleme](SONUC.md) içindeki 1.5.228/6 için önceki git- önerisi korundu. Anne kahvaltısını yerken bir sonraki cümlede geçiyor. Bu örnekte “Papazı” seyretmenin nesnesi.

1.9.262/11 yavaşça için P21 kurtarma kaydı bulunuyor. Eski aday sayısı iki, son anahtar sayısı dört. Bu durum yerken için seçilen kökten ayrı.

## D432 · Ekmek dilimi ve örtük nesne

[İnceleme](SONUC.md) · 122 konum

**Ağza gelen şey ile yenen şey nasıl ayrılıyor?**

Önce tereyağlı ekmek hazırlanıyor. Dilim önlüğe bastırılıyor. Bazen iğne ağza geliyor. Sonraki anlatımda anlatıcı ve Joe dilimlerini yerken lokmalarını karşılaştırıyor.

İğne gelirdi yükleminin öznesi. Yenenin ekmek olduğu yorumu 1.9.208 ve 1.9.209 üzerinden kuruluyor. Dilimlerimizi yerken başka bir cümlede ayrı bir örnek.

Yan cümlenin nesnesi söylenmemişse önceki hazırlık ve sonraki eylemleri izle. Ana fiilin öznesini otomatik olarak yeme eylemine bağlama.

### 1.9.210/5 · yerken ağzımıza gelirdi

> Bazen orada iğne olurdu ve [yerken] ağzımıza gelirdi .

İki kayıt önce tereyağlı ekmek hazırlığı başlıyor. Sonra ekmek dilimi önlüğe bastırılıyor. Ağza gelen şey iğne, yenilen şey ekmek. Ağzımıza sözcüğü yiyenleri birinci çoğul kişiyle ilişkilendiriyor.

### 1.9.222/10 · dilimlerimizi yerken

> Daha önce de değindiğim dert ortaklığımızda ve sıcak dostluğumuzda dilimlerimizi [yerken] ara sıra dilimleri birbirimize göstererek - ki bu bizi yeni oyunlar bulmaya teşvik ediyordu - lokmalarımızı karşılaştırmamız bizim akşam yemeğindeki alışkanlığımızdı .

Dilimlerimizi yeme eylemine, lokmalarımızı karşılaştırmaya bağlı. Birbirimize göstererek sözü oyunun nasıl oynandığını açıklıyor. Sonraki cümlede Joe bitirdiği dilimle anlatıcıyı oyuna çağırıyor.

**Nesne bir önceki cümlede**

Orada sözü önlüğe işaret ediyor. Dilim önce önlüğe bastırılıyor, sonra üzerine tereyağı sürülüyor. Bu sıra, iğnenin nasıl ağza gelebildiğini ve yerken için eksik nesneyi açıklıyor.

**1.9.208**

> Ablamın hiç değişmeyen bir tereyağlı ekmek hazırlama stili vardı .

**1.9.209**

> İlk önce , sol eliyle dilimi sert ve hızlı bir şekilde önlüğüne bastırırdı .

**1.9.210**

> Bazen orada iğne olurdu ve yerken ağzımıza gelirdi .

**1.9.211**

> Sonra bıçağa biraz tereyağı alırdı - fazla değil ama ! - ve onu ekmeğe sürerdi .

**Lokmaları karşılaştırma oyunu**

Anlatılan genel alışkanlıkla o gece olanları ayırmak gerekiyor. Anlatıcı o gece kendi ekmeğinin dokunulmamış olduğunu söylüyor.

**1.9.223**

> O gece Joe arkadaşça rekabetimizi başlatmak için hemen bitirdiği dilimiyle beni bu oyuna davet etti ama bana her baktığında bir dizimde yeşil çay fincanım , öbüründe dokunulmamış tereyağlı ekmeğim duruyordu .

## D433 · Hayal edilen sofra ve yemek listesi

[İnceleme](SONUC.md) · 115 konum

**Etini yerken ile irmik tatlısı yerken neden aynı fiili gerektiriyor?**

İlkinde dağ tavuğunun eti belirtme eki almış. İkincisinde karnıyarık, yaprak sarması ve irmik tatlısı tek bir yiyecek listesi oluşturuyor.

Tatlısı ve sarması üzerindeki tamlama ekleri belirtme işlevi taşımıyor. Birinci cümle hayal edilen bir sofrayı anlatıyor. İkincisinde özne okura yöneltilen siz.

Nesne belirli de olabilir, belirtme eki olmadan da kurulabilir. Listeyi bir bütün olarak incele ve iyelik ile belirtmeyi ayır.

### 1.13.49/13 · dağ tavuğunun nefis etini yerken

> Muhteşem tabaklarda sunulan nefis yemekleri , alabalık ya da dağ tavuğunun nefis etini [yerken] , heykel gibi bir gülümsemeyle dinlenen ve fısıldanan hoş sözleri düşünüyordu .

Dağ tavuğunun etini sözü yemek listesine bağlı. Hoş sözleri ise düşünmenin konusu. Önceki cümlede kadın, çorba başında zarif akşam yemeklerini düşünüyor. Anlatılan yemeğin o anda gerçekten yenildiği sonucu çıkarılmadı.

### 3.199.19/7 · Karnıyarık , yaprak sarması ve irmik tatlısı yerken

> Karnıyarık , yaprak sarması ve irmik tatlısı [yerken] kendinizi evinizde hissedeceksiniz .

Yemek adları tek bir liste oluşturuyor. Sarması ve tatlısı üzerindeki ekler tamlamaya ait. Liste yeme eyleminin belirtme eki almayan nesnesi. Önceki cümlede yemekleri hazırlayanlar, burada ise yiyecek kişi öne çıkıyor.

**Anlatı ve liste**

Sofra tasvirinin hemen öncesinde akşam yemeklerine dair bir hayal var. Öteki belgede ise yemeklerin kimler tarafından hazırlandığı söyleniyor.

**1.13.48**

> Bundan güzel yemek yoktur " diyen kocasının karşısına oturduğunda , zarif akşam yemeklerini , parlak , gümüş sofra takımlarını , duvarları eski insanlar ve periler ormanının ortasında tuhaf kuşlarla kaplayan halıları düşünüyordu .

**3.199.18**

> Bütün yemekleri kendi elleriyle hazırlıyorlar .

**3.199.20**

> Buğu Ev Yemekleri'nde salata çeşitleri ve makarnalar da mevcut .

| Sözcük | Bağlamdaki işlev | P15 seçimi |
|---|---|---|
| etini · 1.13.49/12 | yenilen şey | et+Noun+A3sg+P3sg+Acc |
| sözleri · 1.13.49/23 | düşünülen sözler | söz+Noun+A3pl+P3sg+Nom |
| Karnıyarık · 3.199.19/0 | liste başı | karnıyarık+Noun+A3sg+Pnon+Nom |
| sarması · 3.199.19/3 | yaprak sarması | sar+Verb+Pos^DB+Noun+Inf2+A3sg+P3sg+Nom |
| tatlısı · 3.199.19/6 | irmik tatlısı | tat+Noun+A3sg+Pnon+Nom^DB+Adj+With^DB+Noun+Zero+A3sg+P3sg+Nom |

3.199.19/6 tatlısı için [İnceleme](SONUC.md) ve [İnceleme](SONUC.md) bağlantıları korundu. Bu karta yeni bir kök veya iyelik kararı eklenmedi.

## D434 · Alışveriş yaparken, bir şey yerken içerken

[İnceleme](SONUC.md) · 49 konum

**Aynı cümledeki üç -ken biçimi ne anlatıyor?**

Yaparken ve içerken fiil etiketli. Aralarındaki yerken, bir şey öbeği ve kalori bağlamıyla yeme eylemini anlatıyor. Üç zarf-fiil aynı kişinin farklı durumlardaki davranışına bağlanıyor.

Bakmadan duramayan kişinin kalorilere bakma eğilimi var. Önceki P278 yorumunu koruduk. Diğer içerken kaydı pipo ile ilgili.

Komşu fiillerin kip ve zarf-fiil dizisini karşılaştır. Paralelliği nesne ve anlamla denetle. Üç eylemin aynı anda yapıldığını varsayma.

### 3.298.135/6 · bir şey yerken içerken

> Çünkü alışveriş yaparken , bir şey [yerken] içerken , her bir şeyde kalorilere hastalık boyutunda bakmadan duramayan biri ! .. "

Bir şey eksiz nesne. Alışveriş yaparken ve hemen sonraki içerken kaynakta fiil etiketli. Üçü de kişinin hangi durumlarda kalorilere bakma eğilimi gösterdiğini anlatıyor. Bakmadan duramayan ifadesi bu eğilimi vurguluyor.

| Adres | Yazım | P15 etiketi | Kaynak yolu | Karşılaştırılan fiil yolu |
|---|---|---|---|---|
| 3.298.135/2 | yaparken | yap+Verb+Pos+Aor^DB+Adverb+While | yap/VERB + TAM_AOR + CONV_KEN → ADV | yap/VERB + TAM_AOR + CONV_KEN → ADV |
| 3.298.135/6 | yerken | yer+Noun+A3sg+Pnon+Nom^DB+Verb+Zero^DB+Adverb+While | yer/NOUN + CONV_KEN → ADV | ye/VERB + TAM_AOR + CONV_KEN → ADV |
| 3.298.135/7 | içerken | iç+Verb+Pos+Aor^DB+Adverb+While | iç/VERB + TAM_AOR + CONV_KEN → ADV | iç/VERB + TAM_AOR + CONV_KEN → ADV |

İçerken iki kez geçiyor. İkinci örnek yerken ile aynı cümlede. İlkinde pipolarını sözcüğü içmenin ne anlama geldiğini gösteriyor.

| Adres | Bağlam | P15 kaynak etiketi | P21 kaydı |
|---|---|---|---|
| 1.6.69/25 | r hal takınırlardı pipolarını [içerken] - " Hayır , değil ! " dedi .  | iç+Verb+Pos+Aor^DB+Adverb+While | Aday üstverisi |
| 3.298.135/7 | riş yaparken , bir şey yerken [içerken] , her bir şeyde kalorilere ha | iç+Verb+Pos+Aor^DB+Adverb+While | Aday üstverisi |

Önceki P267 ve P278 notları 3.298.135/15 için geçmişte (yerel kayıt) saklandı. Bakmadan duramayan kişinin kalorilere bakmadığı sonucu çıkmaz. Burada bakmadan sözcüğünün iki adayı arasında yeni karar verilmedi.

## D435 · Dilimi ve dilimleri

[İnceleme](SONUC.md) · 21 konum

**Ekmek bağlamında kök ve iyelik seçimi de incelenmeli mi?**

1.9.209/5 için kaynak dil + im + i seçmiş. Dilim + i adayı ekmek bağlamına uyuyor. 1.9.222/13 için dilimler birbirine gösteriliyor. Bu kullanımda çoğul ve belirtme yolu ayrıca incelenebilir.

İki komşu için adayları ayrı dosyada sakladık. Dilimlerimizi 1.9.222/9 adresindeki başka bir sözcük. İki komşuyu yeni yerken önerisi olarak saymadık.

Kök sınırını ve hangi eylemin nesnesi olduğunu birlikte denetle. Dilimleri yazımında aynı yüzey parçaları farklı ek işlevleri taşıyabilir.

| Adres | Kaynak etiketi | Kaynak yolu ve kimlikleri | İncelenecek seçenek | Aday ve kimlikleri |
|---|---|---|---|---|
| 1.9.209/5 | dil+Noun+A3sg+P1sg+Acc | dil/NOUN + POSS_1_SING + CASE_ACC → NOUN · 184729 + 224028 + 223449 | dilim+Noun+A3sg+Pnon+Acc | dilim/NOUN + CASE_ACC → NOUN · 185203 + 223449 |
| 1.9.222/13 | dilim+Noun+A3pl+P3sg+Nom | dilim/NOUN + NUMBER_PL + POSS_3_SING → NOUN · 185203 + 222967 + 224055 | dilim+Noun+A3pl+Pnon+Acc | dilim/NOUN + NUMBER_PL + CASE_ACC → NOUN · 185203 + 222967 + 223449 |

İki komşu (yerel kayıt) ayrı tutuldu. Dilimi için dil + im + i ve dilim + i fiziksel parçaları da farklı. Dilimleri için iki çözümde de dilim + ler + i yüzeyi var. Son parçanın kimliği iyelikte 224055, belirtmede 223449.

| Adres | Bağlam | P15 kaynak etiketi | P21 kaydı |
|---|---|---|---|
| 1.9.208/5 |  hiç değişmeyen bir tereyağlı [ekmek] hazırlama stili vardı . | ekmek+Noun+A3sg+Pnon+Nom | Aday üstverisi |
| 1.9.209/5 | İlk önce , sol eliyle [dilimi] sert ve hızlı bir şekilde önl | dil+Noun+A3sg+P1sg+Acc | Aday üstverisi |
| 1.9.210/2 | Bazen orada [iğne] olurdu ve yerken ağzımıza gel | iğne+Noun+A3sg+Pnon+Nom | Üstveri ve boşluk kaydı yok |
| 1.9.210/6 | n orada iğne olurdu ve yerken [ağzımıza] gelirdi . | ağız+Noun+A3sg+P1pl+Dat | Üstveri ve boşluk kaydı yok |
| 1.9.222/9 | ımızda ve sıcak dostluğumuzda [dilimlerimizi] yerken ara sıra dilimleri bir | dilim+Noun+A3pl+P1pl+Acc | Aday üstverisi |
| 1.9.222/13 | dilimlerimizi yerken ara sıra [dilimleri] birbirimize göstererek - ki b | dilim+Noun+A3pl+P3sg+Nom | Aday üstverisi |
| 1.9.222/26 | lar bulmaya teşvik ediyordu - [lokmalarımızı] karşılaştırmamız bizim akşam  | lokma+Noun+A3pl+P1pl+Acc | Aday üstverisi |
| 1.9.223/9 | aşlatmak için hemen bitirdiği [dilimiyle] beni bu oyuna davet etti ama  | dilim+Noun+A3sg+P3sg+Ins | Üstveri ve boşluk kaydı yok |

## D436 · Yer yazımında ad ve geniş zaman

[İnceleme](SONUC.md) · 259 konum

**Kaynakta yer adının seçilmesi öteki kullanımları nasıl etkiliyor?**

228 yer ve üç Yer konumunun tümü ad etiketli. Uygun bir yer ile yemeğini yer farklı bağlamlar. Yer yemez ve yer içerim yapıları da ayrı incelenmiş.

Bu sayılar kaynak etiketlerinin dağılımı. Önceki kararlar saklandı. 231 konuma yeni etiket verilmedi.

Yer alan, yer altından ve bir yer gibi ad kullanımlarını koru. Yeme eylemini destekleyen nesneyi ve varsa ortak kişi ekini ara.

| Yazım | Ad etiketi | Metin | Belge |
|---|---|---|---|
| yer | 228 | 218 | 94 |
| Yer | 3 | 3 | 3 |

Toplam 231 konum, 223 cümle adresi, 221 farklı metin ve 96 belge var. Birden fazla yer aynı cümlede bulunabilir. [İnceleme](SONUC.md) tüm konumlara ve seçili yakın sözcüklere ulaşır.

Daha önce arşivlenmiş altı yer konumunun üçü [İnceleme](SONUC.md) içindeki P240 düzeltmeleri. 3.79.25/4 yer içerim ortak kişi eki nedeniyle ayrı tutulmuş. 1.3.306/6 [İnceleme](SONUC.md) içinde yer yemez ikilemesinin parçası. 3.319.21/3 yer alan öbeğinde geçiyor. Bu altı konumu yeniden saymadım.

| Adres | Bağlam | P15 kaynak etiketi | P21 kaydı |
|---|---|---|---|
| 1.3.306/6 | Beyaz Diş , daha ilk kırbacı [yer] yemez , elindeki tavuğu bırak | yer+Noun+A3sg+Pnon+Nom | Aday üstverisi |
| 1.5.49/7 | çok içer , yemeği buldumu çok [yer] ve sürekli konuşurdu . | yer+Noun+A3sg+Pnon+Nom | Aday üstverisi |
| 1.8.328/10 | üzünü gözünü yıkar , yemeğini [yer] , kitapları okumaya koyulurdu | yer+Noun+A3sg+Pnon+Nom | Aday üstverisi |
| 1.14.298/17 |  hasta iyileşmeye yüz tutarsa [yer] diye - elma , portakal , dokt | yer+Noun+A3sg+Pnon+Nom | Aday üstverisi |
| 3.79.25/4 | yediklerinden , içtiklerinden [yer] içerim . | yer+Noun+A3sg+Pnon+Nom | Aday üstverisi |
| 3.319.21/3 | TKF'nin arka yüzünde [yer] alan müşteri sözleşmesi , sey | yer+Noun+A3sg+Pnon+Nom | Aday üstverisi |
| 1.1.369/9 | mak için , ne kadar uygun bir [yer] ! " dedi Lord Henry . " | yer+Noun+A3sg+Pnon+Nom | Aday üstverisi |
| 1.4.369/2 | Artık bu [yer] benim için kutsal bir yer old | yer+Noun+A3sg+Pnon+Nom | Aday üstverisi |
| 1.4.369/7 |  bu yer benim için kutsal bir [yer] oldu . | yer+Noun+A3sg+Pnon+Nom | Aday üstverisi |
| 1.8.113/15 | an fabrika bütün bu insanları [yer] altından fırlayan maden artık | yer+Noun+A3sg+Pnon+Nom | Aday üstverisi |
| 3.64.6/0 | [Yer] : Nevzat Demir Tesisleri ... | yer+Noun+A3sg+Pnon+Nom | Aday üstverisi |

## D437 · Ye- ve yi- yüzeyleri

[İnceleme](SONUC.md) · 64 konum

**Kök biçimi değişince kaynak hangi fiili seçiyor?**

Üç yiyordu ve on yiyen örneğinde kaynak ye- fiilini seçmiş. Yiyordu ve yiyen biçimlerinde kökün yüzeyi yi, yerken biçiminde ye.

Yiyen grubunda dayak yiyen gibi aktarmalı kullanımlar da var. Bu karşılaştırmalar yedi hedefe eklenmedi.

Kökün sözlükteki biçimini özgün yüzeyinden ayır. Eşlemede geniş zamanı, şimdiki zamanı ve sıfat-fiili ayrı tut.

| Adres | Bağlam | P15 etiketi | Önbellekteki uyumlu yüzey | ID |
|---|---|---|---|---|
| 1.2.95/6 |  neşesizdi , yemeği isteksiz [yiyordu] , düşünceli bir hali vardı . | ye+Verb+Pos+Prog1+Past+A3sg | yi + yor + du + ∅ | 71072 + 224197 + 222865 + 223729 |
| 1.9.404/15 | eği bir arada , şapırdatarak [yiyordu] . | ye+Verb+Pos+Prog1+Past+A3sg | yi + yor + du + ∅ | 71072 + 224197 + 222865 + 223729 |
| 1.11.132/5 | metresleriyle bir iki milyon [yiyen] az erkek mi var ? | ye+Verb+Pos^DB+Adj+PresPart | yi + yen | 71072 + 223180 |
| 1.13.363/18 | omuz yağlı lahana ve patates [yiyordu] . | ye+Verb+Pos+Prog1+Past+A3sg | yi + yor + du + ∅ | 71072 + 224197 + 222865 + 223729 |
| 3.8.1/20 | elerden " terörist " damgası [yiyen] Araplar , turizmde Türkiye'y | ye+Verb+Pos^DB+Adj+PresPart | yi + yen | 71072 + 223180 |
| 3.79.37/10 | e binen , marka giyen , suşi [yiyen] , sosyetenin figüran sınıfın | ye+Verb+Pos^DB+Adj+PresPart | yi + yen | 71072 + 223180 |
| 3.166.16/1 | DAYAK [YİYEN] İÇERİ Peki neden bir anda al | ye+Verb+Pos^DB+Adj+PresPart | Yİ + YEN | 71069 + 223178 |
| 3.188.48/5 | onrasında atan da unuturdu , [yiyen] de . | ye+Verb+Pos^DB+Adj+PresPart | yi + yen | 71072 + 223180 |
| 3.188.80/4 | Dalavereci , her haltı [yiyen] , kendi menfaati için her dü | ye+Verb+Pos^DB+Adj+PresPart | yi + yen | 71072 + 223180 |
| 3.196.18/8 | yküyü de çok ünlü ' Her Şeyi [Yiyen] Adam ' adlı makalesinde son  | ye+Verb+Pos^DB+Adj+PresPart | Yi + yen | 71068 + 223180 |
| 3.198.15/29 | yerde hır çıkarıp dayak bile [yiyen] yarı deli biri olduğuma kara | ye+Verb+Pos^DB+Adj+PresPart | yi + yen | 71072 + 223180 |
| 3.217.84/13 | tribünlerdeki dolma ve köfte [yiyen] , tavla ve iskambil oynayan  | ye+Verb+Pos^DB+Adj+PresPart | yi + yen | 71072 + 223180 |
| 3.217.226/13 | tribünlerdeki dolma ve köfte [yiyen] , tavla ve iskambil oynayan  | ye+Verb+Pos^DB+Adj+PresPart | yi + yen | 71072 + 223180 |

13 konum 12 farklı metne ait. 3.217.84/13 ve 3.217.226/13 aynı cümle. Yiyordu için P21 eğitim üstverisi satırı yok, önbellekte bir anahtar var. Küçük harfle yazılan yiyen ve yiyordu içinde yi yüzeyinin kimliği 71072. Yerken önerisindeki ye yüzeyinin kimliği 71071.

## D438 · Yer + ken ve ye + r + ken

[İnceleme](SONUC.md) · 17 konum

**Son ek iki yolda da aynıyken ayrım nerede?**

Kaynakta yer/NOUN + CONV_KEN, öneride ye/VERB + TAM_AOR + CONV_KEN var. Her konumda altı ilk analiz ve sekiz kanonik anahtar bulunuyor.

Yedi örnek de iç eğitimde. İç değerlendirme, CALIB, DEV ve iki UD TRAIN dökümünde tam yerken eşleşmesi yok. Aday listesinden seçici tercihi çıkarılmadı.

Kök ile TAM_AOR olayını birlikte karşılaştır. CONV_KEN tek başına yeterli değil. Eski sayımları etiket önerisinden ayrı tut.

**Kaynak** `yer+Noun+A3sg+Pnon+Nom^DB+Verb+Zero^DB+Adverb+While`

**Öneri** `ye+Verb+Pos+Aor^DB+Adverb+While`

Kaynak etiketinde Verb+Zero önceki grubun türünü fiile çeviriyor. [Dönüştürücü](../early/P011/morphology_p11.py) bu yüzden ad köklü yolu da CONV_KEN ile bitiriyor. Öneride Aor, TAM_AOR üretir. AorPart ve COP_WHILE ayrı olaylardır. Ara grubun türü anahtara dahil olduğu için aynı parça dizisi birden fazla anahtarda görünebilir.

| Anahtar | Parçalar | ID | Yorum |
|---|---|---|---|
| yer/NOUN + COP_WHILE/ADV | yer + ken | 71195 + 222925 | Diğer |
| ye/VERB + TAM_AOR + COP_WHILE/ADV | ye + r + ken | 71071 + 224247 + 222925 | Diğer |
| yer/NOUN + CONV_KEN/ADV | yer + ken | 71195 + 223366 | Kaynak |
| ye/VERB + PART_AOR/ADJ + COP_WHILE/ADV | ye + r + ken | 71071 + 223260 + 222925 | Diğer |
| ye/VERB + PART_AOR/NOUN + COP_WHILE/ADV | ye + r + ken | 71071 + 223260 + 222925 | Diğer |
| ye/VERB + TAM_AOR + CONV_KEN/ADV | ye + r + ken | 71071 + 224247 + 223366 | Öneri |
| ye/VERB + PART_AOR/ADJ + CONV_KEN/ADV | ye + r + ken | 71071 + 223260 + 223366 | Diğer |
| ye/VERB + PART_AOR/NOUN + CONV_KEN/ADV | ye + r + ken | 71071 + 223260 + 223366 | Diğer |

P21’in tam ve iç eğitim sayımlarında yerken için ad yolu yedi kez kayıtlı. Hizalama taraması (yerel kayıt) bu hedefler için ek karar sağlamıyor. Buradan modelin görmediği sözcüklerdeki başarımı hakkında sonuç çıkarmıyoruz.

## D439 · Düşünürken için altı konum

[İnceleme](SONUC.md) · 42 konum

**Düşünür adı ile düşün- fiilini hangi bağlamlar ayırabilir?**

Beş belgede altı ayrı metin var. Kaynak düşünür adını seçmiş. Altısında da düşün/VERB + TAM_AOR + CONV_KEN adayı mevcut.

Hedef ve bağlam için toplam 42 adres ayrıldı. Bu altı konumun kararı P327 kapsamına alınmadı.

Belirtme ekli nesneleri, anladığını gibi iç cümleleri ve diye ile aktarılan düşünceleri karşılaştır.

| Aşama | Hedef | Farklı metin | Fiil önerisi | Açık yazım |
|---|---|---|---|---|
| P322 | 23 | 22 | 22 | 1 |
| P323 | 5 | 5 | 5 | 0 |
| P324 | 25 | 25 | 25 | 0 |
| P325 | 21 | 21 | 21 | 0 |
| P326 | 10 | 9 | 10 | 0 |
| P327 | 7 | 7 | 7 | 0 |
| Toplam | 91 | 89 | 90 | 1 |

P322 taramasında (yerel kayıt) 723 konumun 120’sinde ad kökü ve sıfır türetim var. 2.1.6106/8 “sorunları giderken” açık. P322 ile P326’da birer tekrar olduğu için 90 öneri 88 farklı metne ait. Sıfat köklü 19 konum ayrı.

| Bekleyen yazım | Konum |
|---|---|
| düşünürken | 6 |
| tutarken | 4 |
| dönerken | 4 |
| çizerken | 4 |
| yazarken | 4 |
| batarken | 3 |
| çekerken | 3 |
| koyarken | 1 |

| TRAIN adresi | Bağlam | Kaynak | Fiil adayı | ID |
|---|---|---|---|---|
| 1.4.7/9 | şın , varolan kötülükleri ve kötüleri [düşünürken] , o muhteşem gecenin gündüzünü nasıl  | düşünür/NOUN + CONV_KEN → ADV | düşün + ür + ken | 202048 + 224245 + 223366 |
| 1.4.139/12 | rin düşüncelere daldıran şey ? " diye [düşünürken] , kulağıma belli belirsiz gelen hıçkı | düşünür/NOUN + CONV_KEN → ADV | düşün + ür + ken | 202048 + 224245 + 223366 |
| 1.6.523/7 | ci Bölüm Soluk yüzlü genç beyefendiyi [düşünürken] huzurum kaçıyordu . | düşünür/NOUN + CONV_KEN → ADV | düşün + ür + ken | 202048 + 224245 + 223366 |
| 3.51.11/15 | rdan sonra şu yorumu yapar : " Pazarı [düşünürken] , cumartesiyi unuttuk . " | düşünür/NOUN + CONV_KEN → ADV | düşün + ür + ken | 202048 + 224245 + 223366 |
| 3.105.9/6 | ki taraf da karşısındakini anladığını [düşünürken] , kendisinin anlaşılmadığından öylesi | düşünür/NOUN + CONV_KEN → ADV | düşün + ür + ken | 202048 + 224245 + 223366 |
| 3.148.10/17 | öylesine bir canavara dönüşmüş ' diye [düşünürken] , bir kez daha okurlarımın nasıl da d | düşünür/NOUN + CONV_KEN → ADV | düşün + ür + ken | 202048 + 224245 + 223366 |

[Kaynaklar](KAYNAKLAR.md) · [Sayım](summary.json) · [Sonuç](SONUC.md)
