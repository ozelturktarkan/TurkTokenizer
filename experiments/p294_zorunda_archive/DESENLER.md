# P294 · Zorunda ve zorundasın

[İnceleme](SONUC.md) · [Sonuç](SONUC.md) · [Kartlar](desenler.json) · [Kaynaklar](KAYNAKLAR.md) · [Sayım](summary.json)

Kartların sayıları bağlam sözcüklerini de kapsar. Ana aile 89 TRAIN, 11 CALIB ve 14 DEV konumu içeriyor. Dış TRAIN ve karşılaştırma adresleri ayrıca gösterildi. Çekim yorumları ajan taslağıdır.

## D100 · İki “zorundasın”

[İnceleme](SONUC.md) · 2 konum

**“Uymak zorundasın” ve “sadık kalmak zorundasın” aynı yoldan mı seçildi?**

İç değerlendirmede “uymak zorundasın” zor/NOUN ile başlıyor. CALIB’de “sadık kalmak zorundasın” zor/ADJ + ZERO_NOUN ile başlıyor. Kaynak ikisinde de ikinci yolu istiyor. İyelik, bulunma, şimdiki bildirme ve kişi işlemleri aynı.

İç eğitimde bu yazılış yok. CALIB için tam TRAIN’deki tek örnek, iç değerlendirmedeki aynı adres. Bağlam ve eğitim kapsamı birlikte değişti. P23 kök temsilini açık bırakmıştı.

İyelik kişisini yüklemin kişisinden ayır. Üçüncü tekil iyelik ve ikinci tekil kişi aynı sözcükte birlikte yer alabiliyor. Başlangıç seçimini ayrıca incele.

[İnceleme](SONUC.md) · Seçimler (yerel kayıt) · P20 ve P23 kayıtları (yerel kayıt)

> Sen , Türkiye Futbol Federasyonu olarak , FIFA kurallarına uymak zorundasın .

> Dışarda önde okuyan soliste uymak , repertuara sadık kalmak zorundasın .

| Konum | Kaynak | Seçim | Parçalar | ID’ler |
|---|---|---|---|---|
| zorundasın · 3.50.73/10 | zor/ADJ + ZERO_NOUN + POSS_3_SING + CASE_LOC + COP_PRESENT + AGR_2_SING | zor/NOUN + POSS_3_SING + CASE_LOC + COP_PRESENT + AGR_2_SING | zor + u + nda + ∅ + sın | 77569, 224058, 223509, 222856, 223753 |
| zorundasın · 3.145.75/9 | zor/ADJ + ZERO_NOUN + POSS_3_SING + CASE_LOC + COP_PRESENT + AGR_2_SING | zor/ADJ + ZERO_NOUN + POSS_3_SING + CASE_LOC + COP_PRESENT + AGR_2_SING | zor + u + nda + ∅ + sın | 73948, 224058, 223509, 222856, 223753 |

İki dizide de görünen parçalar **zor + u + nda + ∅ + sın**. İlk ID farklı. 77569 doğrudan adı, 73948 sıfatı kodluyor. ∅ kaydedilmiş COP_PRESENT parçası ve ID’si 222856. ZERO_NOUN işlemine karşılık gelen ek bir ID yok.

P23 kayıt 49 için durum REPRESENTATION_UNRESOLVED. Eski hedef korunmuş, P21 kabul alanı kapalı. P259 iç arşivindeki seçim aynı başlangıca gidiyor. İki kayıt aynı sözcüğe ait. CALIB için A2 kabulü çıkarılmadı.

## D101 · 89 konumda dört yol

[İnceleme](SONUC.md) · 89 konum

**Aday farkı kökten mi geliyor, iyelikten mi?**

P21 üstverisindeki her konumda iki başlangıç ve iki iyelik okuması çaprazlanıyor. Zor sıfatından sıfır adlaşması veya doğrudan zor adı, ardından ikinci ya da üçüncü tekil iyelik. Bulunma ve varsa yüklem çekimi korunuyor.

Kaynak 89 kez sıfattan adlaşma ve üçüncü tekil iyeliği veriyor. Dört adayın bulunması hepsinin cümlede eşdeğer olduğu anlamına gelmiyor. P15 adayları ile P21 üstverisi ayrı.

Aday erişimini, kaynak tercihini, model seçimini ve kabul kararını ayrı kaydet. Kaynak tercihi için bağımsız insan onayı varsayma.

