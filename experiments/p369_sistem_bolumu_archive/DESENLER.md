# P369 · Bölüm adı ve belirtili nesne

[Sonuç](SONUC.md) · [İnceleme](SONUC.md) · Bağlar (yerel kayıt) · [Kaynaklar](KAYNAKLAR.md)

17 Aralık 2026 · D850–D859 · Ajan taslağı

## D850 · Üç “bölümü”, iki görev

[İnceleme](SONUC.md) · 3 konum

**Aynı yazım ve aynı kaynak işareti neden iki ayrı yorum alıyor?**

İki bölüm adı sürücünün türünü bildiriyor. Üçüncü bölüm, programların veya pencerelerin kullandığı nesne. İlk iki konum için POSS_3_SING önerildi. Sonuncuda CASE_ACC korundu.

İlk iki hedef aynı cümlede iki ayrı sözcük. Üç hedef de iç eğitimde. Sayımlar model tahmini içermiyor.

Önce veya bağlacının iki yanındaki öbekleri ve ortak yüklemi belirle. Sonra tamlama ve nesne adaylarını karşılaştır.

| Konum | Öbek | Görev | İşaretli dizin | Tercih |
|---|---|---|---|---|
| 2.1.1195/3 | sistem bölümü | Koşulda ilk ad tamlaması | 253564 | 253565 |
| 2.1.1195/6 | önyükleme bölümü | Koşulda ikinci ad tamlaması | 253570 | 253571 |
| 2.1.1197/1 | O bölümü veya sürücüyü | Kullanan sıfat-fiilinin nesnesi | 253630 | 253630 |

## D851 · Sistem bölümü

[İnceleme](SONUC.md) · 63 konum

**“Sürücü bir sistem bölümü ise” hangi soruyu yanıtlıyor?**

Sürücünün türü soruluyor. Sistem, bölüm adını sınıflandırıyor. Bölüm-ü belirtisiz ad tamlamasının yalın tamlananı.

“Bir” sözcüğü burada “sistem”den önce geliyor. Önceki “bir bölümü” kayıtlarındaki doğrudan komşuluk yok.

Koşulda her seçeneği tek başına okuyarak ortak ek fiilin hangi adlara bağlandığını denetle.

### 2.1.1195/3 · Koşulda ilk ad tamlaması

> Sürücü bir sistem [bölümü] veya önyükleme bölümü ise o sürücünün harfini değiştiremezsiniz .

**Sürücü ne ise? Bir sistem bölümü ise.**

Sistem, bölümün türünü belirtiyor. “Sürücü bir sistem bölümü ise” koşulu, ikinci seçenek çıkarılınca da anlamını koruyor. Değiştirilemeyen şey sürücünün harfi. Bölüm-ü bu koşuldaki belirtisiz ad tamlamasının tamlananı.

“Bir” tek başına ekin görevini belirlemez. İlk tamlamanın başında bulunuyor. İkinci seçeneği de kapsayıp kapsamadığına karar vermek gerekmiyor.

| Öge | Görev |
|---|---|
| Sürücü | koşulun öznesi |
| bir sistem bölümü | sürücünün türü için ilk seçenek |
| veya | iki adı bağlayan bağlaç |
| önyükleme bölümü | sürücünün türü için ikinci seçenek |
| ise | iki seçeneği kapsayan ek fiil, koşul |
| o sürücünün harfini | ana cümlenin belirtili nesnesi |
| değiştiremezsiniz | ana yüklem |
| . | nokta |

| Öge | Bağlandığı sözcük | İlişki | Yorum |
|---|---|---|---|
| sistem | bölümü | belirtisiz ad tamlaması | Sistem, bölümün türünü bildiriyor. |
| önyükleme | bölümü | belirtisiz ad tamlaması | Önyükleme, bölümün işlevini bildiriyor. |
| bölümü | bölümü | veya ile eşgüdüm | İki bölüm adı koşulda aynı görevi taşıyor. |
| bölümü | ise | koşulun ilk seçeneği | İlk bölüm adına da ise bağlanıyor. |
| bölümü | ise | koşulun ikinci seçeneği | İse ikinci adın hemen sağında. |
| Sürücü | ise | özne | Koşul sürücünün türüyle ilgili. |
| sürücünün | harfini | ilgi ve iyelik | O sürücünün harfi. |
| harfini | değiştiremezsiniz | belirtili nesne | Değiştirilemeyen şey harf. Harf-i-ni hem iyelik hem belirtme taşıyor. |

