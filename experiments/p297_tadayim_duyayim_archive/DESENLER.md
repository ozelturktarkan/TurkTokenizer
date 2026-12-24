# P297 · Tadayım ve duyayım

[İnceleme](SONUC.md) · [Sonuç](SONUC.md) · [Kartlar](desenler.json) · [Kaynaklar](KAYNAKLAR.md) · [Sayım](summary.json)

Kartlar kesişiyor. Bir adres, karşılaştırma türüne göre farklı kartlarda yer alabilir. Cümle yorumları ve altı TRAIN önerisi uygulanmamış ajan taslağıdır.

## D130 · Hepsini tadayım, ilgi duyayım

[İnceleme](SONUC.md) · 6 konum

**İki CALIB cümlesinde ayrım hangi noktada kayboluyor?**

Kaynaklar tat- ve duy- fiilleriyle birinci tekil istek kipini gösteriyor. P21 iki konumda da ad + yönelme + sıfır bildirme + kişi seçmiş. Dört komşunun tam yolu kaynakla aynı.

Aramalar tamam ve fiil yolları erişilebilir. İki yazılış da P21 tam eğitim sayımında yok. Kayıtlar CALIB seçimini gösteriyor. Son kabul ve modelin yeni sözcüklerdeki genel başarısı buradan çıkmaz.

“Hepsini” belirtili nesne, “ilgi” ise ilgi duy- kalıbının parçası. “Derken” ve “diye” ile birlikte söz grubuna bak. Komşuların kaynak etiketlerini model girdisi sayma.

### tadayım · 3.45.89/3

Aman , hepsini tadayım derken hep aç kaldığım için açık büfeye yüz vermedim .

| Yol | Kanonik çözüm | Parçalar | ID |
|---|---|---|---|
| Kaynak · sözlük | tat/VERB + TAM_OPT + AGR_1_SING | tad + a + yım | [59798, 224261, 223744] |
| Seçim · P21 | tat/NOUN + CASE_DAT + COP_PRESENT + AGR_1_SING | tad + a + ∅ + yım | [59756, 223480, 222856, 223744] |

| Yer | Yazılış | Kayıtlı yol | Kaynakla aynı |
|---|---|---|---|
| Sol | hepsini | hepsi/PRON + NUMBER_PL + POSS_3_PLUR + CASE_ACC | Evet |
| Hedef | tadayım | tat/NOUN + CASE_DAT + COP_PRESENT + AGR_1_SING | Hayır |
| Sağ | derken | de/VERB + TAM_AOR + CONV_KEN | Evet |

### duyayım · 3.299.124/5

Hatta madem erkeğim , ilgi duyayım diye kendimi zorladım ama hiçbir hissim olmadı .

| Yol | Kanonik çözüm | Parçalar | ID |
|---|---|---|---|
| Kaynak · sözlük | duy/VERB + TAM_OPT + AGR_1_SING | duy + a + yım | [199060, 224261, 223744] |
| Seçim · P21 | duy/NOUN + CASE_DAT + COP_PRESENT + AGR_1_SING | duy + a + ∅ + yım | [198760, 223480, 222856, 223744] |

| Yer | Yazılış | Kayıtlı yol | Kaynakla aynı |
|---|---|---|---|
| Sol | ilgi | ilgi/NOUN | Evet |
| Hedef | duyayım | duy/NOUN + CASE_DAT + COP_PRESENT + AGR_1_SING | Hayır |
| Sağ | diye | diye/ADP | Evet |

∅, yazıda karşılığı olmayan bildirme parçası. Ad yolundaki son tür de VERB. Yalnız son türe bakmak, tat ve duy köklerinin ad olarak seçildiğini gizler. Fiil ID’leri sözlükten kontrol edildi. Kayıtlı seçim ID’leri ad yoluna ait.

## D131 · Yerel ve bağlamsal puanlar

[İnceleme](SONUC.md) · 17 konum

**Fiil seçeneği başlangıçtan itibaren geride mi?**

17 istek etiketinin beşinde iki aday var. “Tadayım” ve “duyayım”da yerel fark fiili, daha büyük bağlam farkı adı destekliyor. “Vereyim”, “edeyim” ve “giyineyim”de iki bileşen de seçilen fiili destekliyor.

İki adaylı satırlarda rakip tek olduğu için farkları toplayabiliriz. Daha çok adayda en güçlü yerel rakip ile en güçlü bağlam rakibi farklı olabilir.