| 3.50.73/10 için P21 anahtarı | Kayıt |
|---|---|
| zor/ADJ + ZERO_NOUN + POSS_2_SING + CASE_LOC + COP_PRESENT + AGR_2_SING | Diğer aday |
| zor/ADJ + ZERO_NOUN + POSS_3_SING + CASE_LOC + COP_PRESENT + AGR_2_SING | Kaynak |
| zor/NOUN + POSS_2_SING + CASE_LOC + COP_PRESENT + AGR_2_SING | Diğer aday |
| zor/NOUN + POSS_3_SING + CASE_LOC + COP_PRESENT + AGR_2_SING | İç A3 seçimi |

P15 bu konumda yalnız sıfattan başlayan iki adayı içeriyor. P21 üstverisinde doğrudan ad başlangıcı da var. İkinci tekil iyelikte olası ayrım zor + un + da, üçüncü tekilde zor + u + nda. Kaydedilmiş iki “zorundasın” seçiminde üçüncü tekil iyelik bulunuyor.

| Ölçü | Sayı |
|---|---|
| Ana TRAIN belgesi | 47 |
| İç eğitim | 75 |
| İç değerlendirme | 14 |
| Ham yazılış | 10 |
| Nokta ayrıldığında yazılış | 9 |
| Kaynak yolu mevcut | 89 |

## D102 · Sol komşu ve eylem adı

[İnceleme](SONUC.md) · 97 konum

**“Zorunda” biçimlerinin hemen solunda ne var?**

Ana TRAIN’de 89 konumun tamamında hemen önceki sözcük Inf1 etiketli. 52 sözcük -mak, 37 sözcük -mek ile bitiyor. 39 kayıtlı seçimde sol sözcüğün hem kaynak hem seçilen yolunda INF_MAK var.

İç değerlendirmedeki 14 konum ana TRAIN içinde. Soldaki eylem adını tanımak zor/ADJ ile zor/NOUN başlangıçlarını tek başına ayırmıyor. “Yüzleşmek”te de eylem adı aynı kalırken başlangıç değişiyor.

Bu düzeni bağlam ipucu olarak kullan. Olumsuzluğu, eylemin gövdesini ve eylem adını ayrı tut. Arama son ekini tek başına zorunlu kural sayma.

89 sol sözcüğün dökümü (yerel kayıt) · Komşu incelemeleri (yerel kayıt)

| Eylem adı | Etiket | Bağlam |
|---|---|---|
| uymak · 3.22.15/5 | uy+Verb+Pos^DB+Noun+Inf1+A3sg+Pnon+Nom | i de yaratamazsınız , uymak zorundasınız . |
| uygulanmak · 3.22.33/3 | uygula+Verb^DB+Verb+Pass+Pos^DB+Noun+Inf1+A3sg+Pnon+Nom | Kurallar var ve uygulanmak zorunda. kimse kimsen |
| uymak · 3.50.73/9 | uy+Verb+Pos^DB+Noun+Inf1+A3sg+Pnon+Nom | ak , FIFA kurallarına uymak zorundasın . |
| olmamak · 3.173.35/4 | ol+Verb+Neg^DB+Noun+Inf1+A3sg+Pnon+Nom | Bu süre çok uzun olmamak zorunda , bir , en ge |
| çıkarmak · 3.182.19/5 | çık+Verb^DB+Verb+Caus+Pos^DB+Noun+Inf1+A3sg+Pnon+Nom | e , otomobilimi elden çıkarmak zorunda kalayım . |

Olumsuz “olmamak” örneğinde eylem adı eki korunuyor. 11 CALIB ve 14 DEV konumunda da hemen solda INF_MAK var. 14 iç değerlendirme konumu tekrar sayılmadığında 114 farklı ana kaynak adresi incelenmiş oluyor.

## D103 · Kişi ve zaman

[İnceleme](SONUC.md) · 22 konum

**“Zorundasın”daki kişi işareti hangi katmana ait?**

22 TRAIN biçiminde bulunma ekini yüklem çekimi izliyor. 11 şimdiki bildirme, sekiz geçmiş, üç genel bildirme. “Zorundasın”ın sonundaki -sın ikinci tekil kişiyi bildiriyor. Kaynağın iyelik etiketi üçüncü tekil.

COP_PRESENT kayıtlı parçalarda boş yüzey taşıyabiliyor. ZERO_NOUN ile aynı işlem sayılmadı. Zaman ve kişi sayılarını bu sözcük üzerinde görülen işlemlerden çıkardık.

