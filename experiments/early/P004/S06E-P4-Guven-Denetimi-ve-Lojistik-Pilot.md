# P4 güven denetimi — eleştirilerin karşılaştırmalı sınaması

9 Eylül 2026 · Donmuş HR_0.25 · Küçük lojistik güven modeli pilotu

**Sonuç:** Tek gruplu adaylar bu havuzda rakipli adaylardan daha az hata yapıyor. Bunları topluca reddetmek hem kapsamı hem kalan kararların doğruluğunu düşürüyor. Buna karşılık mevcut sinyallerden öğrenen küçük bir model, doğru ve yanlış kararları yalnız marja göre daha iyi ayırabiliyor. Genel sözcük doğruluğu değişmedi; %92 doğrulukta %92 kapsam hedefi sağlanmadı.

**1. Dört eleştiriye ölçümle yanıt**

| Eleştiri | Denetim sonucu | Karar |
|---|---|---|
| 78/695 kıyas olmadan yorumlanamaz. | Aynı A2 uygunluk koşullarındaki rakipli grup 232/1198 lemma+tür hatası yapıyor. | Haklı düzeltme: tek gruplu grup göreli olarak daha başarılı. Önceki risk yorumumu bu karşılaştırmayla daraltıyorum. |
| Marj yokluğu, bütün sinyallerin yokluğu değildir. | Başlık puanı, analiz maliyeti, tür ve yapı bilgileri mevcut. Ham max-marjinal ise sözcük puanı değil, en iyi blok puanı. | Sinyalleri ayrı denedik; her puanın anlamı ve hedefi ayrıldı. |
| Önce küçük lojistik model denenmeli. | 512 TRAIN cümlesinde beş özellik kolu ve dört doğruluk hedefi için 20 küçük model eğitildi. | Yararlı bir pilot; lojistik model de ayrı öğrenilmiş bir güven/hata tahmincisidir. |
| None geçiyorsa doğrudan kod hatasıdır. | Kodda açıkça yazılmış, eski davranışla tutarlı bir rakipsiz-grup kabulü var; kalibre olasılık iddiası yok. | Davranış kesin; bunun istenen kabul politikası olup olmadığı ayrıca değerlendirilir. Otomatik ve toplu ret doğru onarım değil. |

**2. Aynı havuzda tek grup ve rakipli grup**

Bu tablolar yalnız eski morfolojik uygunluk kapısını geçen sözcükleri kapsar. “Tek grup”, hem lemma hem sabit özellik şemasında tek grup bulunması demektir; mutlaka tek morfolojik analiz demek değildir. CALIB’deki 695 sözcüğün 677 tanesinde gerçekten tek analiz, 18 tanesinde aynı gruplara ait birden çok analiz var.

| Havuz / ölçüt | Tek grupta yanlış | Tek grup hata oranı | Rakipli grupta yanlış | Rakipli hata oranı |
|---|---:|---:|---:|---:|
| DEV · İç analiz lemma+tür | 113/1186 | %9,53 | 396/2260 | %17,52 |
| DEV · İç analiz + ölçülen özellikler | 129/1186 | %10,88 | 473/2260 | %20,93 |
| DEV · Son çıktı lemma+tür | 77/1186 | %6,49 | 292/2260 | %12,92 |
| DEV · Son çıktı + ölçülen özellikler | 93/1186 | %7,84 | 379/2260 | %16,77 |
| CALIB · İç analiz lemma+tür | 78/695 | %11,22 | 232/1198 | %19,37 |
| CALIB · İç analiz + ölçülen özellikler | 92/695 | %13,24 | 273/1198 | %22,79 |
| CALIB · Son çıktı lemma+tür | 38/695 | %5,47 | 180/1198 | %15,03 |
| CALIB · Son çıktı + ölçülen özellikler | 56/695 | %8,06 | 257/1198 | %21,45 |

CALIB’de kaynak yorumu çözülemeyen 4 tek gruplu ve 29 rakipli sözcük bu eski sözleşmede uyuşmazlık sayılıyor. Bunlar kesin dilbilgisi hatası ilan edilmemeli. Gruplar arasındaki fark gözlemseldir; tek grup olmanın nedensel etkisi değildir.