Yerel ve bağlamsal sıralamanın ayrışmasını inceleme işareti olarak kaydet. Bir komşunun ağırlığını veya nedensel etkisini bu kayıtlardan çıkarmak mümkün değil.

| İki adaylı CALIB konumu | Seçilen kök | Yerel fark | Bağlam farkı | Toplam fark | Kaynakla aynı |
|---|---|---|---|---|---|
| tadayım · 3.45.89/3 | tat/NOUN | -1,437365 | 2,944364 | 1,507000 | Hayır |
| vereyim · 3.167.49/2 | ver/VERB | 5,266815 | 1,339194 | 6,606010 | Evet |
| edeyim · 3.265.39/2 | et/VERB | 4,270503 | 0,132182 | 4,402684 | Evet |
| giyineyim · 3.299.69/3 | giy/VERB | 2,443335 | 0,126314 | 2,569650 | Evet |
| duyayım · 3.299.124/5 | duy/NOUN | -1,417236 | 2,093806 | 0,676569 | Hayır |

Her fark seçilen yolun puanından rakibin puanı çıkarılarak okunur. Negatif yerel fark rakibe avantaj verir. Değerler altı basamağa yuvarlandı. Kalan dokuz tek adaylı ve üç adet üç adaylı kaynak istek etiketinde tam eşleşme var. Puanlar kabul olasılığı olarak yorumlanmadı.

## D132 · Tatmak ve tadına bakmak

[İnceleme](SONUC.md) · 60 konum

**Tad- yüzeyi ad ile fiili ayırıyor mu?**

TRAIN’de tat başlangıçlı 52 ad ve sekiz fiil etiketi var. “Tadabilirsiniz” ve “tadına” iki kökün de tad- yüzeyini alabildiğini gösteriyor. 11 “tadına” konumunun onunu doğrudan bak- izliyor, birinde “bir bakın” geliyor.

“Tadına” iyelik ve yönelme içeriyor. Bu biçimde bildirme veya birinci tekil kişi yok. 52 ad etiketi türemiş sözcükleri de kapsıyor.

Yemekleri tat- ile yemeklerin tadına bak- örneklerinde nesne, iyelik ve yüklemin yerini birlikte karşılaştır.

| TRAIN adresi | Örnek | Etiket |
|---|---|---|
| 1.4.1/9 |  onun bir anlık mutluluğu tatması için yaratılmıştı ! " | tat+Verb+Pos^DB+Noun+Inf2+A3sg+P3sg+Nom |
| 1.13.508/9 | dına fıçının içindekinden tattırmak istedi . | tat+Verb^DB+Verb+Caus+Pos^DB+Noun+Inf1+A3sg+Pnon+Nom |
| 3.35.68/14 | ından çeşitli yemekler de tadabilirsiniz . | tat+Verb+Pos^DB+Verb+Able+Aor+A2pl |
| 3.35.74/5 | a Afrika bu tür yemekleri tadabileceğiniz , Afrika kültürünü daha y | tat+Verb+Pos^DB+Verb+Able^DB+Noun+FutPart+A3sg+P2pl+Nom |
| 3.35.81/6 | n lezzetli yemeklerini de tadabilirsiniz . | tat+Verb+Pos^DB+Verb+Able+Aor+A2pl |
| 3.148.23/4 | O , anne sevgisini tatmamış belki ama o yine de kendi | tat+Verb+Neg+Narr+A3sg |
| 3.152.38/13 |  anneliği mutlaka bir kez tatmalı . | tat+Verb+Pos+Neces+A3sg |
| 3.202.26/1 | Mutlaka tadılmalı . | tat+Verb^DB+Verb+Pass+Pos+Neces+A3sg |

P21 sözlüğünde tat ve tatmak için ünsüz değişimi kayıtlı. Yalın “tat” için beş ad etiketinin beşinde de emir kipi rakibi var. “Tat aldın mı?” gibi örneklerde fiil görevini al- taşıyor.