Önce zor + u + nda ile zor + un + da ayrımını kaydet. Sonra yüklemin kişi ve zamanını ekle. Sağdaki ayrı sözcüğün çekimini baş ada taşıma.

| Hizalanan biçim | TRAIN | Bulunmadan sonraki işlemler |
|---|---|---|
| zorunda | 67 | — |
| zorundaydı | 5 | COP_PAST + AGR_3_SING |
| zorundayım | 4 | COP_PRESENT + AGR_1_SING |
| zorundasınız | 4 | COP_PRESENT + AGR_2_PLUR |
| zorundaydım | 2 | COP_PAST + AGR_1_SING |
| zorundaydılar | 1 | COP_PAST + AGR_3_PLUR |
| zorundayız | 2 | COP_PRESENT + AGR_1_PLUR |
| zorundasın | 1 | COP_PRESENT + AGR_2_SING |
| zorundadır | 3 | COP_GENERAL + AGR_3_SING |

“Zorunda” satırındaki çizgi, bu sözcükteki kayıtlı anahtarın CASE_LOC ile bittiğini gösteriyor. Sonraki ayrı sözcükte bir yüklem çekimi bulunabilir.

## D104 · Zorunda kalmak ve olmak

[İnceleme](SONUC.md) · 133 konum

**Çekim bir sonraki sözcüğe geçtiğinde hangi yapılar öne çıkıyor?**

67 “zorunda” konumunun 42’sinde sağdaki kaynak kökü kal, 14’ünde ol. Altı konumda noktalama var. Diğer beşinde gibiydim, değilsiniz, kalayım, bırakıldığını veya hissederek geliyor.

“Kalayım” kaynakta kala adıyla başlıyor. Bu yüzden 42 kal kaydına dahil edilmedi. “Zorunda.” için nokta sözcüğe bitişik. Sonraki cümlenin “kimse” sözcüğü sağ bağlama eklenmedi.

Yüklem çekiminin hangi sözcükte olduğunu kaydet. Kalmak, olmak, olumsuzluk ve diğer yüklem yapılarını ayrı gruplarda incele.

| Sağ komşu | Sayı | Sayım ölçütü |
|---|---|---|
| kal | 42 | Kaynak etiketi kal ile başlıyor |
| ol | 14 | Kaynak etiketi ol ile başlıyor |
| Noktalama | 6 | Beş ayrı işaret ve bir bitişik nokta |
| Diğer | 5 | Aşağıda açılan beş konum |

| Sağ sözcük | Kaynak etiketi | Yakın bağlam |
|---|---|---|
| gibiydim · 1.9.220/16 | gibi+Postp+PCNom^DB+Verb+Zero+Past+A1sg |  karar vermek zorunda gibiydim . |
| değilsiniz · 2.1.4198/22 | değil+Verb+Neg+Pres+A2pl |  cevap vermek zorunda değilsiniz . |
| kalayım · 3.182.19/7 | kala+Noun+A3sg+Pnon+Nom^DB+Verb+Zero+Pres+A1sg | lden çıkarmak zorunda kalayım . |
| bırakıldığını · 3.234.14/31 | bırak+Verb^DB+Verb+Pass+Pos^DB+Noun+PastPart+A3sg+P3sg+Acc | eğitimi almak zorunda bırakıldığını vurguladı . |
| hissederek · 3.303.39/8 | hisset+Verb+Pos^DB+Adverb+ByDoingSo | i bunu yapmak zorunda hissederek , genellikle öfkeden  |

Sağ komşular (yerel kayıt) 66 ayrı sözcük içeriyor. 67. tanıkta nokta “zorunda.” yüzeyi içinde. Kaynak etiketi “kala” olan “kalayım” için öneri uygulanmadı.

## D105 · Görülme ve kök farkı

[İnceleme](SONUC.md) · 39 konum

**Dört tam yol uyuşmazlığının ortak özelliği ne?**

İlgili eğitim tablosunda tam yazılışı bulunan 35 konumda seçim kaynakla aynı. Yazılışı bulunmayan dört konumda zor/NOUN seçiliyor. Dördünde de kaynağın istediği zor/ADJ + ZERO_NOUN yolu erişilebilir, son çekim ortak.

Dört konum üç ayrı yazılış içeriyor. Kaynağın kök türü ve işlem dizisi de bu dört karşılaştırmanın ilgili eğitim tablosunda görünmüyor. Yazılış ile desen etkisini bu verilerle ayıramıyoruz.

