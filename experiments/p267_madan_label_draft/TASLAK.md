# P267 · Dört düzeltme önerisi

[Sonuç](SONUC.md) · Aynı yazılışların diğer kullanımları (yerel kayıt) · Dört önerinin verisi (yerel kayıt) · Aday kayıtları (yerel kayıt)

Bu sayfa bir **ajan taslağıdır**. Her öneri yalnız belirtilen TRAIN konumunu kapsıyor. Kaynaktaki hedef ve önerilen çözümleme arşivde zaten bulunan iki farklı aday. Her ikisinde de aynı kök kimliği kullanılıyor. Hiçbir etiket değişmedi.

A fiilden adlaşma ve ayrılmayı, N doğrudan ad çekimini, Z olumsuz zarf-fiili gösteriyor. Dört satırda da öneri A’dan Z’ye geçiş. Konumda eğik çizgiden sonraki sayı kaynak cümlesindeki sıfır tabanlı sözcük dizini. P21 birimi ayrıca gösteriliyor. Parça kimlikleri eski ve önerilen adayların arşiv tanıklarıdır.

## B23 · kaydetmeden

> Yaptığınız değişiklikleri **kaydetmeden** iletişim kutusunu kapatmak için tıklatın.

TRAIN konumu `2.1.1921/2` · P15 kaynak satırı 140910 · P21 birimi 4 · İç eğitim dizini 64644

**Gerekçe** — Komutun sonucu kutunun kapanması. Değişiklikler kayda alınmıyor. Sonraki yönergede işlemler yer değiştiriyor.

**Karşı okuma** — “Kaydetmeden önce kapat” daha sonra kaydetme olanağını açık bırakır. Bu komutun belirleyici yanı kaydı atlaması. B24’te zaman ilişkisi açık.

| Alan | Kayıtlı hedef | Önerilen hedef |
| --- | --- | --- |
| Yüzey parçaları | kaydet + me + den | kaydet + meden |
| Parça kimlikleri | `ZL:12596` + `flE0004` + `hlE0026` | `ZL:12596` + `flE0087` |
| Kaynak çözümlemesi | `kaydet+Verb+Pos^DB+Noun+Inf2+A3sg+Pnon+Abl` | `kaydet+Verb+Pos^DB+Adverb+WithoutHavingDoneSo` |
| P21 tam anahtarı | `["kaydet","VERB",[["VN_MA","NOUN"],["CASE_ABL","-"]],"NOUN"]` | `["kaydet","VERB",[["CONV_MADAN","ADV"]],"ADV"]` |

**Karşılaştırma konumları**

- R080 · İletişim kutusunu **kapatmadan** yaptığınız tüm değişiklikleri kaydetmek için tıklatın. — Kayıt gerçekleşiyor, kutu açık kalıyor. Bu, B23’te atlanan işlemle yapılan işlemin yer değiştirdiği örnek.

- B24 · Veritabanı, bir kaydı **kaydetmeden** önce, yaptığınız değişikliklerin herhangi bir kayıt … — Veritabanı önce geçerliliği denetliyor. Kayıt işlemi bu denetimin zaman sınırı.

- R103 · Bir dosya veya klibin parçalarını özgün kaynaktan **silmeden** gizlemek için kullanılır. — İşlev, parçaları gizlerken özgün kaydı yerinde bırakmak. “Özgün kaynaktan” silme fiilinin tümleci.

Aynı yazılışta öneri dışında kalan konumlar B24.

## R091 · koymadan

> … 4 dilim somonu yapışmaz tavada hiç yağ **koymadan** her bir yüzünü de beşer dakika yüksek …

TRAIN konumu `3.196.87/16` · P15 kaynak satırı 402093 · P21 birimi 32 · İç eğitim dizini 164022

**Gerekçe** — Tarifte somon pişiriliyor. “Hiç yağ” nesnesi ve “her bir yüzünü de beşer dakika” ölçüsü, yağ eklemeden sürdürülen pişirmeyi tarif ediyor.

**Karşı okuma** — Yağın sonraki bir işlemde konulacağı varsayılırsa zaman okuması düşünülebilir. Bu adımda böyle bir sıra verilmiyor. R068’deki “fazla” ise miktarı sınırlar.

| Alan | Kayıtlı hedef | Önerilen hedef |
| --- | --- | --- |
| Yüzey parçaları | koy + ma + dan | koy + madan |
| Parça kimlikleri | `ZL:13893` + `flE0003` + `hlE0025` | `ZL:13893` + `flE0086` |
| Kaynak çözümlemesi | `koy+Verb+Pos^DB+Noun+Inf2+A3sg+Pnon+Abl` | `koy+Verb+Pos^DB+Adverb+WithoutHavingDoneSo` |
| P21 tam anahtarı | `["koy","VERB",[["VN_MA","NOUN"],["CASE_ABL","-"]],"NOUN"]` | `["koy","VERB",[["CONV_MADAN","ADV"]],"ADV"]` |