| Yönelme tanığı | Sağ komşu | Bağlam |
|---|---|---|
| 1.6.86/8 | baktı | ıştırdı , bana bakarak tadına baktı ve karıştırırken |
| 1.6.86/13 | bakarken | tı ve karıştırırken ve tadına bakarken elinde bir ka |
| 1.9.257/1 | bakarak | Kötü tadına bakarak faydalı olduğu |
| 1.13.492/2 | bir | - Şunun tadına bir bakın anacığım . |
| 3.35.72/14 | bakabilirsiniz | latalar ve ızgaraların tadına bakabilirsiniz . |
| 3.35.75/17 | bakabileceğiniz | da Afrika yemeklerinin tadına bakabileceğiniz bir re |
| 3.35.79/17 | bakabileceğiniz |  : Afrika şaraplarının tadına bakabileceğiniz bir re |
| 3.193.33/7 | baktık | ur Maraş dondurmasının tadına baktık . |
| 3.193.55/6 | bakamadığım | sona ermişti ama aklım tadına bakamadığım üzüm çeşit |
| 3.364.61/4 | bakmanız | ito ve bloody mary'nin tadına bakmanız tavsiye edili |
| 3.364.116/3 | bakabilirsiniz | Pink mojito'nun da tadına bakabilirsiniz . |

## D133 · Hepsini ve ilgi

[İnceleme](SONUC.md) · 32 konum

**Sol komşu tek başına hangi ayrımı yapabiliyor?**

Hepsini sonrasındaki 24 sözcüğün 12’sinin kökü fiil. İkisi “duymuştu” ve “duydum”. İlgi sonrasındaki 38 sözcüğün altısı duy ile başlıyor. Altısı da duy- fiiline bağlanıyor.

Fiil köklü bir sözcük eylem adı veya ortaç olabilir. “İlgi duymaya” içinde yönelme gerçekten var. “İlgi duymadan” için ekin görevi ayrıca incelenmeli.

“Hepsini”den sonra nesnenin bağlı olduğu eylemi ara. “İlgi duy-” kalıbını kök lehine kanıt say, zaman ve kişi için sözcük yapısına bak.

| Sol tanık | Sağ komşulu konum | Ardından fiil kökü | Hemen ardından tat- veya duy- |
|---|---|---|---|
| hepsini | 24 | 12 | duymuştu, duydum |
| ilgi | 38 | 26 | duymadan, duymaya, duyanların, duymayan, duyduğum, duyarlar |

| Konum | Kısa bağlam | Kaynak etiketi |
|---|---|---|
| 1.2.555/2 | IX Hepsini duymuştu , hepsini ! .. | duy+Verb+Pos+Narr+Past+A3sg |
| 1.2.562/9 |  Mozglyakov ; " Hepsini duydum ! .. " dedi . | duy+Verb+Pos+Past+A1sg |
| 1.4.326/6 |  nasıl üzülmeden , ilgi duymadan durabilirdim ki ? | duy+Verb+Pos^DB+Noun+Inf2+A3sg+Pnon+Abl |
| 1.17.70/6 | yevski'ye daha çok ilgi duymaya başladığı söylenir . | duy+Verb+Pos^DB+Noun+Inf2+A3sg+Pnon+Dat |
| 3.12.25/15 | ve inanç turizmine ilgi duyanların Pamukkale ve Efes'i ter | duy+Verb+Pos^DB+Adj+PresPart^DB+Noun+Zero+A3pl+Pnon+Gen |
| 3.75.20/10 | nlar , bu konulara ilgi duymayan çocuklar oldu . | duy+Verb+Neg^DB+Adj+PresPart |
| 3.134.146/2 | Gerçekten ilgi duyduğum bir konuğu olursa bazen | duy+Verb+Pos^DB+Adj+PastPart+P1sg |
| 3.303.31/10 |  kişilere daha çok ilgi duyarlar . | duy+Verb+Pos+Aor+A3pl |

“İlgi duymadan durabilirdim” için P21’de CONV_MADAN ile VN_MA + CASE_ABL birlikte bulunuyor. Buradaki kök tanıklığı, hangi ek yolunun seçilmesi gerektiğini çözmüyor.

## D134 · Derken, diye ve gerçek yönelme

[İnceleme](SONUC.md) · 23 konum

**Sağdaki “derken” veya “diye” birinci tekil isteği belirler mi?**

TRAIN’de “derken”den önce üç, “diye”den önce dört konumda bu istek adayı var. “Uyanayım” ve “kazanayım” P296 önerisi. Diğer beşi kaynak etiketi. CALIB’de iki “iç içeyim” ve DEV’de “kendi başınayım” yönelme ve bildirme yolunu koruyor.