Tek gruptaki, kaynağı çözülebilen 74 iç analiz lemma+tür uyuşmazlığının tamamında bu iç analiz ölçütüne uyan aday bulunmuyor. Bu grubu yalnız rakipler arası marjla düzeltmek mümkün değil. Bu bulgu iç analiz sözleşmesine aittir; son çıktı başlığında uygun bir görünüm bulunamayacağı anlamına gelmez.

Belge bazında 1.000 yeniden örneklemeli denetimde CALIB lemma+tür hata farkı (tek grup eksi rakipli) için %95 yüzdelik aralık **%-15,22 – %-6,24**. Eksi değerler tek grupta daha düşük hata demektir. Sonuç sözcükleri bağımsız kabul eden tek bir yüzdeden ibaret bırakılmadı.

**3. None kapısını kapatmak ne yapıyor?**

`a2_accept` ve canlı `apply_a2`, diğer uygunluk koşulları sağlandığında marj None ise ilgili eşik kontrolünü geçiriyor. Bu bir exception veya gizli sayısal sonsuzluk ataması değil; açık bir politika. `decisions_s06e.layer` aynı zamanda `calibrated_probability=None` ve `linguistic_certainty=NOT_ESTABLISHED` yayımlıyor.

| CALIB politikası | Kabul | Tüm 2.266 sözcükte kapsam | İç analiz+özellik doğruluğu | Son çıktı+özellik doğruluğu |
|---|---:|---:|---:|---:|
| Mevcut uygunluk + sıfır ek eşik | 1893 | %83,54 | %80,72 | %83,47 |
| Buna ek olarak bütün tek grupluları reddet | 1198 | %52,87 | %77,21 | %78,55 |

Toplu ret, 92 iç analiz/özellik uyuşmazlığını dışarı çıkarırken **603 doğru iç analiz/özellik kararını da** dışarı çıkarıyor. Son çıktı tarafında 56 uyuşmazlığa karşı 639 doğru karar kaybediliyor. Bu nedenle sadece `None → reject` değişikliğini üretime uygulamadım.

Kaynaklar: [a123_measurement.py](../shared/a123_measurement.py), [s06e_a123.py](../shared/s06e_a123.py), [decisions_s06e.py](../shared/decisions_s06e.py). Altı kontrol; None/uygunluk ayrımı, eksik ile sıfır marj ayrımı, sayısal türev, skor eşitlikleri, TRAIN ölçekleyicisi ve eşik örnek sayısını doğruladı.

**4. Mutlak puan hangi puan?**

CALIB’de A2’ye uygun 1.893 sözcüğün tamamında seçilen adayın max-marjinali, ait olduğu blok çözümünün toplam puanına eşit. Aynı bloktaki sözcükler bu puanı paylaşabiliyor. Dolayısıyla yüksek/düşük değeri doğrudan tek sözcüğün sözlük veya ek yolu kalitesi diye okumak yanlış olur. Kod: [decoder_s06e.py](../shared/decoder_s06e.py).

| Tek gruplu, referansı çözülen 691 sözcükte sinyal | İç analiz+özellik için AUROC | Son çıktı+özellik için AUROC |
|---|---:|---:|
| Ham blok puanı | 0,4931 | 0,4820 |
| Blok puanı / blok token sayısı | 0,6181 | 0,5778 |
| Çıktı başlığı puanı | 0,3906 | 0,6874 |
| Morfolojik analiz maliyeti | 0,4438 | 0,5913 |

AUROC burada “yüksek değer doğruyu gösterir” yönünde hesaplandı: 0,5 ayırt etmeme, 1 kusursuz ayrım; 0,5 altı ters yöndeki ilişkiye işaret edebilir. Maliyet için düşük değer daha iyi olabileceğinden tabloyu bütün sütunlarda pozitif ilişki beklentisiyle okumamak gerekir. AUROC doğruluk yüzdesi değildir. Ham blok puanı tek başına güçlü ayrım göstermiyor; başlık puanı son çıktı için daha yararlı görünüyor.

