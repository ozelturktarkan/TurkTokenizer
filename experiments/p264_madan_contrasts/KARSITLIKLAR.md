# P264 · Aynı yazılışta karşıt bağlamlar

[Sonuç](SONUC.md) · Doğal örnekler (yerel kayıt) · [Adaylar](YOLLAR.md) · Eşleşmeler (yerel kayıt) · Ajan cümleleri (yerel kayıt)

**D** ile başlayan numaralar doğal TRAIN konumlarını, **Y** ile başlayanlar bu inceleme için yazılan cümleleri gösterir. Çiftler inceleme içindir. Aynı konum birkaç çifte girebilir. Hiçbiri yeni eğitim örneği olarak kullanılmadı.

## Hangi karşılıklar var?

Her hücrede önce doğal örnekler, eğik çizgiden sonra yazılmış taslaklar yer alıyor. Çizgi, ilgili bölümde örnek bulunmadığını gösterir. Bir grubun boş olması o kullanımın Türkçede bulunmadığı anlamına gelmez.

| Biçim | Z · Eylem yok veya koşul | AD · Ad ve ayrılma | T+ · Açık zaman | T0 · Örtük zaman | K · Kalıp | B · Çift okuma |
| --- | --- | --- | --- | --- | --- | --- |
| konuşmadan | D01 / Y01 | D02, D03 / Y02 | D04 / Y03 | — / — | — / — | — / — |
| ödemeden | D05 / Y04 | — / Y06, Y07 | — / Y05 | — / — | — / — | — / — |
| edilmeden | D06 / — | — / Y10 | — / Y08 | — / Y09 | D07 / — | — / — |
| yapmadan | D08, D09, D11, D13, D14, D15 / Y11 | — / Y12 | D10, D12 / — | — / — | — / — | D16 / — |

## 12 ajan cümlesi

Bu cümleler için aday kümesi, aynı yazılışın TRAIN arşivinden alındı. Cümlelere model uygulanmadı. Yorumların hiçbiri doğrulanmış hedef etiketi sayılmıyor. Y06’da özellikle istenen doğrudan ad yolu bulunmuyor. Y07 ve Y10 gibi yapay karşılıklar ayrıca doğallık incelemesi gerektiriyor.

| No | Cümle | İşlev | Yol yorumu | Gerekçe |
| --- | --- | --- | --- | --- |
| Y01 | Ece hiç **konuşmadan** salondan çıktı. | Z | Z | Salondan çıkış sırasında konuşma gerçekleşmiyor. “Hiç” tek başına karar vermiyor. |
| Y02 | Ece uzun bir **konuşmadan** sonra salondan çıktı. | AD | N veya A | “Uzun bir” ile nitelenen ve bitmiş bir konuşma var. Sözlükteki ad güçlü. Fiilden adlaşma da mümkün. |
| Y03 | Ece **konuşmadan** önce notlarını gözden geçirdi. | T+ | Açık | Notlara bakma önce gerçekleşiyor. Ece’nin söz alışından önce veya bir konuşma etkinliğinden önce olabilir. |
| Y04 | Ece son taksiti **ödemeden** mağazadan ayrıldı. | Z | Z | “Son taksiti” nesne, ücreti ödemeksizin ayrılma yorumu güçlü. |
| Y05 | Ece son taksiti **ödemeden** önce hesabına baktı. | T+ | Açık | Taksit yine nesne, ama bakma eylemi ödemeden önceye yerleştirilmiş. Sırf nesne var diye Z seçilemez. |
| Y06 | Banka son **ödemeden** komisyon kesti. | AD | N yok | Son ödeme kesintinin kaynağı. P15’in adayları arasında ödeme adı var. P21’de aynı doğrudan ad yolu yok. Fiilden adlaşma ayrıca tartışılmalı. |
| Y07 | Krediyi erken **ödemeden** doğan masrafı banka karşıladı. | AD | A | Kastedilen, erken ödemenin yol açtığı masraf. “Krediyi” nesne olarak korunuyor. Ödemeksizin de masraf çıkabileceği için bu taslak kesin hedef olamaz. |
| Y08 | Rapor teslim **edilmeden** iki gün önce kurul toplandı. | T+ | Açık | Zaman sınırını “iki gün önce” belirliyor. Komşu sözcük doğrudan “önce” değil. Edilgenlik korunuyor. |
| Y09 | Rapor henüz teslim **edilmeden** kurul çoktan dağılmıştı. | T0 | Açık | “Henüz” ve “çoktan” olayların sırasını destekliyor. Teslimin daha sonra gerçekleşip gerçekleşmediği açık kalıyor. |
| Y10 | Şikâyetler, sürekli takip **edilmeden** açıkça tehdit edilmeye kadar uzanıyordu. | AD | A | Takip edilme ve tehdit edilme bir aralığın iki ucu olarak amaçlandı. “Edilmekten” de beklenebilir. Bu kurgunun doğallığı ayrıca incelenmeli. |
| Y11 | Aşçı tatlı **yapmadan** mutfaktan çıktı. | Z | Z | Tatlı yapılmaksızın çıkma amaçlandı. Zaman okuması bağlama göre mümkün. |
| Y12 | Kursta tatlı **yapmadan** sofra düzenlemeye kadar pek çok beceri öğretiliyor. | AD | A | Tatlı yapma, öğretilen beceriler arasında. “Düzenlemeye kadar” ikinci ucu veriyor. Tatlı yapmanın atlandığı bir işlem dizisi amaçlanmadı. |

## İki tarafı da doğal 9 çift