P15’te +Dat ve sıfır bildirme ile birinci tekil kişide biten 13 etiketin tümü P296’da fiil önerisi aldı. Bu küçük grubun dışındaki gerçek yönelmeleri elemek hatalı olur.

İstek kipini nesne, kalıp veya amaç bağlamında karşılaştır. “İç içe” ve “kendi başına” gibi yerleşik grupları da kontrol et.

| Sağ komşu | Önünde sözcük bulunan konum | Öncesinde istek adayı | Öncesinde istek etiketi |
|---|---|---|---|
| derken | 23 | 3 | 3 |
| diye | 562 | 4 | 2 |

| Konum | Bağlam | P15 durumu |
|---|---|---|
| 1.9.84/6 |  de en çaresiz halimle ona bakayım diye beni olabildiği kadar | Kaynakta istek |
| 1.9.261/6 | n Joe sanki ben daha rahat edeyim diye başımı kolunun altına | Kaynakta istek |
| 1.14.142/13 | yıp , beni çağırınca hemen uyanayım diye , soyunmadan yanına u | P296 fiil önerisi |
| 3.89.2/4 | k Kurban Bayramı'nda sevap işleyeyim derken günaha girmek mümkü | Kaynakta istek |
| 3.102.15/13 | a özür diledi ; " Bir şaka yapayım derken ağzıma yüzüme bulaş | Kaynakta istek |
| 3.152.8/10 | de kontrol ederseniz , kaş yapayım derken göz çıkarmazsınız.  | Kaynakta istek |
| 3.307.91/4 | Gündemde kalayım ki para kazanayım diye düşünüyor . | P296 fiil önerisi |

| Karşı örnek | Kısa bağlam | Kayıtlı parça dizisi |
|---|---|---|
| içeyim · 3.145.37/13 | ımdan beri klarnetle iç içeyim . | iç + e + ∅ + yim |
| içeyim · 3.145.87/4 | 13 yıldır müzikle iç içeyim , en büyük desteği ağab | iç + e + ∅ + yim |
| başınayım · 3.139.242/4 | Biraz yabani ve kendi başınayım . | baş + ı + na + ∅ + yım |

“İç içeyim” örneklerinde üç yol yarışıyor. “Kendi başınayım” için iyelikten sonra yönelme geliyor. Bu karşılaştırmalar, her -ayım / -eyim için istek yolunu seçmenin riskini gösteriyor.

## D135 · Duymak mı, duy adı mı?

[İnceleme](SONUC.md) · 8 konum

**Duy adıyla etiketlenen altı konum gerçekten ad yüklemi mi?**

Üç “duydun”, iki “duysa” ve bir “Duysanız” için işitme veya haber alma anlamı öne çıkıyor. Her birinde P15 ve P21’de fiil adayı var. Altısı için de fiil okuması önerildi.

Bunlar iç eğitim konumları. Etiketlerin CALIB’de bağlam puanına ne ölçüde yansıdığı bilinmiyor. BOUN ve IMST’deki iki fiil tanığı başka cümlelerden geliyor.

Geçmiş zaman ile geçmiş bildirmeyi, koşul ile koşul bildirmesini kişi ekini sabit tutarak karşılaştır. Kaynakları değiştirmeden P298’e taşı.

| TRAIN adresi | Kaynak | Fiil adayı | Gerekçe |
|---|---|---|---|
| duydun · 1.1.102/27 | duy+COP_PAST+AGR_2_SING | duy+TAM_PAST+AGR_2_SING | “Yeni haberler” duyulan içeriği veriyor. |
| duydun · 1.2.316/10 | duy+COP_PAST+AGR_2_SING | duy+TAM_PAST+AGR_2_SING | Önceki haberin işitilip işitilmediği soruluyor. |
| Duysanız · 1.2.569/0 | duy+COP_COND+AGR_2_PLUR | duy+TAM_COND+AGR_2_PLUR | “Duysanız bile” olasılık ve ödünleme bildiriyor. |
| duydun · 1.15.297/3 | duy+COP_PAST+AGR_2_SING | duy+TAM_PAST+AGR_2_SING | “Gregor’u şimdi konuşurken” işitilen kişiyi ve durumu veriyor. |
| duysa · 3.157.8/6 | duy+COP_COND+AGR_3_SING | duy+TAM_COND+AGR_3_SING | “Olayı” belirtili nesne. “Ne olur?” koşul sonucu soruyor. |
| duysa · 3.157.24/7 | duy+COP_COND+AGR_3_SING | duy+TAM_COND+AGR_3_SING | “Bu olayı” belirtili nesne. “Duysa ne olur” sorusu başka cümlede tekrarlanmış. |

