# P26 — A3 komşu harf bağlamı ve yeni A2

**A3'ün doğru seçimi 21071 → 21015; doğru tam morfolojik kabul 19293 → 19270. Bu yaklaşım genel sonucu iyileştirmedi; P21 kararlı sürüm olarak kaldı.** Tek önceden belirlenmiş deney tamamlandı. Sonuca göre yeni özellik, eşik veya ağırlık taraması yapılmadı.

## Hipotez ve uygulama

P21 A3, yakın komşuların tam yazılışlarını adayın kökü ve morfolojik özellikleriyle eşleştiren seyrek bir model. Aynı komşu sözcüğün farklı çekimleri arasında bilgi paylaşabilmek için **komşunun son 2, 3 ve 4 harfini** kullanan bir özellik grubu denendi. Bu yalnız A3 puanlama bilgisidir; harf dizileri ek etiketi, yeni aday veya token ID'si yapılmadı.

Yeni özellikler sol/sağ 1–3 uzaklığındaki alfabetik komşuları, diziler bütün komşudan kısa olduğunda kullanır. Adayın son türü, kök türü/son türü, kök/son türü ve sıralı durum–iyelik–kişi–fiilimsi–ekfiil özellikleriyle eşleştirilir. Yeni ipuçları nokta, virgül, noktalı virgül, iki nokta, soru/ünlem ve mevcut bağlam grubu sınırlarında durur. Türkçe küçük harfe dönüştürme yalnız bu özellik içindir; ham metin korunur. Başka sözcüğün seçilmiş veya olası morfolojik analizi kullanılmadı.

A1, bütün 345.127 ID, sözlük, kök/ek temsili, BPE, korunmuş aralıklar ve sınır denetimi sabit kaldı. P22'nin komşu morfoloji özellikleri ve P23'ün etiket değişiklikleri eklenmedi. P21 kararlı modelinin ağırlıkları değiştirilmedi; P26 ayrı bir A3 modeli olarak eğitildi.

## Eğitim ve doğrulama düzeni

P21'in **210096 doğal eğitim örneği, 944360 aday satırı**, anahtar sırası ve pozitif etiketleri birebir kullanıldı. P21'in eski özellik matrisi korunup yeni 37,534,755 sıfır olmayan değeri içeren 262.144 boyutlu grup eklendi. Toplam model boyutu 1.310.720. Mevcut 576 yazılmış TRAIN örneği ve 1.494 aday satırı da aynı hedeflerle kullanıldı. Tek adaylı veya doğru adayı olmayan örnekler sıralama kaybına yeni bir eğitim hedefi olarak sokulmadı; gerçek çalıştırma ve A2 değerlendirmesinde kaldı.

P26'nın bütün ağırlıkları sıfırdan birlikte eğitildi: doğal koşullu CE + .02 yazılmış CE, L2=1e-6, eşli kayıp 0; L-BFGS-B en çok 250 adım, ftol=1e-9, gtol=1e-5, maxcor=10. Aynı P21 eğitim tarifi 127 adımda yakınsadı; amaç kaybı 1.29460398 → 0.01629650. Eğitim kaybının düşmesi değerlendirme başarısı sayılmadı.

Yeni A3 ile CALIB tahminleri yeniden üretildi. **A2 de bu yeni tahminlerle yeniden eğitildi:** aynı temel lojistik L2=.001, ardından sabit temel logit üstündeki bağlam kanıtı L2=.01. Eski 24 CALIB fit ve 17 eşik belgesi ayrımı kullanıldı. Yeni eşik `0.878118514002369`; P21 ile aynı ≥300 kabul/≥5 belge/tek taraflı Wilson alt skor ≥.99 ve eşit puanı bölmeme kuralı. Bu ölçüt nüfus doğruluğu garantisi değildir. P25 kalibrasyonu uygulanmadı; yeni seçiciye eski P21 güven kapısı bağlanmadı.

Yeni A2, yeni A3 ağırlık/kod kimliğine ve donmuş A1 sözleşmesine bağlı. Yanlış model çifti yüklenemiyor. P21'in uygunluk, özel ad ve sınır korumaları geçerli. Yeni A2, tarihsel P21 güven hesaplama fonksiyonlarını yeni öğrenilmiş katsayılarla kullanır; çıktıdaki tarihsel neden adları model kimliğinin yerine geçmez.

Tarif ve eğitim dosyalarının özetleri model öğrenilmeden önce sabitlendi. P21 TRAIN dışlama planı ve P25 belge/bağlam ayrımı denetimi korundu. DEV tekrar kullanılan geliştirme verisidir; bağımsız yeni test iddiası yok. Kapalı TEST açılmadı, kaynak etiketi değiştirilmedi.

## Birincil ölçüm: kapıdan önce doğru seçim

Aynı 36 DEV belgesindeki **1.985 cümle ve 23.478 kaynak sözcük**:

| Sürüm | Doğru seçim | Doğru tam MORPH kabul | Uyuşmaz kabul | Belirsiz kabul | Tam sözcük BPE |
|---|---:|---:|---:|---:|---:|
| P21 | 21071 | 19293 | 174 | 3 | 3898 |
| P26 | 21015 | 19270 | 174 | 3 | 3921 |

Her iki sürümde ayrıca 110 bölünmüş kaynak sözcük var; 2'sinde bazı MORPH alt aralıkları bulunuyor. Alt parçalar tam sözcük başarısı sayılmadı. Sabit A1'de erişilebilir kaynak hedefi 21634; P26'da 21634. Doğru aday mevcutken seçilemeyen kaynak hedefi 563 → 619.

