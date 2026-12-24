# S06E-P6: doğru seçim ve BPE’ye doğru yönlendirme

9 Eylül 2026 · Temel: seçili P5 · Durum: kod incelemesi ve yönlendirme tekrarı tamamlandı; aşağıdaki yeni eğitimler henüz yapılmadı.

**Öneri:** İki hedefi ayrı ölçelim: A1/A3 daha iyi bir analiz önersin; A2 öneriyi morfolojik çıktı olarak kabul edip etmeyeceğine karar versin. Önce gerçek kodlama yoluna uygun güven kapısını geliştirelim, ardından dar dilbilgisel özellikleri ve birlikte aday/görünüm seçimini ayrı deneylerle sınayalım. BPE’ye gitmek “Türkçe anlam çözüldü” demek değildir; güvenilmeyen kök–ek yorumunu kesin çıktı olarak yayımlamadan metni kodlamaktır.

## 1. Bugün gerçekten ne oluyor?

Donmuş P4 HR_0.25 çıktıları P5 özellik aktarımından geçirildi ve mevcut P5 `Codec` ile yeniden kodlandı. 293 DEV + 382 CALIB cümlesinin tamamında ID’lerden özgün metne geri dönüş doğrulandı. Yeni çözümleyici eğitilmedi, referanslar yönlendirme girdisi yapılmadı. P5 lemma+tür ve özellik toplamları yeniden 5.270 ve 5.065 bulundu.

| Gerçek kodlama yolu | Sözcük | Tüm 6.336 sözcükte pay |
|---|---:|---:|
| Morfolojik kök–ek ID’leri | 5.220 | %82,39 |
| BPE | 1.097 | %17,31 |
| Referansla birebir sözcük aralığı eşleşmeyen | 19 | %0,30 |

Son satır metnin kaybolduğu anlamına gelmez; 19 referans birimine tek bir çıktı tokenı/rota etiketi atanamadı. Boşluk, noktalama ve diğer yapısal BPE parçaları sözcük paydasına eklenmedi. Dolayısıyla bu oranlar bütün ID’lerin veya baytların oranı değildir.

| Morfolojiye kabul edilen 5.220 sözcükte ölçüt | Referansla uyumlu | Çözülebilir referansla uyuşmayan | Referansı çözülemeyen |
|---|---:|---:|---:|
| İç analiz lemma+tür | 4.423 | 702 | 95 |
| İç analiz lemma+tür+ölçülen özellikler | 4.275 | 850 | 95 |
| Son görünüm lemma+tür | 4.651 | 474 | 95 |
| Son görünüm lemma+tür+ölçülen özellikler | 4.503 | 622 | 95 |

**622 ve 850 iki ayrı ölçüttür; toplanmaz.** Bunlar mevcut referans sözleşmesindeki uyuşmazlıklardır. Tam kök–ek yolu, yüzey sınırları ve ID anlamlarını doğrulayan bağımsız etiketler bulunmadığından “850 kesin yanlış bölümleme” sonucu çıkarılamaz. Referans yorum farkları da ayrıca incelenmelidir. Buna rağmen kabul edilenlerde bu kadar uyuşmazlık bulunması, kapının güvenilir morfolojik kabul sağlamadığını gösterir.

BPE’ye giden 1.097 sözcüğün 562’sinde alttaki P5 görünüm/özellik önerisi referansla uyumlu. Bu, BPE’nin 562 sözcüğü anlamsal olarak çözdüğü anlamına gelmez; kapının bazı doğru önerileri de dışarıda bıraktığını gösterir. Amaç yanlış kabulü azaltırken bu gereksiz retleri de sınırlamak.

| BPE’ye geçiş gerekçesi — eşleşen sözcüklerde | Sayı |
|---|---:|
| Morfolojik seçim ayrışmadı | 782 |
| Analiz yok | 196 |
| İç analiz özgün yüzey parçalarına aktarılamadı | 101 |
| Gereken morfolojik ID sözlükte yok | 18 |

### Kabul kapısındaki somut eksik