**Karşılaştırma konumları**

- R092 · Türkiye de yerleşmiş uygulama şirkete sermaye **koymadan** borçlanma yoluyla finansman sağlamaktır. — Finansman borçlanarak, şirkete sermaye koymaksızın sağlanıyor.

- R103 · Bir dosya veya klibin parçalarını özgün kaynaktan **silmeden** gizlemek için kullanılır. — İşlev, parçaları gizlerken özgün kaydı yerinde bırakmak. “Özgün kaynaktan” silme fiilinin tümleci.

- R068 · … için gerekli kontrollerin bir çoğunu fazla para **harcamadan** siz de yapabilirsiniz. — Kontroller yüksek harcama gerektirmiyor. Hiç para harcanmadığı sonucu çıkmaz.

Aynı yazılışta öneri dışında kalan konumlar R092.

## R097 · kıpırdamadan

> Avuçlarını sıkmış, dişleri kenetlenmiş, başı eğik olduğu yerde **kıpırdamadan** duruyordu.

TRAIN konumu `1.2.552/10` · P15 kaynak satırı 13247 · P21 birimi 20 · İç eğitim dizini 5535

**Gerekçe** — Sıkılı avuçlar, kenetlenmiş dişler ve eğik baş aynı anın betimlemesi. Kıpırdamama duruş boyunca sürüyor.

**Karşı okuma** — Kıpırdamadan önce beklemeyi anlatmak mümkün olurdu. Burada bir sonraki hareket veya zaman sınırı gösterilmiyor.

| Alan | Kayıtlı hedef | Önerilen hedef |
| --- | --- | --- |
| Yüzey parçaları | kıpırda + ma + dan | kıpırda + madan |
| Parça kimlikleri | `ZL:13041` + `flE0003` + `hlE0025` | `ZL:13041` + `flE0086` |
| Kaynak çözümlemesi | `kıpırda+Verb+Pos^DB+Noun+Inf2+A3sg+Pnon+Abl` | `kıpırda+Verb+Pos^DB+Adverb+WithoutHavingDoneSo` |
| P21 tam anahtarı | `["kıpırda","VERB",[["VN_MA","NOUN"],["CASE_ABL","-"]],"NOUN"]` | `["kıpırda","VERB",[["CONV_MADAN","ADV"]],"ADV"]` |

**Karşılaştırma konumları**

- R098 · Hiç **kıpırdamadan** Müdür Bey'i dinlemeye koyuldu : - Tek … — Dinlemeye başlarken hiç hareket etmiyor.

- R082 · Geri ve İleri düğmelerini, geçerli pencereyi **kapatmadan** zaten açık olan diğer klasörlerde gezinmek için … — Başka klasörlerde gezinilirken mevcut pencere açık kalıyor.

- R134 · … evi ' tabir edilen yerlerde hiç dışarıya **çıkmadan** aylarca, bazen yıllarca zorunlu ikamet ettirilir … — Aylarca süren ikamete dışarıya hiç çıkmama eşlik ediyor.

Aynı yazılışta öneri dışında kalan konumlar R098.

## R125 · çiğnemeden

> Senin yaşındayken ben de çoğu zaman yemekleri **çiğnemeden** yutardım.

TRAIN konumu `1.9.251/7` · P15 kaynak satırı 58528 · P21 birimi 14 · İç eğitim dizini 27390

**Gerekçe** — “Çoğu zaman” alışkanlığı, “yemekleri” nesneyi gösteriyor. Yutulan lokmada çiğneme işlemi atlanıyor.

**Karşı okuma** — “Çiğnemeden önce” yorumu aynı lokmanın yutulduktan sonra çiğneneceğini düşündürür. Devam cümlesi de işlem atlamayı anlatıyor. İki devam konumu tek cümlede.

| Alan | Kayıtlı hedef | Önerilen hedef |
| --- | --- | --- |
| Yüzey parçaları | çiğne + me + den | çiğne + meden |
| Parça kimlikleri | `ZL:4794` + `flE0004` + `hlE0026` | `ZL:4794` + `flE0087` |
| Kaynak çözümlemesi | `çiğne+Verb+Pos^DB+Noun+Inf2+A3sg+Pnon+Abl` | `çiğne+Verb+Pos^DB+Adverb+WithoutHavingDoneSo` |
| P21 tam anahtarı | `["çiğne","VERB",[["VN_MA","NOUN"],["CASE_ABL","-"]],"NOUN"]` | `["çiğne","VERB",[["CONV_MADAN","ADV"]],"ADV"]` |