Toplam **246 kaynak sözcükte seçilen yol değişti**: 82 doğru seçim kazanıldı, 138 kaybedildi. Birincil doğru seçim farkı -56; belge düzeyinde 2.000 eşlenmiş yeniden örneklemenin betimsel %95 aralığı [-90.0, -24.0]. Bu karşılaştırmada A3 geriledi. Referans yarı otomatik olduğundan bu sayılar insan tarafından doğrulanmış dilbilimsel hata sayısı değildir.

Doğru kabulde 207 kazanım, 230 kayıp var. Fark -23; belge aralığı [-72.0, 22.0]. Toplam riskli kabul sayısı aynı görünse de **33 eski riskli kabul kalkıp 33 yeni riskli kabul geldi**. Risk burada referans uyuşmazlığı ve belirsiz kabulün toplamıdır. Toplamın korunması eski hataların aynen korunduğu veya yeni hata oluşmadığı anlamına gelmiyor.

Kabul/ret değişimlerinin 105 tanesinde seçilen yol da değişti; 394 tanesinde yol aynı kaldı. Bu, yeni A3'ün etkisiyle yeniden eğitilen A2'nin etkisini birbirine karıştırmadan incelenebilir kılar; ayrı A2 karşı olgusal deney sonucu değildir.

| TRAIN yüzey görülmesi | Sözcük | Doğru seçim P21 → P26 | Doğru kabul | Riskli kabul |
|---|---:|---:|---:|---:|
| seen | 18343 | 17418 → 17376 | 17167 → 17130 | 118 → 111 |
| unseen | 5135 | 3653 → 3639 | 2126 → 2140 | 59 → 66 |

Görülmemiş yüzeylerde de doğru seçim azaldı. Bu deney, çekimli komşulardan karakter parçalarıyla daha iyi genelleme hipotezini desteklemedi. Sonradan yapılan seçim değişimi tanısı: `{"gains": {"events_or_scope": 31, "root_or_root_POS": 51}, "losses": {"events_or_scope": 46, "root_or_root_POS": 92}}`. Bu bulgularla modele ek istisna yazılmadı.

## Gerçek çalıştırma ve regresyonlar

Sekiz test geçti: harf dizilerinin paylaşılması, yeni ipuçlarının noktalama sınırı, konum/uzunluk davranışı, eğitim satırı–runtime özellik eşitliği, sıfır yeni ağırlıkla P21'in puanlarını birebir üretme, yeni modelin matris–runtime puan uyumu, yanlış A3/A2 çiftini reddetme ve sabit BPE korumaları.

İki gerçek tokenizer bütün 1.985 cümlede çalıştı. P26'nın **23.119 birimdeki önerileri ve kabul kararları**, kayıtlı değerlendirmeyle birebir uyumlu. Seçilen her yol mevcut P21 A1 aday kümesinde fiziksel kök/ek parçalarıyla bulundu. Bütün 345.127 ID, 256 byte değeri ve 76 ek ham metin doğrulandı; reddedilen aralıklardan MORPH ID sızıntısı 0. Ham aralıklar/sınırlar aynı. Yalnız sayı içeren cümleler de tam sayıma dahil.

| Yazılmış regresyon kümesi | Doğru seçim P21 → P26 | Doğru kabul | Uyuşmaz kabul |
|---|---:|---:|---:|
| authored216 | 179 → 188 | 141 → 151 | 17 → 15 |
| old13 | 11 → 11 | 9 → 9 | 2 → 1 |
| old32 | 27 → 26 | 15 → 15 | 4 → 4 |

Yazılmış 216 örnekte doğru seçim 179'dan 188'e yükselirken doğal DEV'de 56 doğru seçim kaybedildi. Bu, yazılmış örneklerdeki kazanımın doğal metne taşındığı iddiasını desteklemiyor. Tek başına aşırı öğrenmenin kesin tanısı değildir; örnek kümesine özgü başarıyı genel ilerleme saymamak için somut bir uyarıdır.

20 cümlede sıcak aday önbelleğiyle tek geçiş maliyeti: P21 0.298 sn / 1095 ID; P26 0.390 sn / 1097 ID. Bu küçük sıralı ölçüm genel hız kıyaslaması değildir.

Kalite koşulları: `{"more_selected_correct_source": false, "more_correct_source_accepts": false, "no_more_source_risk": true, "no_more_unit_risk": true, "no_more_authored216_mismatches": true, "no_more_old13_mismatches": true, "no_more_old32_mismatches": true}`. Birlikte geçmedi. P21/P24/P25 makbuzları, kararlı seçim ve A1 kilidi yeniden doğrulandı.

## Karar ve devam

P26 ayrı, tamamlanmış deney olarak saklandı: `from a23.model_p26 import tokenizer`. Güncel kararlı kullanım **`from turktokenizer import load_selected`** olmaya devam ediyor.

Bu karakter özelliği ailesini aynı DEV üzerinde daraltıp genişleterek sürdürmeyeceğiz. A1'i de yeniden açmayacağız. Sonraki A3 çalışması yeni bir hipotez gerektiriyor: sözcükleri ayrı ayrı puanlayan mevcut yapı yerine, cümle boyunca paylaşılan bir bağlam temsiliyle mevcut adayları karşılaştırmayı değerlendirmek. Önce veri/etiket sözleşmesi, eğitim kapasitesi ve bağımsız değerlendirme ihtiyacı belirlenmeli; P26'nın kayıplarını ezberleten ek kurallar hedeflenmemeli. Bu sonraki mimari henüz uygulanmış veya başarımı kanıtlanmış değildir.