Rakipli ve referansı çözülen 1.169 sözcükte özellik marjının AUROC değeri iç analiz için **0,6021**, son çıktı için **0,6156**. Dağılımlar belirgin biçimde örtüşüyor, fakat marj tamamen sinyalsiz değil.

!Puan dağılımları (yerel kayıt)

**5. Küçük lojistik deneyinin koşulları**

| Bölüm | Kapsam | Kullanım |
|---|---|---|
| TRAIN | Önceden sabit tohumla seçilmiş 512 IMST cümlesi; 4.135 sözcük; 3.569 uygun ve referansı çözülen eğitim satırı | Yalnız güven modelinin ağırlıkları, özellik sözlüğü ve ölçekleme |
| DEV | 293 cümle; 4.070 sözcük; 3.378 uygun ve referansı çözülen satır | Özellik kolu seçimi ve önceden tanımlı eşik seçimi |
| CALIB | 382 cümle; 2.266 sözcük; 1.860 uygun ve referansı çözülen etiketli satır | Donmuş modeller ve DEV eşiklerinin değerlendirilmesi |
| TEST | Açılmadı | Bağımsız başarı iddiası yok |

Seçilmiş TRAIN’de 26 belge var. TRAIN/DEV, TRAIN/CALIB ve DEV/CALIB belge kesişimleri sıfır. Buna rağmen temel P4 zaten TRAIN’de eğitilmişti; güven modeli için kullanılan TRAIN tahminleri temel modele göre kat dışı değildir. DEV/CALIB de geçmiş deneylerde görülmüştür. Bu pilot yeni, bağımsız genelleme kanıtı sayılamaz.

Yalnız çıkarım sırasında erişilen özellikler kullanıldı: marjlar ve yokluk işaretleri, aday/grup sayıları, sözcük/blok uzunluğu, analiz maliyeti, ek sayısı, seçilen türler, **sistemin seçtiği** ilişkiler, plan/bağlantı sayıları ve puanlar. Gold rolü, doğru adayın havuzda bulunması, kaynak özellikler, lemma kimliği, yüzey metni veya belge kimliği tahminciye verilmedi. L2=0,01 ve en fazla 300 optimizasyon adımı önceden sabitlendi.

Marj kolu eski A2’nin iki marjına ek olarak morfolojik yol ve son çıktı görünüm marjlarını da içerir: dört marj + dört yokluk işareti. Bu nedenle doğrudan eski A2 kapısının yeniden adlandırılması değildir.

**6. Son çıktı güvenini hangi özellikler geliştiriyor?**

Aşağıdaki CALIB ölçümleri 1.860 uygun ve referansı çözülen sözcüktedir. Bütün modeller aynı sözcükleri ve aynı doğru/yanlış etiketlerini görür. Temel son çıktı doğruluğu her kolda %84,95 olarak aynıdır; değişen güven sıralaması ve olasılık tahminidir.

| Güven modeli | Özellik | AUROC ↑ | Brier ↓ | Log loss ↓ | AURC ↓ |
|---|---:|---:|---:|---:|---:|
| Sabit TRAIN doğruluk oranı | 0 | 0,5000 | 0,1312 | 0,4403 | 0,1505 |
| Marjlar + eksiklik işaretleri | 8 | 0,6871 | 0,1259 | 0,4154 | 0,0844 |
| + Grup / tür / yapı / maliyet | 57 | 0,7165 | 0,1195 | 0,4046 | 0,0783 |
| + Çıktı başlığı puanı | 59 | 0,7175 | 0,1181 | 0,4021 | 0,0788 |
| + Blok puanı ve uzunluğa bölümü | 63 | 0,7187 | 0,1180 | 0,4011 | 0,0786 |