İç seçimde iç eğitim, CALIB ve DEV’de tam TRAIN sayımını kullan. Tek bir bağlamı bağımsız genelleme kanıtı sayma.

| Bölüm | Belge | Konum | Hedef mevcut | Tam eşleşme | Başlangıç farklı |
|---|---|---|---|---|---|
| INNER | 11 | 14 | 14 | 13 | 1 |
| CALIB | 8 | 11 | 11 | 9 | 2 |
| DEV | 8 | 14 | 14 | 13 | 1 |

| Konum | Bölüm | Sol komşu | Sayım tablosu | Yazılış sıklığı | Seçilen | ID |
|---|---|---|---|---|---|---|
| zorundasın · 3.50.73/10 | INNER | uymak | iç eğitim | 0 | zor/NOUN + POSS_3_SING + CASE_LOC + COP_PRESENT + AGR_2_SING | 77569, 224058, 223509, 222856, 223753 |
| zorundasın · 3.145.75/9 | CALIB | kalmak | tam TRAIN | 1 | zor/ADJ + ZERO_NOUN + POSS_3_SING + CASE_LOC + COP_PRESENT + AGR_2_SING | 73948, 224058, 223509, 222856, 223753 |
| zorundalar · 3.37.73/30 | CALIB | ulaşmak | tam TRAIN | 0 | zor/NOUN + POSS_3_SING + CASE_LOC + COP_PRESENT + AGR_3_PLUR | 77569, 224058, 223509, 222856, 223801 |
| zorundalar · 3.259.22/26 | CALIB | etmek | tam TRAIN | 0 | zor/NOUN + POSS_3_SING + CASE_LOC + COP_PRESENT + AGR_3_PLUR | 77569, 224058, 223509, 222856, 223801 |
| zorundadırlar · 3.351.37/22 | DEV | geçmek | tam TRAIN | 0 | zor/NOUN + POSS_3_SING + CASE_LOC + COP_GENERAL + AGR_3_PLUR | 77569, 224058, 223509, 222931, 223801 |

Görülme dökümü (yerel kayıt) her yazılış için eğitim adreslerini ve kök sözcük değişse de aynı kök türünü, işlem dizisini ve son türü taşıyan kaynak yollarını saklıyor. Dört farkta kaynak desenini taşıyan yol sayısı sıfır. Seçilen ad desenine aynı ölçütle bakıldığında iç eğitimde “yaş” bir kez, iki CALIB konumunun ortak tam TRAIN tablosunda “iş”, “iç” ve “eşik” toplam dört kez görülüyor. DEV’deki çekimde iki desen de yok. A3’ün neden bu yolu seçtiği puanlardan çıkarılmadı.

## D106 · DEV ve kabul

[İnceleme](SONUC.md) · 14 konum

**DEV’de kök başlangıcı farklı seçilen yol kabul edildi mi?**

14 DEV konumunun 13’ünde P21 kaynak yolunu seçip kabul etmiş. “Geçmek zorundadırlar” için A3 doğrudan ad başlangıcını seçmiş, A2 reddetmiş. P250’nin üç sistemi ile P251–P255 burada BPE veriyor.

Bu ailede P21 yanlış kabulü yok. Reddedilmiş bir seçim farkı var. Aynı cümleler önceki aşamalarda da incelendi. DEV geliştirme verisi.

Öneri ID’lerini, kabulü ve yayımlanan diziyi ayrı kaydet. BPE ile kodlanan konumu tam morfolojik başarı sayma.