Üç farklı ad yolunun tam eğitim sayımındaki adetleri duydun için üç, duysa için iki, Duysanız için bir. Karşılık gelen üç fiil yolunun her biri için sayı sıfır. Aynı etiketler iç eğitim sayımında da görülüyor.

## D136 · Tat ve duy adaylarının kapsamı

[İnceleme](SONUC.md) · 372 konum

**Kök adayı bulunan kaç konumda kaynak bu köklerden birini seçmiş?**

372 P15 konumunda tat veya duy başlangıçlı aday var. 308’inin etiketi bu iki kökten geliyor. P21 kayıtlarında 51 konumda aynı kök yazımı için hem ad hem fiil seçeneği var.

Diğer 64 konumda tatlı, duyur- gibi başka başlangıçlar seçilmiş. Eksik aday listeleri tek aday anlamına gelmiyor. P23’teki iki açık temsil kaydı ayrıca korunuyor.

Kökün aday olarak geçmesini, kaynakta seçilmesini ve gerçekten ad ile fiilin yarışmasını ayrı say.

| Kaynaktaki kök | P15 etiketi | P21’de aynı yazımda ad ve fiil adayı |
|---|---|---|
| tat+Verb | 8 | 0 |
| tat+Noun | 52 | 5 |
| duy+Verb | 242 | 40 |
| duy+Noun | 6 | 6 |

P23’te “tatlandırıcıyı” ve “Tatlıyı” konumları REPRESENTATION_UNRESOLVED durumunda. Bu iki kayıt yeni önerilere katılmadı.

## D137 · İç değerlendirme ve yeni yazılışlar

[İnceleme](SONUC.md) · 33 konum

**İç eğitimde görülmeyen biçimlerde sözcük ve birim sonuçları neden ayrışıyor?**

Tat veya duy köklü 18 iç konumda 15 tam eşleşme var. P259’da “duyuyoruz.” nokta ayrıldıktan sonra “duyuyoruz” birimiyle eşleşiyor. Birim düzeyinde toplam 16 eşleşme var.

33 satırın 18’i kaynak ailesi, diğerleri seçilen kök ve istek karşılaştırmaları. Ailede “tatlıcı” için kaynak yolu yok. “Tatlıyı” farklı bir yola gidiyor.

Yüzey yeniliği, fiziksel sınır ve erişilebilirlik ayrı kaydedilmeli. P259’da aynı yüzeyin tekrarları farklı konumlar olarak kalıyor.

| Kaynak adresi | P259 birimi | Görülme | Tam sözcük eşleşmesi | Birim sonucu |
|---|---|---|---|---|
| duymadığını · 3.152.9/6 | duymadığını | Yeni | Evet | multi_ok |
| tatmalı · 3.152.38/13 | tatmalı | Yeni | Evet | multi_ok |
| duyarlar · 3.152.81/13 | duyarlar | Yeni | Evet | multi_ok |
| duymamaları · 3.180.5/18 | duymamaları | Yeni | Evet | multi_ok |
| duyacaklar · 3.220.71/3 | duyacaklar | Yeni | Evet | multi_ok |
| duyup · 3.271.39/2 | duyup | Yeni | Evet | single |
| duyuyoruz. · 3.274.61/2 | duyuyoruz | Yeni | Hayır | single |
| duyarlar · 3.303.25/20 | duyarlar | Yeni | Evet | multi_ok |
| duyarlar · 3.303.31/10 | duyarlar | Yeni | Evet | multi_ok |
| tatlıcı · 3.363.9/10 | tatlıcı | Yeni | Hayır | absent |
| Tatlıyı · 3.363.30/0 | Tatlıyı | Yeni | Hayır | multi_error |

11 yeni birim konumu içinde üç “duyarlar” var. “Duyuyoruz.” için kaynak sözcüğü bölündü. Birim düzeyindeki doğru yolu, tam sözcük düzeyinde yeni bir isabet olarak eklemedik.

## D138 · Kaynak, seçim ve kabul

[İnceleme](SONUC.md) · 80 konum