Brier ve log loss, tahmin edilen güvenin doğru/yanlış sonuçlarla uyumunu ölçer. AURC, kabul kapsamı arttıkça hata eğrisinin ortalamasıdır; düşük daha iyidir. Eşit skorlu satırlara doğru etiket üzerinden avantaj verilmedi; AURC ve grafik eşitliklerde beklenen rastgele sırayı kullanır. Gerçek deterministik eşik, aynı puandaki grubu birlikte kabul eder; grafikteki her ara kapsam böyle bir eşikle erişilebilir değildir. Sabit güven modelinin beklenen hata tabanı düzdür.

DEV log loss ölçütüyle **blok puanı eklenmiş kol** seçildi. CALIB’de en düşük AURC ise daha küçük **yapı kolunda**. Hedefler aynı şeyi ölçmüyor; CALIB’ye bakarak kazananı yeniden seçmedim.

| Ardışık ekleme | CALIB log loss farkı | Belge bazlı %95 aralık |
|---|---:|---|
| constant -> margins | -0,0248 | -0,0325 – -0,0153 |
| margins -> structure | -0,0108 | -0,0189 – 0,0107 |
| structure -> head_score | -0,0025 | -0,0079 – 0,0058 |
| head_score -> block_score | -0,0010 | -0,0028 – 0,0009 |

Eksi fark daha iyi demektir. Yapı, başlık puanı ve blok puanı eklemelerinin aralıkları sıfırı içeriyor; küçük ortalama kazançları kesinleşmiş iyileşme diye sunmuyoruz. Marjlı modelin sabit orana üstünlüğü bu denetimde daha belirgin.

!Güven ve kapsam (yerel kayıt)

**7. %92 hedefi: doğru payda ve gerçek kabul koşulu**

Eşikler DEV’de seçildi ve CALIB’de değiştirilmedi. “Nokta” politikası en az 100 kabul ve en az %92 gözlenen doğruluk; “Wilson” buna ek olarak DEV’de sözcük-binomial Wilson alt sınırının %92 olmasını ister. Aranan olasılık eşikleri en az 0,92’dir. DEV seçimindeki alt sınır, çoklu eşik araması ve belge bağımlılığı nedeniyle sert bir istatistiksel garanti değildir.

Önce referansı çözülebilen sözcükler üzerinde tanısal sonuç:

| Seçili model / CALIB | Kabul | Doğru | Doğruluk | %95 Wilson |
|---|---:|---:|---:|---|
| İç analiz + ölçülen özellikler · Nokta | 1053 | 949 | %90,12 | %88,17 – %91,78 |
| İç analiz + ölçülen özellikler · Wilson | 675 | 619 | %91,70 | %89,38 – %93,56 |
| Son çıktı + ölçülen özellikler · Nokta | 1205 | 1099 | %91,20 | %89,47 – %92,67 |
| Son çıktı + ölçülen özellikler · Wilson | 882 | 816 | %92,52 | %90,59 – %94,08 |

**Fakat gerçek kullanımda referansın çözülebilirliğini bilemeyiz.** Bu yüzden aynı model ve eşikleri, kaynak etiketine bakmadan 1.893 uygun sözcüğün tamamına ayrıca uyguladım. Kaynağı çözülemeyenler önceki tüm-sözcük sözleşmesindeki gibi uyuşmazlık sayıldığında:

| Gerçek uygunlukta CALIB tekrarı | Kabul | Doğru | Doğruluk | Tüm 2.266 sözcükte kapsam | Kabul edilen kaynak-belirsiz |
|---|---:|---:|---:|---:|---:|
| İç analiz lemma+tür · Nokta | 1369 | 1257 | %91,82 | %60,41 | 2 |
| İç analiz + ölçülen özellikler · Nokta | 1055 | 949 | %89,95 | %46,56 | 2 |
| İç analiz + ölçülen özellikler · Wilson | 676 | 619 | %91,57 | %29,83 | 1 |
| Son çıktı lemma+tür · Nokta | 1522 | 1390 | %91,33 | %67,17 | 29 |
| Son çıktı + ölçülen özellikler · Nokta | 1232 | 1099 | %89,20 | %54,37 | 27 |
| Son çıktı + ölçülen özellikler · Wilson | 907 | 816 | %89,97 | %40,03 | 25 |

