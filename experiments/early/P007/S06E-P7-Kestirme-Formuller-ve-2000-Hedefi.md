# Kestirme formüllerle 2.000+ doğru morfolojik kabul

**İzleyen uygulama:** İlk üç aile dört eğitim koşulunda denendi; [uygulama ve sonuç raporu](S06E-P7-Ilk-Kestirme-Paketi-Sonuc.md). Aşağıdaki metin deney öncesi tasarım ve havuz ölçümüdür.

9 Eylül 2026. Durum: mevcut aday havuzu yeniden ölçüldü; aşağıdaki yeni formüller tasarım önerisidir. Yeni model eğitilmedi, P6.1 kabul politikası değiştirilmedi.

Fikir uygulanabilir: okulda hatırlatıcı olarak kullanılan dilbilgisel ilişkileri, aday analizleri karşılaştıran açık denetimlere dönüştürmek. Hedef bir sözcüğü zorla morfolojiye göndermek değil, doğru analizi seçip bu seçimi yeterli kanıtla kabul etmektir. Sınav şıkları, süre kısıtı ve paragraf çözme taktikleri bu tasarımın girdisi değildir.

Mevcut P6.1 yalnız incelenen 61 CALIB uyuşmazlığını ve DEV'deki diğer sorunlu kabulleri durdurdu. Bu, her yeni cümlede doğru bölümleme garantisi değildir. Bu deneyde kabul kapsamı genişletilirse yanlış kabul sayısı da yeniden ölçülmelidir.

## 2.000 hedefinin mevcut havuzdaki karşılığı

382 CALIB cümlesi / 2.266 sözcük, önceki kaynak ve çıktı hash'leri doğrulanarak yeniden incelendi. Her sözcüğün iç analiz uyumu önceki P6 hazırlık kaydıyla birebir eşleştirildi. Referans yalnız tanılama için kullanıldı.

| Ölçüt | Sözcük |
|---|---:|
| P6.1'in şu an kabul ettiği ve referans göstergesiyle uyumlu | 98 |
| Seçicinin mevcut iç analizi referansla uyumlu | 1.692 |
| Havuzdaki en az bir iç analiz referansla uyumlu | 1.935 |
| Bunlardan en az bir uyumlu iç analiz yüzey parçalarına aktarılabiliyor | 1.915 |
| Havuzdaki en az bir son görünüm referansla uyumlu | 2.106 |

Satırlar iç içe veya örtüşen ölçümlerdir; toplanmaz. 2.106 görünüm, 2.106 doğru kodlanmış kök–ek yolu demek değildir. Yüzeye aktarılabilirlik de sözlükte bütün ID'lerin bulunmasını ve anlamsal doğruluğu garanti etmez.

2.000 / 2.266 = **%88,26**. Yalnız kapıyı değiştirmek, mevcut 1.692 uyumlu seçimi 2.000'e çıkaramaz. Mevcut iç analiz ölçütünde 2.000 eşiği için en az 308 yeni uyumlu seçim gerekir. Havuzda 1.935 uyumlu alternatif bulunduğundan, kusursuz seçim yapılsa bile en az 65 sözcükte aday veya temsil eksikliği giderilmelidir. Mevcut yüzey aktarımı koşulu da sabit tutulursa ölçülen üst sınır 1.915'tir. Bunlar referans doğru adayı önceden gösterdiğinde hesaplanan üst sınırlardır; ulaşılmış model başarısı değildir.

Çakışmasız iş listesi:

| Grup | Sözcük | Gerekli iş |
|---|---:|---|
| Şu an kabul edilen uyumlu analiz | 98 | Koruma kontrolü |
| Uyumlu seçilmiş, fakat BPE'ye yönlenmiş | 1.594 | Yeni alanlar için kanıt ve kabul politikası |
| Seçim uyuşmuyor, uyumlu iç alternatif var | 243 | A1/A3 ve gerekirse plan erişilebilirliği |
| Uyumlu son görünüm var, uyumlu iç analiz yok | 174 | Kök, türetilmiş lemma, tür ve özellik kapsamı sözleşmesi |
| Adaylar var, uyumlu iç analiz veya görünüm yok | 77 | Sözlük/ek/şema ve kaynak incelemesi |
| Analiz yok | 37 | Aday üretimi ve sözlük kapsamı |
| Referansla birebir hizalanamıyor | 5 | Hizalama |
| Referans tek bir analize indirgenemiyor | 38 | Etiket belirsizliği; otomatik doğruluk ilan etme |
| **Toplam** | **2.266** | |