| DEV adresi | Sol sözcük | A3 başlangıcı | P21 kabul | P255 çıktısı |
|---|---|---|---|---|
| zorunda · 3.96.29/16 | açıklamak | ADJ | evet | MORPH [73948, 224058, 223509] |
| zorunda · 3.137.31/24 | ayrılmak | ADJ | evet | MORPH [73948, 224058, 223509] |
| zorunda · 3.175.4/23 | eğilmek | ADJ | evet | MORPH [73948, 224058, 223509] |
| zorunda · 3.175.5/37 | başlamak | ADJ | evet | MORPH [73948, 224058, 223509] |
| zorunda · 3.175.14/58 | olmak | ADJ | evet | MORPH [73948, 224058, 223509] |
| zorunda · 3.194.37/10 | solumak | ADJ | evet | MORPH [73948, 224058, 223509] |
| zorunda · 3.240.35/19 | atmak | ADJ | evet | MORPH [73948, 224058, 223509] |
| zorunda · 3.270.4/8 | olmak | ADJ | evet | MORPH [73948, 224058, 223509] |
| zorundadır · 3.292.37/7 | üretmek | ADJ | evet | MORPH [73948, 224058, 223509, 222931, 223729] |
| zorundadır · 3.292.40/14 | düzeltmek | ADJ | evet | MORPH [73948, 224058, 223509, 222931, 223729] |
| zorunda · 3.351.29/14 | tutmak | ADJ | evet | MORPH [73948, 224058, 223509] |
| zorunda · 3.351.33/6 | vermek | ADJ | evet | MORPH [73948, 224058, 223509] |
| zorunda · 3.351.35/14 | etmek | ADJ | evet | MORPH [73948, 224058, 223509] |
| zorundadırlar · 3.351.37/22 | geçmek | NOUN | hayır | BPE [1930, 449, 279] |

> Kısacası , çok ciddi bir dönüşümden geçen ve halen geçmekte olan bankacılık sektörünün karşısındaki şirketler kesimi de benzer ciddiyette bir dönüşümden geçmek zorundadırlar .

A3 önerisi “zor + u + nda + dır + lar”, ID dizisi 77569, 224058, 223509, 222931, 223801. P21 kabul etmemiş. P250’de karşılaştırılan P185, P248 ve P249 ile P251–P255 çıktıları BPE [1930, 449, 279]. Bu üç ID birlikte “zorundadırlar” yazımını veriyor.

## D107 · Dış kaynaklarda zor ve zorun

[İnceleme](SONUC.md) · 32 konum

**Aynı söz dizimi dış TRAIN’de tek köke mi bağlanmış?**

BOUN’da 21 zor/NOUN ve bir zorunda/NOUN var. IMST’de yedi zor/ADJ, üç zorun/NOUN var. 32 yüzeyin hemen solunda -mak veya -mek ile biten sözcük bulunuyor.

Sekiz çok parçalı sözcük birer yüzey sayıldı. IMST’de bir ikinci tekil iyelik etiketi de var. Farklı etiketleme düzenleri P21 için tek doğru kökü oylamayla belirlemiyor.

Lemma, sözcük türü, iyelik kişisi ve varsa ayrı bildirme parçasını koru. Üst satırla alt parçayı iki bağımsız tanık olarak sayma.

| Kaynak | İlk parça | Sayı |
|---|---|---|
| BOUN | zor/NOUN | 21 |
| BOUN | zorunda/NOUN | 1 |
| IMST | zor/ADJ | 7 |
| IMST | zorun/NOUN | 3 |

| Adres | Sol sözcük | Yüzey | Parçalar | İyelik kişisi |
|---|---|---|---|---|
| ess_778@137 | çıkarmamak | zorundayız | zorunda/zor + yız/y | 3 |
| bio_118@90 | çözmek | zorundadırlar | zorundadırlar/zorunda | belirtilmemiş |
| news_1783@47 | söylemek | zorundayım | zorunda/zor + yım/y | 3 |
| pop_1964@88 | geliştirmek | zorundadırlar | zorunda/zor + dırlar/y | 3 |
| bio_1851@93 | çalışmak | zorundaydılar | zorunda/zor + ydılar/y | 3 |
| news_1505@41 | duymak | zorundayız | zorunda/zor + yız/y | 3 |
| 00006231_29@47 | yaşamak | zorunda | zorunda/zor | 2 |
| 00105133_7@19 | ölmek | zorundasın | zorunda/zorun + sın/i | belirtilmemiş |
| 00111211_30@71 | bulmak | zorundasınız | zorunda/zorun + sınız/i | belirtilmemiş |
| 20580000_57@127 | yazmak | zorundayım | zorunda/zorun + yım/i | belirtilmemiş |

BOUN’da 22, IMST’de 10 yüzey var. “Zorundadırlar” BOUN’da bir kez bütün, bir kez iki parçalı. IMST’de “ölmek zorundasın”ın ilk parçası zorun/NOUN. Bu farklılıklar kaynak satırlarıyla (yerel kayıt) korundu.

## D108 · Bitişik nokta ve eski tanıklar

[İnceleme](SONUC.md) · 5 konum

**Kaynakta “zorunda.” tek parça görünürken 67 “zorunda” nasıl sayıldı?**