## D852 · Önyükleme bölümü

[İnceleme](SONUC.md) · 13 konum

**Önyükleme için hangi adaylar bu öbekte ad görevi üstlenebilir?**

P21’de önyükleme sözlük adı, önyükle-me eylem adı ve olumsuz emir var. İlk ikisi bölüm adını sınıflandırabilir. P15 eylem adını seçmiş.

Önyükleme sözcüğünün iki ad okuması arasında yeni seçim önerilmedi. İkisinde de bölüm-ü tamlama eki taşıyor.

Tamlayan için birden çok ad okuması kaldığında tamlananın görevi ayrıca çözülebilir.

### 2.1.1195/6 · Koşulda ikinci ad tamlaması

> Sürücü bir sistem bölümü veya önyükleme [bölümü] ise o sürücünün harfini değiştiremezsiniz .

**Veya bağlacının ikinci seçeneği ne? Önyükleme bölümü.**

“Sürücü önyükleme bölümü ise” aynı koşulun ikinci okuması. Önyükleme ad görevinde, bölüm-ü tamlanan. “İse” iki bölüm adına ortak. Bu koşulda nesne alacak geçişli bir eylem yok.

P21 hem sözlük adı önyükleme hem de önyükle-me eylem adı sunuyor. İkisi de tamlayan olabilir. Kaynağın eylem adı çözümünü korudum. Olumsuz emir okuması bu öbekle uyuşmuyor.

| Önyükleme adayı | Parçalar | ID | Bağlam |
|---|---|---|---|
| önyükleme/NOUN → NOUN | önyükleme | 91704 | Sözlük adı |
| önyükle/VERB + POLARITY_NEG + TAM_IMP + AGR_2_SING → VERB | önyükle + me + ∅ + ∅ | 91710 + 223891 + 224146 + 223829 | Olumsuz emir |
| önyükle/VERB + VN_MA → NOUN | önyükle + me | 91710 + 223153 | P15 eylem adı |

## D853 · İse ve harfini

[İnceleme](SONUC.md) · 26 konum

**Neyi değiştiremezsiniz?**

“O sürücünün harfini” ana yüklemin belirtili nesnesi. Sürücü-nün ilgi, harf-i-ni iyelik ve belirtme taşıyor. İki bölüm adı koşulun içinde kalıyor.

Sondaki geçişli yüklemi koşul içindeki tüm adlara bağlamak iki yanlış nesne çıkarır.

Ek fiilin işaretlediği koşulun sınırını ve ana yüklemin kendi nesnesini birlikte ara.

| Sözcük | Kaynak anahtarı | P21 parçaları | ID |
|---|---|---|---|
| ise | i/VERB + TAM_COND + AGR_3_SING → VERB | i + se + ∅ | 74472 + 224259 + 223729 |
| sürücünün | sürücü/NOUN + CASE_GEN → NOUN | sürücü + nün | 55614 + 223554 |
| harfini | harf/NOUN + POSS_3_SING + CASE_ACC → NOUN | harf + i + ni | 220950 + 224055 + 223472 |
| değiştiremezsiniz | değiş/VERB + VOICE_CAUS + ABILITY + POLARITY_NEG + TAM_AOR + AGR_2_PLUR → VERB | değiş + tir + e + me + z + siniz | 168827 + 223033 + 224018 + 223891 + 224271 + 223792 |

## D854 · Bölüm veya sürücü → bölümü veya sürücüyü

[İnceleme](SONUC.md) · 28 konum

**Yan yana iki cümlede aynı iki adın görevi nasıl değişiyor?**