1.594 ret içinde kaynak türüne göre 595 NOUN, 426 VERB, 152 ADJ ve 84 PRON var. Bu, ad/iyelik/durum kanıtlarını ve desteklenen fiil alanını genişletmenin incelenmeye değer olduğunu gösterir; bu sayılar bir kuralın kesin kazancı değildir. 243 yanlış seçim içinde 75 VERB, 63 NOUN, 33 ADJ ve 22 PRON bulunuyor. 174 temsil ayrışmasının 93'ü ADJ, 37'si NOUN, 26'sı AUX.

## Görseldeki fikirlerden ne alınabilir?

**Fıstıkçı Şahap:** Ünsüz uyumu bir ekin yüzey biçimini sınar. Örneğin `kitap + DA → kitapta`. İki sert harfin yan yana gelmesi tek başına ek sınırını veya sözcüğün anlamını kanıtlamaz. TDK kuralı da eklenme ilişkisini anlatır. [TDK: Ünsüz uyumu](https://tdk.gov.tr/icerik/yazim-kurallari/unsuz-uyumu/).

Bu temel kodda zaten var: `upstream/base/src/r5/conditions.py` ünlü uyumunu ve D/C/G dönüşümlerini; `engine.py` sözlüksel yumuşamayı, bazı düşme/daralma olaylarını ve zamir n'sinin koşulunu işletiyor. Aynı kuralı A1'e yeniden eklemek ancak rakip adayları gerçekten ayırıyorsa katkı sağlayabilir.

**Y/Ş/S/N:** Tek bir genel “iki ünlü arasına harf koy” kuralı olmamalı. `arabaya`, `arabası`, `ona`, `ikişer` gibi yapılarda ilgili ekin kendi koşulları ve görevi dikkate alınmalı. Yüzeydeki her y/ş/s/n ek parçası değildir; kökün harfi de olabilir. Mevcut ek kayıtlarının koşulları yeni denetimlerin temeli olmalı.

**YÖNT:** Yüklem, özne, nesne ve tümleç ilişkilerini karşılaştıran bir arama düzeni olarak kullanılabilir. İlk yüklem tahminini kesinleştirip bütün diğer yorumları ona zorlamak hatayı büyütebilir. Birkaç cümlecik/öbek/baş alternatifi birlikte tutulmalı; hangi ilişki planının üretilmediği, budandığı veya puan kaybettiği ayrı kaydedilmeli.

**“Tamlamayı bölme”:** Sözdizimsel öbeğin bağlılığını korumak yararlıdır. Ancak `senin kırmızı araban` öbeğini tanımak, içindeki sözcüklerin kök ve eklerini çözümlemeyi bırakmak anlamına gelmez. Öbek sınırı, sözcük sınırı ve morfem sınırı ayrı alanlardır.

Türkçede yerel bağlam kısıtları, tamlayan–iyelik uyumu ve çok sözcüklü yapıların morfolojik belirsizliği azaltmak için kullanıldığı önceki çalışmalar var. Bu, yaklaşımın dayanağıdır; eski çalışmanın başarı oranı bizim verimize taşınamaz. [Oflazer ve Kuruöz, 1994](https://aclanthology.org/A94-1024.pdf).

## Önerilen denetimler

Her kayıt şu alanları üretmeli: `kural`, `adaylar`, `ilgili sözcükler`, `cümlecik/öbek kapsamı`, `destek/çelişki/bilinmiyor`, `gerekçe`. Bağ yalnız aday olarak mevcutsa kanıtın koşullu olduğu saklanmalı. Eksik ipucu otomatik çelişki sayılmamalı.

| Denetim | Formalleştirilecek ilişki | Karşıt örnek ve sınır |
|---|---|---|
| Tamlayan–iyelik | Aynı olası ad öbeğinde Gen tamlayan ile iyelikli başın sahibi ilişkilendirilir. Sahibin kişisi/sayısı ile nesnenin sayısı ayrı değişkenlerdir. | `senin evin` / `evin kapısı`; açık tamlayan bulunmaması iyeliği elemez. Üçüncü kişi sayı değişkenliği tek eşitliğe zorlanmaz. |
| İyelik–durum | İyelik ve belirtme adayları; olası öbek başı, yüklem istemi ve cümlecik göreviyle birlikte puanlanır. | `Onun kitabı kayboldu.` / `Kitabı okudum.`; ikinci cümle tek başına bütün olası iyelik okumalarını dışlayan altın etiket değildir. |
| Kişi–yüklem kapsamı | Özne adayının kişi bilgisi aynı cümlecikteki çekimli yüklem/soru taşıyıcısıyla karşılaştırılır. Tamlayanın kişisi özne kişisi olarak kullanılmaz. | `Sen geldin.` / `Senin kitabın geldi.`; gizli özne ve alıntı/yan cümle için bilinmiyor yolu gerekir. |
| Soru–sözlük okuması | Soru adayı, yüklem ve kişi taşıyıcısı ilişkisiyle; nota adı ise ad öbeği ve müzik bağlamıyla karşılaştırılır. | `Geldin mi?` / `Mi notasını çaldı.`; yalnız `mi` yüzeyine veya soru işaretine dayalı kesin karar verilmez. |
| Öbek–fiilimsi | Sıfat, ad ve fiilimsi yorumları olası başlarıyla birlikte değerlendirilir; kuralın hangi türetim/çekim grubuna ait olduğu belirtilir. | `gelen çocuk` / `geleni gördüm`; türetim geçmişi ile cümledeki görev ayrı tutulur. |
| Fiil/edat–durum | Belirli okumanın istemi ile bağlanan öbeğin durumu karşılaştırılır; yalın özne/nesne rakipleri birlikte korunur. | `Kitap okudum.` / `Çocuk uyudu.` ve `çocuğa göre`; yakınlık veya yalın durum tek başına nesne kanıtı değildir. |

Bu örnekler tasarım karşıtlarıdır; bağımsız test veya tüm bağlamlarda tek doğru analiz iddiası değildir. Kesin biçimsel çelişki, kayıtlı morfoloji sözleşmesi kapsamında geçersiz yolu reddedebilir. Bağlamsal tercihler ilk deneyde aday silmek yerine öğrenilebilir özellik olarak kullanılmalı.

Türetim ve çekim gruplarına ayrılan temsil, sözdizimsel ilişkinin doğru morfolojik parçaya bağlanmasını incelemek için araştırma dayanağı sağlar. [Eryiğit, Nivre ve Oflazer, 2008](https://aclanthology.org/J08-3003.pdf).

## A1/A3'e aktarım ve eski deneye göre fark

Önceki P3'te son birleşik eğitim öncesindeki 33 yanlış tercihin 12'sinde yeni özelliklerin farkı tamamen sıfırdı. Bu çiftlerde yalnız ağırlıkları değiştirmek ayrım oluşturamaz. P3'ün bütün yeni kolları koruma koşulunu geçemedi. [P3 sonucu](../P003/S06E-P3-YONT-degerlendirmesi.md).

Yeni denetim için ilk soru: **Aynı cümlede doğru ve yanlış aday farklı kanıt alıyor mu?** A1 için özellik farkı `Δφ = φ(uyumlu aday) − φ(rakip aday)` ölçülmeli. Her ailede kaç karşıtın sıfır fark aldığı, kanıtın kaçında doğru tarafa/yanlış tarafa işaret ettiği ve ne sıklıkta bilinmiyor çıktığı raporlanmalı. Sıfır fark veren pakete yalnız daha büyük bonus vermek çözüm değildir.

A3 bu kanıtların ağırlıklarını genel TRAIN örnekleri ve zor karşıtlar üzerinde öğrenir. Kaynağın ayırt etmediği birden fazla kabul edilebilir yol varsa hepsi pozitif kalır. A3 canlı cümle başına çalıştırılan bir eğitim katmanı değildir.

A2 son seçiciye göre yeniden değerlendirilir. P6.1'in yalnız dar fiil alanını kabul eden koşulu aynen bırakılırsa yeni ad/iyelik başarıları morfolojik kapsama yansımaz. Bu nedenle yeni alanların kabul şartları ayrı aday politika olarak geliştirilip, doğru kabul kazancı ve yanlış kabul artışı birlikte ölçülmeli. Eski güven modeli yeni seçicinin değişmiş puanlarına otomatik taşınmamalı.

174 temsil ayrışmasında yalnız referansla eşleşmek için iç lemma/tür etiketini yeniden yazmak uygun değildir. Kök kimliği, türetim zinciri, sözlüksel lemma ve son görev ayrı gösterilmeli; doğrulanan dönüşüm sözleşmesiyle karşılaştırılmalı. Tam kök–ek doğruluğu için ayrı, kaynak gösteren yol etiketleri gerekir.

## Deney sırası ve kabul koşulu

1. **Temsil ve ölçüt incelemesi:** 174 görünüm/iç analiz ayrışmasını ailelere ayır; anlamlı şema dönüşümü ile gerçek yanlış yolu ayır. Diğer 77+37 aday açığı ve 5 hizalama kaydını ayrıca tut.
2. **İlk kural paketi:** Tamlayan–iyelik, iyelik–durum, kişi–yüklem kapsamı. Her birinin karşıt adayları ayırma gücünü ölç; sonra öğrenilmiş birleşimi dene. Ses kurallarında önce mevcut kodun kapsamadığı somut açık aranmalı.
3. **Aday ve plan erişimi:** Doğru yol/baş hiç yoksa ayrı aday/plan üretimi kolu kullan. Görünümün erken elenmesi için analiz–görünüm çiftlerini birlikte seçme kolunu ayrı ölç.
4. **A3 ve A2:** Aynı TRAIN koşullarında tek aileler, birleşim ve eski model karşılaştırılır. Kazanan seçicinin kabul politikası yeniden kalibre edilir.
5. **Genişletme:** Her adımda yeni doğru MORPH, yeni yanlış MORPH, eski 127 sorunlu kabul, mevcut 200 DEV+CALIB kabulü, BPE payı, ID maliyeti ve kayıpsız geri dönüş raporlanır. Değişmiş yol ayrıca doğru etiketle kanıtlanmadıkça eski sorunlu kaydı yeniden kabul etmek başarı sayılmaz.

2.000+ doğru kabul bir araştırma hedefidir, kapıya zorunlu kota değildir. Yanlış kabul artarsa ilgili genişleme mevcut seçili sürüme geçirilmez. DEV/CALIB çok kez görüldüğü için bu 2.266 sözcük tarihsel geliştirme göstergesi olmaya devam eder. Yeni belge gruplarında güven eğitimi/kalibrasyonu ve sonunda dondurulmuş bağımsız değerlendirme gerekir. Mevcut tam-yol etiketi eksikliği açıkça raporlanır.

## Bu tur tamamlanan iş

Yeni kabul veya eğitim yapılmadan 382 cümlede aday erişimi denetlendi. Mevcut 1.692 uyumlu iç seçim ve 98 kabul yeniden doğrulandı. Kod, model ve etkin seçim hash'leri korundu. TEST açılmadı.

- Sayısal denetim (yerel kayıt)
- Sözcük başına grup ve uyumlu aday kimlikleri (yerel kayıt)
- Tekrar üretilebilir denetim betiği (yerel kayıt)
- [Mevcut P6.1 sonucu ve sınırları](../P006/S06E-P6-1-Siki-Kabul-Sonuc.md)