route_token (yerel kayıt), diğer uygunluk koşullarından sonra eski `lemma_pos` ve `morphology.model_separated` alanlarını okuyor. Bu, adayların model puanıyla ayrışmasıdır; doğruluk olasılığı değildir. P5’in `output_confidence` alanını okumuyor. Bir morfoloji kabulünde bu alana tanısal olarak 0 yazıldığında rota ve ID’lerin aynen kalması ayrıca doğrulandı; yapay 0 değeri kalibre bir tahmin diye kullanılmadı.

P4 seçimi (yerel kayıt) içinde `A2_config=null`: önceki eşik araması hedefi sağlayamadığı için yeni bir kalibre kapı seçilmemişti. P5’in güven modelini etkinleştirmemesi de önceki ölçümlerle bilinçli olarak korunmuştu. Eksik iş, bu alanı doldurmak kadar basit değil; doğru hedefe göre öğrenmek, doğrulamak ve gerçek kodlama kapısına bağlamak gerekiyor.

### Ölçülen görünüm ile kodlanan yolun farkı

Kodlama izdüşümü (yerel kayıt), `context_decision.preferred_analysis` içindeki kök kimliği, ek kimlikleri ve yüzey izinden ID üretiyor. Son `lexical_decision.preferred_view`, ayrı bir çıktı yorumudur. Morfolojiye kabul edilen 244 kayıtta son görünüm/özellik uyumlu iken iç analiz/özellik ölçütü uyuşmuyor; ters yönde 16 kayıt var. Temsil farkları nedeniyle bunlar tek başına yazılım hatası kanıtı değildir; güven hedeflerinin aynı sayı olmadığına somut kanıttır.

**%83,18 tam bölümleme doğruluğu veya morfolojiye yönlendirme oranı değildir.** P5’in %79,94 ölçütü de yalnız kaynakta denetlenen özellikleri ekler. Kodlanan kök–ek yolu için ayrıca etiket ve ölçüm gerekir.

## 2. Kestirme formülleri nasıl kullanmalıyız?