**Karşılaştırma konumları**

- R126 · Ve bir erkek çocuğu olarak ' **çiğnemeden** yutanlar ' arasındaydım ama senin lokman kadar … — “Çiğnemeden yutanlar” eylem grubunu adlandırıyor. Çiğneme atlanıyor.

- R127 · … ' arasındaydım ama senin lokman kadar büyüğünü **çiğnemeden** yutanı görmedim. — Büyük lokmayı çiğnemeksizin yutan birinin görülmediği söyleniyor. R126 aynı cümlede.

- R105 · " Ona **sormadan** da cevap verebilirim " dedi Fitzwilliam. … — “Da” soruyu yöneltmenin cevap verebilmek için şart olmadığını vurguluyor.

Aynı yazılışta öneri dışında kalan konumlar R126, R127.

## Önerilerin yanındaki on karşılaştırma

B24 ve R081, bir işlemin zamanı ile atlanması arasındaki farkı gösterir. R080, R103, R105 ve R119 mevcut zarf-fiil tanıklarıdır. B01, B10 ve B16 farklı ad ilişkileri kurar. B07’de doğrudan ad yolu eksiktir. Bu satırlarda yeni hedef yok.

| No | Bağlam | Kayıtlı yol | Karar | Gerekçe |
| --- | --- | --- | --- | --- |
| R080 | İletişim kutusunu **kapatmadan** yaptığınız tüm değişiklikleri kaydetmek için tıklatın. | Z | Zarf-fiili koru | Kayıt gerçekleşiyor, kutu açık kalıyor. Bu, B23’te atlanan işlemle yapılan işlemin yer değiştirdiği örnek. |
| B24 | Veritabanı, bir kaydı **kaydetmeden** önce, yaptığınız değişikliklerin herhangi bir kayıt geçerlilik … | A | Zaman açık | Veritabanı önce geçerliliği denetliyor. Kayıt işlemi bu denetimin zaman sınırı. |
| R081 | Çalışmanızı kaydetmeniz ve bilgisayarı **kapatmadan** önce açık olan programların her birinden çıkmanız gerekir … | Z | Zaman açık | Programlardan çıkış bilgisayarın kapatılmasından önce isteniyor. |
| R103 | Bir dosya veya klibin parçalarını özgün kaynaktan **silmeden** gizlemek için kullanılır. | Z | Zarf-fiili koru | İşlev, parçaları gizlerken özgün kaydı yerinde bırakmak. “Özgün kaynaktan” silme fiilinin tümleci. |
| R105 | " Ona **sormadan** da cevap verebilirim " dedi Fitzwilliam. " | Z | Zarf-fiili koru | “Da” soruyu yöneltmenin cevap verebilmek için şart olmadığını vurguluyor. |
| R119 | İletili gövdelerini karşıdan **yüklemeden** hızlı bir şekilde ileti üstbilgilerini görüntüleyebilme özelliği. | Z | Zarf-fiili koru | Üstbilgi, ileti gövdesi indirilmeden ayrı olarak görüntülenebiliyor. |
| B01 | Bu **görüşmeden** hemen sonra Ahmet Yıldırım, Sinan Engin'i arar … | N | Ad işlevini koru | “Bu” tamamlanmış bir görüşmeyi belirliyor. Telefon araması bu görüşmeden sonra geliyor. Kaynaktaki doğrudan ad N korunuyor. |
| B10 | Hiçbir program ayarı veya veri **dönüştürmeden** etkilenmez. | A | Ad işlevini koru | “Neyden etkilenmez?” sorusunun yanıtı dönüştürme işlemi. Olumsuzluk “etkilenmez” yükleminde. Dönüş kökü ile ettirgenlik korunuyor. |
| B16 | Artan veya azalan **sıralamadan** özel sıralamaya geçmek için, düğmenin seçimini kaldırmak … | A | Ad işlevini koru | Artan veya azalan sıralama başlangıç, özel sıralama varış. “-dan … -a geçmek” iki sıralama türünü bağlıyor. |
| B07 | … ve istemci uygulaması erişim denetimi istediğinde Yetkilendirme Yöneticisi **uygulamadan** başarılı ve başarısız denetimleri üretmesini ister. | A | Doğrudan ad eksik | Yetkilendirme Yöneticisinin bir şey üretmesini istediği yazılım, istemci uygulaması. P15 adaylarında doğrudan uygulama adı bulunuyor. |