**Tat ve duy ailesinde kaynakla uyum kaç seçimde ve kaç kabulde var?**

Kaynak köküne göre CALIB’de 37 konumun 35’i, DEV’de 33 konumun 30’u seçilen yolla aynı. DEV’de 31 P21 kabulünün ikisi kaynakla uyuşmuyor. İkisi de “duyduğu” ve ortaç sonrası tür farkı taşıyor.

Ek karşılaştırmalarda başka kaynaktan tat veya duy yoluna gidenler ve DEV istek etiketleri de var. Bunlar aile paydasına eklenmedi. CALIB için kabul sayısı verilmedi.

Kök ve ekler aynı görünse bile son türü denetle. “Duyduğu güven” ve “duyduğu memnuniyet” için ad ve sıfat ayrımını ayrıca incele.

| Adres | Bölüm | Kaynak | Seçim | P21 kabul |
|---|---|---|---|---|
| tadayım · 3.45.89/3 | CALIB | tat/VERB + TAM_OPT + AGR_1_SING → VERB | tat/NOUN + CASE_DAT + COP_PRESENT + AGR_1_SING → VERB | — |
| duyayım · 3.299.124/5 | CALIB | duy/VERB + TAM_OPT + AGR_1_SING → VERB | duy/NOUN + CASE_DAT + COP_PRESENT + AGR_1_SING → VERB | — |
| duyduğu · 3.99.5/18 | DEV | duy/VERB + PART_DIK + POSS_3_SING → NOUN | duy/VERB + PART_DIK + POSS_3_SING → ADJ | Evet |
| tadı · 3.228.4/1 | DEV | tat/NOUN + CASE_ACC → NOUN | tat/NOUN + POSS_3_SING → NOUN | Hayır |
| duyduğu · 3.270.43/8 | DEV | duy/VERB + PART_DIK + POSS_3_SING → NOUN | duy/VERB + PART_DIK + POSS_3_SING → ADJ | Evet |

“Duyduğu güvenin” ve “duyduğu memnuniyeti” içindeki PART_DIK olayı kaynakta NOUN, seçimde ADJ türüne geçiyor. DEV’de ikisi de kabul. “Tadı” ile “tatlıdır” kabul edilmedi. Kayıtlı P185, P248, P249 ve P251–P255 rotalarında aynı 33 adresin her aşamada 31’i morfolojik yolla çıktı.

## D139 · Dış TRAIN tanıkları

[İnceleme](SONUC.md) · 132 konum

**Yönelme ve fiil için başka hangi kalıplar var?**

132 konumda “tadına doyulmaz” ile “tadına varılarak” ad yolunu, “o tadı tattık” ise ad ve fiilin yan yana kullanımını gösteriyor. BOUN’da “duydun”, IMST’de “duysa” fiil köklü.

İki hedef yazılış bu kaynaklarda da bulunmadı. “Duyarlık” için dış kaynakta duy/NOUN etiketi var. Bu türetim yalın duy adının yüklem olarak kullanıldığına kanıt sağlamıyor.

Gerçek yönelmede yalnız bak- fiilini arama. Başka kaynak tanıklarını P21 etiketi veya bağımsız test sonucu sayma.

| Kaynak | Adres | Bağlam | Tür |
|---|---|---|---|
| BOUN | ess_297@29 | ldığımız, edebi hazlar tattığımız romanlar okuduk çok. | tat/VERB |
| BOUN | ess_1496@81 | ünyası ile izleyicinin duyarlık dünyası, diyebilirim k | duy/NOUN |
| BOUN | bio_435@99 | mayan yazar türü kadar tadına doyulmaz insanlar yokt | tat/NOUN |
| BOUN | bio_192@66 | sadrazamla evlendiğini duydun mu? | duy/VERB |
| BOUN | news_131@79 | zonki ilk galibiyetini tattıran Denizlispor, kupada da | tat/VERB |
| BOUN | ess_562@119 | eklide sıklıkla o tadı tattık. | tat/VERB |
| BOUN | ess_491@20 | Bluzun, her birinin tadına varılarak teker teker  | tat/NOUN |
| IMST | 00105133_214@33 | kolsun, dedi, Suna Can duysa nasıl darılır sana. | duy/VERB |

132 dış TRAIN konumu (yerel kayıt) · [Kaynak ve yöntem](KAYNAKLAR.md)