66 ham “zorunda” ile bir “zorunda.” var. P20 kaydı tek sözcük çekirdeğini ayırıyor. P21 üstverisinde aynı adreste zorunda yer alıyor. Özgün etiket ve nokta korunuyor.

P55’ten gelen üç tanık 89 TRAIN konumunun dışında. “Zorundaysanız” için ajan önerisi koşul ve ikinci çoğul kişi içeriyor. Kayıtlı P21 çıktısı BPE.

Ham yazılışı, hizalanan sözcüğü ve noktalama işaretini ayrı göster. Kaynak sınırını geriye dönük değiştirme.

> Kurallar var ve uygulanmak zorunda. kimse kimsenin hakkını gasp edemez .

P20 · SINGLE_CORE_PHYSICALLY_ALIGNED · P21 · PROJECTED_WORD · kaynak “zorunda.” · sözcük “zorunda”.

| P55 adresi | Önceki arşiv kaydı |
|---|---|
| P55/51/u-1017-1024 | Ajan · zor/ADJ + ZERO_NOUN + POSS_3_SING + CASE_LOC / P21 · MORPH · zor/ADJ + ZERO_NOUN + POSS_3_SING + CASE_LOC [73948, 224058, 223509] |
| P55/67/u-484-497 | Ajan · zor/ADJ + ZERO_NOUN + POSS_3_SING + CASE_LOC + COP_COND + AGR_2_PLUR / P21 · BPE |
| P55/67/u-1070-1077 | Ajan · zor/ADJ + ZERO_NOUN + POSS_3_SING + CASE_LOC / P21 · MORPH · zor/ADJ + ZERO_NOUN + POSS_3_SING + CASE_LOC [73948, 224058, 223509] |

## D109 · Kalayım, yemek ve yüzleşmek

[İnceleme](SONUC.md) · 6 konum

**Kalıp, komşu etiketlerindeki hangi farkları görünür kılıyor?**

“Otomobilimi elden çıkarmak zorunda kalayım” için kaynak kala adını seçmiş. Kalmak fiilinin istek kipi hem P15 hem P21 seçeneklerinde mevcut. BOUN’daki “yemek zorunda kalacağız” için yemek adı yerine ye- eyleminin eylem adı okuması incelenebilir.

“Yüzleşmek zorunda” CALIB kaydında yüz/NOUN + BECOME ve yüzleş/VERB aynı INF_MAK ile bitiyor. Bu komşu farkı, zorunda sözcüğünün dört seçim farkına eklenmedi. Öneriler ajan taslağı.

Sağdaki fiil ile soldaki eylem adını bağlam içinde denetle. Komşu etiketi önerisini ana sözcüğün temsil kararından ayrı tut.

> Ben de , otomobilimi elden çıkarmak zorunda kalayım .

P15 etiketi · kala+Noun+A3sg+Pnon+Nom^DB+Verb+Zero+Pres+A1sg

İncelenecek P15 adayı · kal+Verb+Pos+Opt+A1sg

| P21 adayları | Durum |
|---|---|
| kal/NOUN + CASE_DAT + COP_PRESENT + AGR_1_SING | Diğer aday |
| kal/VERB + TAM_OPT + AGR_1_SING | Bağlam önerisi |
| kala/ADP + COP_PRESENT + AGR_1_SING | Diğer aday |
| kala/NOUN + COP_PRESENT + AGR_1_SING | Kaynak |
| kalay/NOUN + COP_PRESENT + AGR_1_SING | Diğer aday |
| kalay/NOUN + POSS_1_SING | Diğer aday |

Bu konumda üstverideki adayları karşılaştırdık. Bir A3 seçimi atanmadı.

> 4200'e gitmenin tek kötü tarafı bir gün fazladan kaşa ve greyça yemek zorunda kalacağız.

BOUN’da “yemek” için NOUN ve nmod:poss yazılı. “Kaşa ve greyça” nesne olarak okunursa “yemek”in ye- eyleminden adlaşması daha uygun görünüyor. Bu bağlam yorumu kaynak düzeltmesi olarak sayılmadı.

CALIB · ylü ve esnaf ile bir arada yüzleşmek zorunda kalacaktır .

Sol komşu kaynağı · yüz/NOUN + BECOME + INF_MAK

Sol komşu seçimi · yüzleş/VERB + INF_MAK

Bu cümlede “zorunda” seçimi kendi kaynağıyla eşleşiyor.