Örneğin son çıktı/özellik için dar tanıda 816/882=%92,52 görünürken, aynı eşik gerçek uygunlukta 25 kaynak-belirsiz kararı daha kabul ediyor: eski sözleşmeyle **816/907=%89,97**, tüm sözcüklerde kapsam **%40,03**. Bu 25 kayda kesin yanlış anlam yüklemiyoruz; fakat bunları görünmezce paydadan çıkarıp genel %92 başarısı da ilan etmiyoruz. Referans politikası ayrı çözülmeli.

**8. Sonraki doğru adım**

| Öncelik | Geliştirme | Gerekçe |
|---|---|---|
| 1 | Tek grupluluk, rakipsizlik ve kalibre güveni çıktıda ayrı durumlar olarak tutmak | Tek grup göreli olarak iyi, fakat doğruluk garantisi değil. |
| 2 | Daha küçük yapı kolunu ve mevcut seçili kolu, temel modelin görmediği güven-eğitim verisi veya kat dışı tahminlerle sınamak | Eğitimde kolaylaşmış örneklerin güven modelini fazla iyimser yapmasını azaltır. |
| 3 | Kaynak izdüşümü ile iç analiz/son çıktı sözleşmesini netleştirmek | Aynı 695 sözcükte iç analiz lemma hatası 78, son çıktı lemma hatası 38; hedefler birbirine karıştırılmamalı. |
| 4 | Zamir Person, VoiceChain ve iyelik/Case gibi atomik onarımları sürdürmek; ardından güveni yeniden ölçmek | Hata dedektörü doğru analizi üretmez. Temel doğruluk ve güven birlikte gelişmeli. |
| 5 | Üretim kabulünü yeterli kapsam ve bağımsız doğrulamayla kalibre etmek | %92 kabul doğruluğu ile %92 sözcüğü morfolojiye yönlendirmek iki ayrı koşuldur. |

FISTIKÇI ŞAHAP/YÖNT benzeri kurallar bu sonuçla gereksiz olmadı. Mevcut sinyallerin ne kadar işe yaradığını ölçmüş olduk. Ham mutlak puanı evrensel güven kuralı yapmak veya bütün None değerlerini reddetmek için dayanak yok.

**9. Doğrulama ve kayıtlar**

- Temel P4 kaynakları, model hashleri ve eski DEV/CALIB çıktı hashleri doğrulandı. Yeni 512 TRAIN çözümündeki 593 blok için bağımsız puan toplamı kontrolü geçti.
- Altı tanı testi geçti; 20 lojistik modelin optimizasyonu başarıyla sonlandı. Modeller ve eşikler CALIB karşılaştırması öncesi mühürlendi.
- Gerçek kapı tekrarı hiçbir referans alanını özellik veya kabul filtresi olarak kullanmadı. İlk kayıt denemesi NumPy sayı türünün JSON dönüşümünde durdu; yalnız seri yazım dönüşümü düzeltildi, model/eşikler değişmedi.
- Temel seçimler, morfolojik adaylar, BPE kodu/ID’leri ve varsayılan sürüm değiştirilmedi. Yeni model otomatik devreye alınmadı; GitHub yayını yapılmadı.

results_confidence_p4/comparison.json (yerel kayıt) · results_confidence_p4/operational-replay.json (yerel kayıt) · results_confidence_p4/dev-selection-seal.json (yerel kayıt) · training_controls/confidence_p4/protocol.json (yerel kayıt) · training_controls/confidence_p4/test_confidence.py (yerel kayıt)

Yöntem bağlamı: güven olasılığının doğrulukla uyumu [Guo ve diğerleri, 2017](https://proceedings.mlr.press/v70/guo17a.html); ret seçeneği ve hata–kapsam ilişkisi [Geifman ve El-Yaniv, 2019](https://proceedings.mlr.press/v97/geifman19a.html). Bu makalelerin başarım sayıları projeye aktarılmadı.