Ses uyumu gibi kurallar bir yolun biçimsel olarak mümkün olup olmadığını sınar. Birden fazla mümkün yorum arasındaki bağlam seçimi daha fazla kanıt ister. YÖNT bir inceleme sırası olabilir; tek başına her belirsizliği çözen bir puan değildir. Türkçede türetim basamaklarını çekim gruplarıyla temsil eden çalışmalar bu ayrımın önemini gösteriyor. Projemize aktarılabilecek fikir, bütün sözcüğe tek etiket vermek yerine kuralın hangi türetim/çekim grubuna ait olduğunu belirtmek. Makaledeki doğruluk sayıları projemize taşınamaz. [Hakkani-Tür ve diğerleri, 2000](https://aclanthology.org/C00-1042.pdf), [Eryiğit ve diğerleri, 2008](https://aclanthology.org/J08-3003.pdf).

P3 deneyinde mevcut gramer özellikleri bazı doğru/yanlış aday çiftlerinde tamamen aynı değerleri üretiyordu. Ayrıca ilişki puanları yalnız planlayıcının tuttuğu planlara etki ediyordu. Bu yüzden daha büyük bonus vermek, eksik ayrımı veya tutulmayan doğru planı otomatik olarak oluşturamaz. P5 yalın nesne deneyi de 13 nesne bağlantısı kazanırken 1 özne bağlantısı, 1 lemma+tür seçimi kaybettirdi ve 2 ek yanlış kesin karar üretti.

| Sınanacak dar denetim | Öğrenilecek bilgi | Temsili karşıt örnek | Kesin kural yapmama gerekçesi |
|---|---|---|---|
| Tamlayan ve iyelik | İyelik sahibinin kişisi/sayısı ile sahip olunanın sayısını ayır; ikisini doğru öbek içinde ilişkilendir. | “onun evleri” / “onların evi” | Açık tamlayan her zaman yazılmaz; uzak veya ortak tamlayan olabilir. |
| Ek ve görev | Aynı yüzeyin iyelik ve belirtme okumalarını, fiilin istediği durum ve ad öbeği yapısıyla karşılaştır. | “Onun kitabı kayboldu.” / “Kitabı okudum.” | Harf dizisi aynı olabilir; eki görerek tek başına görev seçilemez. |
| Özne, kişi ve yüklem | Açık özne ile yüklemin kişi bilgisini aynı cümlecikte değerlendir; iyelik kişisini yüklem kişisine karıştırma. | “Sen geldin.” / “Senin kitabın geldi.” | Gizli özne, aktarım, eşgüdüm ve farklı cümlecik kapsamları var. |
| Yalın nesne | Fiil istemi, çatı, nesne öbeği ve rakip özne desteğini birlikte puanla. | “Kitap okudum.” / “Çocuk uyudu.” | Yüklemden önceki her yalın ad nesne değildir. |
| Fiilimsi ve kapsam | Fiilimsi ekinin bağlandığı türetim grubu ile cümledeki görevini ayır; bağı doğru başa öner. | “gelen çocuk” / “geleni gördüm” | Sözcük türü, türetim geçmişi ve son görev aynı şey değildir. |
| Edat ve bağlı olduğu öbek | Edatın istediği durum ile gerçek aday öbeği birlikte bağla; yalnız en yakın sözcüğe bakma. | “çocuğa göre” / “çocuğun görüşü” | Komşuluk tek başına ilişki kanıtı değildir. |

Örnekler temsil amaçlıdır; yeni test başarısı veya bütün bağlamlar için tek okuma iddiası değildir. Özellikle yalın nesneler Türkçe kaynak şemada gerçekten vardır; ancak yalın durumdan doğrudan nesne kararı çıkmaz. [UD Türkçe nesne](https://universaldependencies.org/tr/dep/obj.html).

Her denetim aday çifti için **destek / çelişki / bilinmiyor** üretmeli. Kanıt bulunmaması otomatik çelişki sayılmamalı. Açıkça geçersiz bir biçim yolu söz konusu değilse aday silmek yerine ağırlığı eğitimde öğrenilen özellikler kullanılmalı. Sözcük sırası ve vurgu yazılı metinde zayıf, bağlama bağımlı kanıt olarak ele alınmalı.

İlk öncelikler: kalan 115 iyelik sayısı ve 78 durum eki uyuşmazlığını kapsamlarıyla incelemek. Bu sayılar son görünüm lemma+türünün zaten doğru olduğu alt havuza aittir; örtüşür ve doğrudan beklenen kazanç olarak toplanamaz.

## 3. A1/A2/A3 için görev dağılımı

| Bileşen | Sorumluluk | Başarı ölçüsü |
|---|---|---|
| Morfolojik aday üretimi | Doğru olabilecek kök–ek yollarını üretmek; yüzey ve biçim kurallarını korumak | Doğru yol/görünüm havuzda var mı? |
| A1 ve çıktı seçicisi | Dilbilgisel kanıtları kapsamlarıyla çıkarıp analiz/görünüm önerilerini puanlamak | Seçim doğruluğu; hangi kanıtın hangi karşıtı ayırdığı |
| A3 eğitimi | A1/seçici ağırlıklarını gerçek karıştırılan adaylar üzerinde öğrenmek | Düzelenler, bozulanlar ve görülmemiş örneklerde kazanç |
| A2 kabul kapısı | Seçilen çıktının güvenilir olup olmadığını öğrenmek ve gerektiğinde çekimser kalmak | Yanlış morfolojik kabul, doğru kabul, gereksiz ret, kapsam |
| BPE | Reddedilen ham aralığı mevcut bağımsız ID alanıyla kayıpsız kodlamak | Geri dönüş, ID sözleşmesi, token maliyeti; anlamsal doğruluk iddiası yok |

A3 burada eğitim işidir; her canlı istekte A1’den sonra yeniden eğitim yapılmaz. A2, nihai öneri üretildikten sonra onu kabul eder veya reddeder. Daha güçlü bir sıralayıcı ile daha güvenilir bir kabul kapısı ayrı kazanımlardır.

**Başlık engeli için ayrı deney:** P5’te lemma/tür seçimi değişmediğinden önceki 94 başlık engeli sürüyor. Mevcut yapıda her iç aday için tek görünüm seçilip sonraki sıralama ona bağlı çalışıyor. Sınırlı sayıda alternatif analiz–görünüm çiftini daha geç seçmek, doğru görünümün erken elenmesini azaltabilecek bir adaydır. Bu öneri henüz uygulanmadı. Önce mevcut havuzda çiftlerin erişilebilirliğini ve hesaplama maliyetini ölçmek, sonra yeni puanlamayı denemek gerekir. Doğru çiftin alternatiflerde bulunması başarı garantisi değildir; aday/görünüm sayısı artışı ayrıca kontrol edilmelidir.

İlişki eksikliğini de ayıralım: doğru ilişki hiç önerilmedi mi, önerilip budandı mı, tutulup düşük puan mı aldı? Yeni gramer puanı son iki durumun hepsini aynı biçimde çözmez. Özellik ve plan üretimi değişiklikleri ayrı deney kolları olmalı.

## 4. Güven kapısı nasıl öğrenilmeli?

Sıralama marjı yanında aday çeşitliliği, kanıt çatışması, gerçek yüzey/ek yolu desteği, bilinen sözlük okuması, son görünüm ve iç analiz uyumu, mevcut model bileşenlerinin anlaşmazlığı kullanılabilir. Bunlar çıkarımda erişilebilir sinyallerdir. Modellerin uzlaşması doğruluk garantisi değildir; aynı eğitimden gelen modeller aynı yanlışı da yapabilir.

1. **Doğru hedef:** Kodlanan kök/ek kimlikleri ve sınırları için ayrı doğruluk etiketi; yayımlanan lemma/tür/özellikler için ayrı etiket. Önce bir etiketleme kılavuzu ve belirsiz kabul edilebilir analiz kümeleri hazırlanmalı. Mevcut UD ölçütü yalnız geçici gösterge olarak kullanılabilir; tam yol doğruluğu diye yeniden adlandırılmamalı.
2. **Dürüst güven verisi:** Tercihen donmuş P5’in bütün öğrenilmiş bileşenlerinin görmediği yeni belgelerden güven eğitimi ve kalibrasyon verisi. Kat dışı tahmin kullanılacaksa yalnız son küçük başlığı yeniden eğitmek yeterli sayılmamalı; temel öğrenilmiş bileşenlerin örneği görmüş olması da hesaba katılmalı.
3. **Küçük modelle başla:** Mevcut lojistik pilot yeniden kullanılabilecek bir başlangıçtır; yeni hedef/çıktı için yeniden eğitilip ölçülmelidir. Gerekiyorsa kalibrasyon dönüşümü ayrı veride öğrenilir. Yalnız “lojistik” olduğu için olasılık kalibre sayılmaz.
4. **Eşiği uydurma:** 0,88 gibi sabit bir sayıdan %92 sonuç çıkarma. Politika seçimi, kalibrasyon ve son değerlendirme belgeleri ayrı olsun. Önce %92 kabul doğruluğu hedefinde elde edilebilen kapsamı ölç; %95 ve %98 hedeflerindeki kapsamı karşılaştırma olarak göster. Son değerlendirmeye bakıp eşik değiştirme.
5. **Gerçek yönlendirmeye bağla:** Onaylanan kapı düşük güveni `BPE` rotasına taşımalı. Analiz önerisi tanı için saklanabilir; `accepted_analysis` ancak kabulde dolmalı. Reddedilen sözcükte morfolojik ID yayımlanmamalı. Kalibrasyon/model sürümü çıktı sözleşmesine bağlanmalı.

İç yol ve son görünüm güvenlerini bağımsız varsayarak çarpmak doğru değil; birlikte doğru olma hedefi ayrıca ölçülmeli. Etiketi çözülemeyen örnekler sessizce paydadan çıkarılmamalı; sayıları ve sonuç üzerindeki etkileri ayrı raporlanmalı.

Ret seçeneğinde temel ilişki **hata–kapsam değiş tokuşudur**. İlk aşamada daha fazla sözcüğü BPE’ye göndermek gerekebilir. Bu yaklaşımın araştırma dayanağı var; başka veri kümelerinde elde edilen garantiler bizim verimize kendiliğinden taşınmaz. [Geifman ve El-Yaniv, 2017](https://proceedings.neurips.cc/paper_files/paper/2017/hash/4a8423d5e91fda00bb7e46540e2b0cf1-Abstract.html), [SelectiveNet, 2019](https://proceedings.mlr.press/v97/geifman19a.html).

**%8 BPE oranını zorunlu kota yapmayalım.** %92 morfoloji kapsamı × kabul edilenlerde %92 doğruluk, bütün sözcüklerde yalnız %84,64 doğru morfolojik kabul eder; %7,36 yanlış morfolojik kabul kalır. BPE’ye giden %8 ise anlamsal olarak çözülmüş sayılmaz. Nihai hedefimiz önce az yanlış kabul, ardından aynı güven düzeyinde artan morfoloji kapsamı olmalı.

## 5. Önerilen deney sırası

| Sıra | Deney | Sabit tutulan | Çıktı / karar koşulu |
|---|---|---|---|
| 0 — bu tur tamamlandı | Gerçek P5 yönlendirme denetimi | P5 seçimi, ağırlıklar, ID’ler | 675 cümle tekrarlandı; kaynak/çıktı hashleri, metne geri dönüş ve toplamlar doğrulandı. |
| 1 | Kök–ek yolu etiketi ve güven veri sözleşmesi | P5 | Mevcut referansla ölçülebilen ile yeni etiket gerektiren kısım ayrılır; belge sızıntısı kontrol edilir. |
| 2 | P5 sabitken A2 ve BPE kabul deneyi | Adaylar, seçilen analizler, BPE sözlüğü | Yeni/eskisi aynı kapsamda karşılaştırılır; yanlış kabul azalması, doğru ret maliyeti ve kalibrasyon ayrı gösterilir. |
| 3 | İyelik, durum, kişi ve kapsam özellikleri | Önce aday ve plan havuzu | Özellikler doğru–yanlış adayları gerçekten ayırıyor mu? Her aile ayrı, ardından ölçülmüş birleşim. |
| 4 | Birlikte analiz–görünüm seçimi; gerekirse ayrı plan erişilebilirliği kolu | Referans sözleşmesi ve ölçüm | Erken elenen doğru görünümler; yeni hatalar, hesaplama maliyeti ve budama kaybı birlikte ölçülür. |
| 5 | Kazanan seçici + yeniden ölçülmüş A2 + mevcut BPE | ID alanları | Değişen seçiciye eski güven eşiği doğrudan taşınmaz; birleşik sistem ayrı doğrulanır. |

Yeni değerlendirmede asgari ölçüler: tam yol doğruluğu (etiketli kapsamda), son görünüm doğruluğu, kabul doğruluğu, morfoloji kapsamı, bütün sözcüklerde yanlış morfolojik kabul, BPE payı, BPE’ye gereksiz gönderilen doğru öneri, token/byte maliyeti, gecikme ve metne eksiksiz geri dönüş. Tam yol anotasyonu olmayan havuz için yalnız proxy sonuçlar yayımlanır.

Bu turda yeni güven kapısı, eşik veya gramer kuralı devreye alınmadı. Yapılan iş yeni rota denetimi ve kanıta dayalı deney planıdır; P5’in donmuş kaynakları ve modelleri korundu, TEST açılmadı.

## Kanıt dosyaları

- Yönlendirme sonuçları (yerel kayıt)
- Tekrar çalıştırma betiği (yerel kayıt)
- [P3 YÖNT deneyi](../P003/S06E-P3-YONT-degerlendirmesi.md)
- [P4 atomik tanı](../P004/S06E-P4-Atomik-Hata-Haritasi-ve-Kestirmeler.md)
- [P4 güven pilotu](../P004/S06E-P4-Guven-Denetimi-ve-Lojistik-Pilot.md)
- [P5 sonucu](../P005/S06E-P5-Gemini-Yol-Haritasi-Degerlendirmesi-ve-Sonuc.md)