Önce “bölüm veya sürücü kullanımda olabilir” deniyor. İki ad da özne öbeğinde yalın. Sonraki cümlede bölüm-ü ile sürücü-y-ü, kullan-an sıfat-fiilinin nesneleri.

Önceki cümlede “değiştirmeye çalıştığınız” bu adları niteliyor. Adların ana cümledeki durumunu “kullanımda olabilir” ile kurdukları bağ gösteriyor.

Göndergeyi izlerken her cümlenin durum ekini kendi yüklemine göre yorumla.

> Bir hata iletisi alırsanız , değiştirmeye çalıştığınız [bölüm] veya sürücü kullanımda olabilir .

> O [bölümü] veya sürücüyü kullanan tüm programları veya pencereleri kapatın , ardından tekrar deneyin .

| Konum | Yazım | Kaynak anahtarı | Parçalar | ID |
|---|---|---|---|---|
| 2.1.1196/7 | bölüm | bölüm/NOUN → NOUN | bölüm | 104664 |
| 2.1.1196/9 | sürücü | sürücü/NOUN → NOUN | sürücü | 55614 |
| 2.1.1197/1 | bölümü | bölüm/NOUN + CASE_ACC → NOUN | bölüm + ü | 104664 + 223454 |
| 2.1.1197/3 | sürücüyü | sürücü/NOUN + CASE_ACC → NOUN | sürücü + yü | 55614 + 223466 |

## D855 · Kullanan ve kapatın

[İnceleme](SONUC.md) · 59 konum

**Neyi kullanıyorlar, neyi kapatın?**

İlk veya bölüm ile sürücüyü, ikincisi programlar ile pencereleri bağlıyor. İlk ikiliyi kullanan, ikinci ikiliyi kapatın yönetiyor.

“O” işaret sözcüğünün kapsamı tek başına ekin görevini belirlemiyor. Sürücüyü üzerindeki açık belirtme ve geçişli kullan- birlikte kanıt sağlıyor.

Birden çok veya varsa her bağlaç için ayrı bir ilişki kur. Fiilimsinin nesnesini koru.

### 2.1.1197/1 · Kullanan sıfat-fiilinin nesnesi

> O [bölümü] veya sürücüyü kullanan tüm programları veya pencereleri kapatın , ardından tekrar deneyin .

**Programlar veya pencereler neyi kullanıyor? O bölümü veya sürücüyü.**

Önceki cümledeki “bölüm veya sürücü” ikilisini burada programlar ya da pencereler kullanıyor. Sürücü-y-ü üzerindeki belirtme eki ve kullan-an sıfat-fiili, bölüm-ü üzerindeki belirtme ekini destekliyor. Kapatılacak öğeler programlar veya pencereler.

“O” önceki cümleye işaret ediyor. İkinci ada da uzanması veya yalnız ilk adı belirlemesi belirtme kararını değiştirmiyor. İyelikle kurulan bir tamlama nesne olsaydı “sistem bölümünü” gibi bir biçim beklenirdi.

| Öge | Görev |
|---|---|
| O bölümü | kullanan için ilk nesne |
| veya | kullanılan iki şeyi bağlayan bağlaç |
| sürücüyü | kullanan için ikinci nesne |
| kullanan | nesne alan sıfat-fiil |
| tüm programları | kapatın için ilk nesnenin başı ve tüm belirleyicisi |
| veya | kapatılacak iki şeyi bağlayan bağlaç |
| pencereleri | kapatın için ikinci nesnenin başı |
| kapatın | ilk emir |
| , | virgül |
| ardından tekrar deneyin | sonraki yönerge |
| . | nokta |

| Öge | Bağlandığı sözcük | İlişki | Yorum |
|---|---|---|---|
| O | bölümü | işaret | Önceki bölüm anılıyor. |
| bölümü | sürücüyü | ilk veya | Bölüm ile sürücü aynı eylemin nesneleri. |
| bölümü | kullanan | belirtili nesne | Bölümü kullanan. |
| sürücüyü | kullanan | belirtili nesne | Sürücüyü kullanan. |
| kullanan | programları | sıfat-fiil | Kullanan öbeği kapatılacak grubu niteliyor. |
| programları | pencereleri | ikinci veya | Programlar ve pencereler kapatma seçenekleri. |
| programları | kapatın | belirtili nesne | Programları kapatın. |
| pencereleri | kapatın | belirtili nesne | Pencereleri kapatın. |