| Çift | Biçim | Sol | Sağ | Ayrım |
| --- | --- | --- | --- | --- |
| C01 | konuşmadan | D01 · Z | D02 · AD | Aynı yazılışta yürüyüş sırasında konuşmama ile yapılmış bir konuşmadan ders alma karşıtlığı. İkinci durumda A ve N ayrıca ayrılmalı. |
| C02 | konuşmadan | D01 · Z | D03 · AD | “Yaptığı” ve “ötürü” birlikte gerçekleşmiş olayı işaret ediyor. “Hiç” ve yürümek, ilk örnekte gerçekleşmeyen yan eylemi gösteriyor. |
| C03 | konuşmadan | D01 · Z | D04 · T+ | İkisi de kaynakta Z. Açık zaman ilişkisi, “konuşma gerçekleşmedi” anlamıyla özdeş tutulamaz. |
| C04 | değişmeden | D17 · Z | D20 · AD | Aynı iki aday, aynı eğitim hedefi. Birinde özellikler korunuyor, diğerinde değişme bir neden. Ayrım için doğrudan ad kökü varsaymak gerekmiyor. |
| C05 | değişmeden | D18 · Z | D20 · AD | İlkinde şablonun aynı kalması isteniyor. İkincisinde kaynaklanma ilişkisi ve eş görevli “gelişme” var. |
| C06 | değişmeden | D19 · Z | D20 · AD | Değişimin derecesi ile olgunun adı karşılaştırılıyor. “Kal-” fiiline bağlı tek bir ipucu bu çifti kapsamaz. |
| C07 | edilmeden | D06 · Z | D07 · K | Fark edilmeksizin yaşamak ile mevsim gözetmeme kalıbı. İki adayda da et kökü ve edilgen çatı korunuyor. |
| C08 | yapmadan | D11 · Z | D10 · T+ | Uyarı yapılmaması ile değişiklikten önce yedekleme. İki örnek aynı belgeden geliyor. Bağımsız kanıt sayma. |
| C09 | yapmadan | D13 · Z | D16 · B | İşlem atlanabilir. Yapım ve satış örneğinde hem zaman hem eksik eylem okunabiliyor. İkincisi açık kalmalı. |

## Doğal örnek ile yazılmış karşılık içeren 5 çift

| Çift | Biçim | Sol | Sağ | Ayrım |
| --- | --- | --- | --- | --- |
| C13 | ödemeden | D05 · Z | Y06 · AD | Birinde ücret ödenmiyor. Diğerinde bir ödeme, kesintinin kaynağı. İkinci anlamı doğrudan ödeme adıyla gösterecek P21 yolu yok. |
| C15 | ödemeden | D05 · Z | Y07 · AD | İşlem yapılmaksızın rezervasyon ile erken ödeme sonucu doğan masraf karşılaştırılıyor. İkinci örneğin başka okuması da var. |
| C16 | edilmeden | D06 · Z | Y08 · T+ | Aynı edilgen yapı korunuyor. Olay yokluğu ile açık zaman ilişkisi ayrılıyor. Ölçü öbeği araya girebiliyor. |
| C18 | edilmeden | D06 · Z | Y10 · AD | Edilgenlik korunuyor. İkinci örnekte izlenme bir aralığın başlangıcı olarak tasarlandı. Doğallığı zayıf olduğundan dil incelemesi gerektiriyor. |
| C19 | yapmadan | D13 · Z | Y12 · AD | Birinde işlem atlanabiliyor. Diğerinde ilk eylem bir beceri dizisine dahil. Aralık okuması yalnız ajan örneğinde. |

## İki tarafı da yazılmış 6 çift

| Çift | Biçim | Sol | Sağ | Ayrım |
| --- | --- | --- | --- | --- |
| C10 | konuşmadan | Y01 · Z | Y02 · AD | Çıkan kişi ve yüklem sabit. Birinde konuşma gerçekleşmiyor, diğerinde bitmiş bir konuşma var. |
| C11 | konuşmadan | Y01 · Z | Y03 · T+ | Konuşmamak ile konuşma öncesindeki zaman karşılaştırılıyor. |
| C12 | konuşmadan | Y02 · AD | Y03 · T+ | Nitelenmiş, bitmiş bir olay ile gerçekleşme sırası arasındaki ayrım. “Sonra” ve “önce” tek başlarına etiket vermiyor. |
| C14 | ödemeden | Y04 · Z | Y05 · T+ | “Son taksiti” iki cümlede de nesne. Birinde ödeme yapılmadı, diğerinde hesaba ne zaman bakıldığı anlatılıyor. |
| C17 | edilmeden | Y08 · T+ | Y09 · T0 | İki cümlede de “rapor teslim edilmeden” aynı. Ölçülü açık zaman ile örtük zaman karşılaştırılıyor. İkisi de kesin yol etiketine kapalı. |
| C20 | yapmadan | Y11 · Z | Y12 · AD | “Tatlı yapmadan” iki tarafta aynı. İlkinde işlem atlanıyor, ikincisinde öğretilen beceriler arasında. İki cümle de taslak. |

## Doğal tanık ararken

“Edilmeden” ve “yapmadan” için doğal bir adlaşma karşılığı bulmak öncelikli. Aralık bildiren Y10 ve Y12’de amaçlanan anlamı cümleyi yazan kişi biliyor. Okurun kendiliğinden aynı yorumu yapacağı henüz gösterilmedi. Bu boşluğu koru. Yeni tanık bulunamazsa bu iki örneği doğrulanmış adlaşma sayma.