## D856 · Sistem ve önyükleme komşuluğu

[İnceleme](SONUC.md) · 45 konum

**Tamlayan aynı kaldığında sağdaki biçim de aynı mı?**

TRAIN’de sistem veya önyükleme sözcüğünün hemen ardından bölüm ile başlayan dört yazım var. İkisi hedef. Diğerleri “önyükleme bölümlerini” ve “sistem bölümleri”.

İki çoğul biçim karşılaştırma için saklandı. Kaynak işaretleri P369’da incelenen üç adrese eklenmedi.

Tamlama görevini ve bütün öbeğin alabileceği durum ekini ayrı ayrı incele.

| Konum | Yakın bağlam | P15 etiketi | Kapsam |
|---|---|---|---|
| 2.1.473/4 | sistemi veya önyükleme bölümlerini genişletemezsiniz . | bölüm+Noun+A3pl+P3sg+Acc | Karşılaştırma |
| 2.1.508/4 | önyükleme veya sistem bölümleri içermiyorsa , birimi | bölüm+Noun+A3pl+Pnon+Acc | Karşılaştırma |
| 2.1.1195/3 | Sürücü bir sistem bölümü veya önyükleme bölümü | bölüm+Noun+A3sg+Pnon+Acc | Hedef |
| 2.1.1195/6 | bölümü veya önyükleme bölümü ise o sürücünün | bölüm+Noun+A3sg+Pnon+Acc | Hedef |

## D857 · Bölüm ile başlayan yazımdan sonra veya

[İnceleme](SONUC.md) · 94 konum

**Bölüm sözcüğünün hemen sağında veya bulunması yeterli mi?**

Altı konumda bu komşuluk var. İki hedefin birinde bölüm adı, diğerinde belirtili nesne var. Aradaki cümle ise yalın özneyi gösteriyor.

Üç çoğul örneğin etiketi için yeni karar verilmedi. Altı konumun tümü geliştirme verisi.

Eş görevli ögelerin biçimini, ortak yüklemi ve durum ekini birlikte değerlendir.

| Konum | Yakın bağlam | P15 etiketi | Kapsam |
|---|---|---|---|
| 2.1.517/8 | birimler ( birincil bölümler veya mantıksal sürücüler | bölüm+Noun+A3pl+Pnon+Nom | Karşılaştırma |
| 2.1.518/12 | olan tüm disk bölümleri veya mantıksal sürücüler | bölüm+Noun+A3pl+Pnon+Acc | Karşılaştırma |
| 2.1.1195/3 | Sürücü bir sistem bölümü veya önyükleme bölümü | bölüm+Noun+A3sg+Pnon+Acc | Hedef |
| 2.1.1196/7 | , değiştirmeye çalıştığınız bölüm veya sürücü kullanımda | bölüm+Noun+A3sg+Pnon+Nom | Karşılaştırma |
| 2.1.1197/1 | O bölümü veya sürücüyü kullanan | bölüm+Noun+A3sg+Pnon+Acc | Hedef |
| 2.1.6140/7 | bölümleri , genişletilmiş bölümleri veya mantıksal sürücüleri | bölüm+Noun+A3pl+Pnon+Acc | Karşılaştırma |

## D858 · P366–P369 toplamı

[İnceleme](SONUC.md) · 1090 konum

**53 konumun kaçı incelendi?**

26 konum, 25 cümle kaydı, 23 farklı metin. 12 üçüncü tekil iyelik önerisi ve 14 belirtme koruması var. 27 konum açık.

P369’a ait iki yeni öneri aynı cümleden. Diğer 23 konum önceki aşamalardan geliyor. Sabit açık liste ayrı tutuldu.

Her adresi bir kez say. Aynı cümledeki iki hedeften gelen kararları iki bağımsız cümle gibi yorumlama.

| Aday | ID dizisi | İlk iki konum | Son konum |
|---|---|---|---|
| ["bölüm","NOUN",[["CASE_ACC","-"]],"NOUN"] | 104664 + 223454 | Koşul içinde bu adı belirtili nesne olarak yöneten bir eylem bulunmuyor. | Kullanan sözcüğünün nesnesi. Sürücüyü ile eş görevli. |
| ["bölüm","NOUN",[["POSS_3_SING","-"]],"NOUN"] | 104664 + 224060 | Bölüm adının tamlama eki. Yalın durumda. | Bu okuma tek başına kullanan için gereken belirtme ekini içermiyor. |
| ["bölü","NOUN",[["POSS_1_SING","-"],["CASE_ACC","-"]],"NOUN"] | 104556 + 224038 + 223454 | Bölü kökünü ve birinci tekil iyeliği destekleyen bağlam yok. | Bölü kökünü ve birinci tekil iyeliği destekleyen bağlam yok. |

| Konum | Yakın bağlam | Aşama |
|---|---|---|
| 1.10.31/2 | Evin o bölümü kimsenin uğradığı bir | P370 için |
| 1.15.137/23 | dürüst kestiremediği bu bölümü hareketlendirmenin imkansız derecede | P370 için |
| 1.15.138/2 | Gövdesinin alt bölümü yerinden oynamıyordu . | Karşılaştırma |
| 1.17.38/1 | İlk bölümü 1865'te çıkan Harp | Karşılaştırma |
| 2.1.93/3 | Aşağı inin ve bölümü genişletmek için Klasörler | Karşılaştırma |
| 2.1.470/11 | bulunması ve odaklanılan bölümü izlemesi ( bölüme | Karşılaştırma |
| 2.1.1195/3 | Sürücü bir sistem bölümü veya önyükleme bölümü | P369 |
| 2.1.1195/6 | bölümü veya önyükleme bölümü ise o sürücünün | P369 |
| 2.1.1197/1 | O bölümü veya sürücüyü kullanan | P369 |
| 2.1.1541/24 | seyrederek geçirdikleri gün bölümü . | Karşılaştırma |
| 2.1.1855/14 | bilgisayar belleğinin bir bölümü . | P366 |
| 2.1.2004/3 | Denetim ilkenizin bir bölümü olarak nesnelere erişimi | P366 |
| 2.1.2939/21 | içeren herhangi bir bölümü silemezsiniz . | P367 |
| 2.1.3026/7 | alan içeriğin bir bölümü bazı diller için | P366 |
| 2.1.3760/2 | Sayının kesirli bölümü saattir . | Karşılaştırma |
| 2.1.3762/8 | ve tam sayı bölümü yoksa , yalnızca | Karşılaştırma |
| 2.1.4139/10 | Ekran İpucu'nun bir bölümü olarak gösterir . | P366 |
| 2.1.4196/6 | veri alanlarını içeren bölümü . | Karşılaştırma |
| 2.1.4364/6 | ayrıntı alanlarını içeren bölümü . | Karşılaştırma |
| 2.1.4926/12 | için varolan bir bölümü küçülterek veya silerek | P367 |
| 2.1.4997/12 | alan eklemek istediğiniz bölümü seçin ( bölümler | Karşılaştırma |
| 2.1.4998/3 | Alanı koymak istediğiniz bölümü seçerken Ekle kullanılamaz | Karşılaştırma |
| 2.1.6120/23 | oluşturmak üzere varolan bölümü birimin sonundan daraltabilirsiniz | P368 |
| 2.1.6121/1 | Bir bölümü daralttığınızda , yeni | P367 |
| 2.1.6122/0 | Bölümü daraltmak için diski | P368 |
| 2.1.6123/25 | bölümse ) , bölümü daraltma işlemi verilere | P368 |
| 2.1.6124/1 | Bir bölümü daralttığınızda , taşınamayan | P367 |
| 2.1.6125/0 | Bölümü daha fazla daraltmanız | P368 |
| 2.1.6126/14 | çok fazlaysa , bölümü daraltamazsınız . | P368 |
| 2.1.6133/23 | oluşturmak üzere varolan bölümü birimin sonundan daraltabilirsiniz | P368 |
| 2.1.6135/1 | Bir bölümü daralttığınızda , taşınamayan | P367 |
| 2.1.6136/0 | Bölümü daha fazla daraltmanız | P368 |
| 3.11.16/5 | 200 milyon dolarlık bölümü " soft loan | Karşılaştırma |
| 3.14.1/25 | Lisesi'ne girerek Fen bölümü öğretmeni Nurettin Yaman | Karşılaştırma |
| 3.23.10/6 | Dili ve Edebiyatı Bölümü Başkanı Prof. Talat | Karşılaştırma |
| 3.35.25/18 | Forest adlı iki bölümü bulunuyor . | Karşılaştırma |
| 3.35.26/1 | Predetor bölümü iki milyon litre | Karşılaştırma |
| 3.36.13/3 | 52 odalık apart bölümü var . | Karşılaştırma |
| 3.36.42/2 | Mekanın kapalı bölümü 80 kişilik . | Karşılaştırma |
| 3.70.35/7 | Güzellikleri şiirinden bir bölümü buraya zevkle alıyorum | P367 |
| 3.95.5/24 | Planlama ve görev bölümü Eylemin gerçekleştirilmesi : | Karşılaştırma |
| 3.97.36/15 | " sonuç " bölümü de özetle şöyle | Karşılaştırma |
| 3.129.23/16 | gerek , bu bölümü iç sayfalarında gizleyerek | P370 için |
| 3.131.11/5 | yaş aldıkça deli bölümü azalıyor , akıllanıyorsunuz | Karşılaştırma |
| 3.149.21/4 | ayrı bir fileli bölümü bulunan çantalar en | Karşılaştırma |
| 3.171.27/8 | hatırı sayılır bir bölümü açıklanamayan sebeplerle havaya | P367 |
| 3.171.29/2 | Bunun bir bölümü hırsızlık olaylarından kaynaklanıyor | P366 |
| 3.171.30/4 | asıl büyük bir bölümü kasiyer ve barkod | P367 |
| 3.232.13/4 | , gördüklerimizin bir bölümü . | P366 |
| 3.287.30/3 | Boğaziçi Üniversitesi Psikoloji Bölümü mezunu olan Sungur | Karşılaştırma |
| 3.316.34/11 | fiyatlı ürünleri bulacağınız bölümü ezbere bilirsiniz. b. | Karşılaştırma |
| 3.352.2/2 | Bankacıların bir bölümü , IMF çapasının | P366 |
| 3.352.6/4 | düşünen bankacıların bir bölümü gelecek yıl kesilecek | P366 |

Eğitim işaretleri (yerel kayıt) · Anahtar sayımları (yerel kayıt)

## D859 · Evin o bölümü ve iki bu bölümü

[İnceleme](SONUC.md) · 67 konum

**İşaret sözcüğünün öncesindeki tamlayan ve sonrasındaki eylem ne gösteriyor?**

“O bölümü veya sürücüyü” dışında o, bu veya şu sözcüğünden hemen sonra gelen üç bölümü kaldı. Birinde Evin, diğerlerinde hareketlendirmenin ve gizleyerek vermeyi öbekleri dikkat çekiyor.

Üçü de iç eğitimde. P369’da bu üç kayıt için yeni karar verilmedi.

İşaret sözcüğünün öncesinde ilgi eki, sonrasında nesne alan bir eylem ara. İki bağı ayrı ayrı sınamayı sürdür.

| Konum | Yakın bağlam | Kaynak |
|---|---|---|
| 1.10.31/2 | Evin o bölümü kimsenin uğradığı bir | bölüm+Noun+A3sg+Pnon+Acc |
| 1.15.137/23 | dürüst kestiremediği bu bölümü hareketlendirmenin imkansız derecede | bölüm+Noun+A3sg+Pnon+Acc |
| 3.129.23/16 | gerek , bu bölümü iç sayfalarında gizleyerek | bölüm+Noun+A3sg+Pnon+Acc |

P370 için hazırlanan üç konum (yerel kayıt)
