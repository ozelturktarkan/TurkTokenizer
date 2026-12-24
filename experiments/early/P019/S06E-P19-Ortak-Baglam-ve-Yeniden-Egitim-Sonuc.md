# P19: ortak bağlam ve birlikte yeniden eğitim

**Eğitim/ölçüm ile gerçek tokenizer arasındaki bağlam tutarsızlığı giderildi; kalite hedefi geçilmedi.** Aynı 23.478 kaynak sözcükte P18 → P19 doğru morfolojik kabul 19.331 → 17.795 (%82,34 → %75,79), referansla uyuşmayan kabul 182 → 100, referansı çözülemeyen tam sözcük kabulü 3 → 3. Daha az hata, 1.536 doğru kabul kaybıyla elde edildi. %90+ doğru kapsam sağlanmadı. P19 tam model ve kapısı deney olarak saklandı; varsayılan üretim seçimi P6.

## Uygulanan değişiklik

`context_p19.prepare_text`, ham metni ve karakter aralıklarını koruyan tek bağlam hazırlayıcısıdır. P18'in noktalama bölme ve kod/URL koruma davranışını kullanır. `pipeline_p19`, A1 aday üretimi, seçici önerisi ve kapı sonrası ID üretimini ortaklaştırır. Doğal eğitim matrisi, iç değerlendirme, CALIB ve gerçek `s06e_p19.Tokenizer` bu aynı bağlamı görür. Kaynak metinde özgün boşluk düzeni bulunmadığından kaynak tokenler tek boşlukla birleştirilir; ayrıca özgün ham metin örneklerinde boşluk/Unicode kontrolleri yapılır.

Kaynak hedefi yalnız tam aynı aralıktaki WORD/ABBREVIATION birimine verilir. Bölünmüş veya korumalı bir kaynağın hedefi alt parçalara kopyalanmaz. A1 adayları, kök/ek ID'leri, yerel ve bağlamsal özellik tanımları korunur. Değişen bağlam farklı özellik değerleri üretir. Kaynak etiketleri değiştirilmedi.

27.512 TRAIN cümlesindeki eski 209.790 sıralama örneğinden 19'u tam morfolojik aralığa hizalanmadığı için kayıptan çıkarıldı. Bu 19 örneğin etiketinin yanlış olduğu iddia edilmiyor. Yeni matris 209.771 örnek ve 938.782 aday satırı içeriyor. 195.271 örneğin özellikleri yeniden kullanıldı, 14.500 örnek yeniden hesaplandı; 10.793 örnekte gerçekten değişiklik oldu (44.200 aday satırı). Korunan örneklerin hedefleri, aday sıraları ve bütün yerel özellik sütunları aynı. P17 yazılmış TRAIN matrisinin tüm hedef özellik satırlarının ortak bağlamda birebir aynı olduğu doğrulandı.

Doğal frekanslar yalnız seçici fit belgelerindeki tam hizalanmış, çözülebilir morfolojik hedeflerden çıkarıldı. Yazılmış örnekler frekansları artırmaz. Önceki iç belge grupları ve yinelenen cümle dışlamaları korunurken, gruplar arası eşdeğer görünen bağlamlar da denetlendi. Dört bağlam imzası iç roller arasında ortak; bu sayı dört yeni sızıntı bulunduğu anlamına gelmez. TRAIN ile DEV/CALIB ham bağlamları arasında eşdeğer imza bulunmadı. Bu kontrol öğrenmede heldout etiketi kullanmadı; kapalı TEST açılmadı.

## Sonuçtan önce sabitlenen eğitim

`protocol.json` ve `experiment-freeze.json`, özellikler, gözetim, belge rolleri, kayıp ve eşik kuralını eğitim sonucu çıkmadan sabitler. Bu tur sabit mimari onarım deneyidir: yapısal kontroller geçince iç karşılaştırma ve tam eğitim tamamlanır; iç sonuç kötü diye başka kapı/model seçilmez. İç ve tam seçici sıfırdan başlar. Doğal ortalama CE + .02 P17 yazılmış TRAIN CE, pair0, L2=1e-6; L-BFGS en çok 250 adım, ftol1e-9, gtol1e-5. İç seçici 162, tam seçici 159 adımda yakınsadı. Tam kayıp 1.291143 → 0.021287.

Tek kapı tarifi P18'in `anchored_evidence` yapısıdır: L2=.001 temel lojistik modele, temel logit sabit tutularak L2=.01 ek bağlam düzeltmesi. İçte aynı 17 fit/17 eşik/17 değerlendirme belgesi, tam kapıda 24 CALIB fit ve 17 CALIB eşik belgesi. Standartlaştırma yalnız etiketli uygun fit birimlerinde yapılır. Kapı fit kaybına etiketlenemeyen birimler katılmaz; eşik hesabında bütün gerçek WORD/ABBREVIATION birimleri bulunur ve etiketi olmayan kabul başarı sayılmaz. Tek taraflı Wilson alt skor ≥.99, z=1,6448536269514722, en az 300 kabul/5 belge; eşit puanlar ayrılmaz. Bu bir nüfus doğruluğu garantisi değildir. Tam eşik 0.9408491832759583; DEV'e göre yeniden ayarlanmadı. BPE kotası yok.

İç kontrol, P17'nin dondurulmuş bağlam eğitimi ağırlıkları + yeni ortak bağlamda yeniden kalibre edilen kapıdır. Eski P18 üretim politikası değildir. Doğal iç değerlendirme aynı 10.805 kaynak sözcüğü içerir:

| İç kol | Doğru tam sözcük kabulü | Uyuşmazlık | Tam sözcük belirsiz kabul | Etiketsiz alt birim kabulü |
|---|---:|---:|---:|---:|
| control | 6826 | 18 | 1 | 39 |
| aligned | 6940 | 21 | 1 | 41 |

Yeni hizalanmış eğitim +114 doğru kabul, +3 uyuşmazlık getiriyor; hata artırmama koşulu geçilmiyor. 216 yazılmış iç hedefte her iki kol 54 doğru ve 2 aykırı kabul yapıyor; seçici doğru sayısı 184 → 183. Bu kümeler daha önce geliştirmede kullanıldı, bağımsız test değil.

## Gerçek tokenizer: sabit kaynak sözcük paydası

1.985 DEV cümlesindeki 23.119 gerçek morfolojik birimin bütün önerileri ve kapı kararları, kayıtlı ölçümle birebir eşleşti. Bütün 23.478 kaynak sözcüğe izdüşüm de gerçek span kararıyla eşit. Böylece P18'deki ayrı “kaynak token bağlamı” ve “canlı bağlam” sonuçlarının karıştırılması giderildi. Aşağıdaki üç satırın hepsi gerçek tokenizer'ın aynı kaynak sözcüklere izdüşümüdür.

| Sürüm | Doğru MORPH / 23.478 | Uyuşmazlık | Tam sözcük belirsiz | Tam sözcük BPE |
|---|---:|---:|---:|---:|
| P16 | 18960 (%80,76) | 180 | 3 | 4225 |
| P18 | 19331 (%82,34) | 182 | 3 | 3852 |
| P19 | 17795 (%75,79) | 100 | 3 | 5470 |

Her sürümde 110 kaynak sözcük ayrı parçalara bölünmüş veya daha geniş korumalı aralıkta kalmıştır; doğru tam sözcük kabulüne dahil edilmez. Bazı alt parçalarında MORPH ID bulunan kaynak sayısı P18'de 88, P19'da 84. Bu kategoriler BPE sütunundan ayrıdır.

P18 → P19 eşlenmiş sonuç: **0 yeni doğru kabul, 1.536 doğru kabul kaybı; 0 yeni uyuşmaz/belirsiz tam sözcük kabulü, 82 kaldırma.** P16'ya göre 13 doğru kazanım ve 1.178 kayıp; 2 risk ekleme ve 82 kaldırma. P19 kapsam açısından iyileşme değildir.

Önceki bağlam farkını gösteren “olay bu ...” ve “'' Tatlı Hayat ''” örneklerinde P19 hâlâ sırasıyla DET ve ADJ önerisini kabul eder; kaynak hedefleri PRON ve NOUN'dur. Düzeltilen şey iki çalışma yolunun tutarlılığıdır; bu iki anlamsal uyuşmazlık düzelmiş sayılmaz. Bu DEV cümlelerine özel kural veya kaynak etiket düzeltmesi yapılmadı.

## Bütün yayımlanan morfolojik birimlerin hesabı

Tam sözcük tablosundaki “3 belirsiz”, bütün morfolojik çıktıların belirsizlik sayısı değildir. Bölünmüş alt birimlerin kendi referansları yok. P18'in sabit tokenizer'ı yeniden çalıştırılıp 23.478 eski kaynak kararı birebir üretildi; daha önce raporlanmayan alt birimler de sayıldı:

| Gerçek birimler / 23.119 | Doğru kabul | Uyuşmazlık | Tam hizalı belirsiz | Hizalanmayan belirsiz | Bilinen doğru / tüm kabul |
|---|---:|---:|---:|---:|---:|
| P18 | 19331 | 182 | 3 | 110 | 98,50% |
| P19 | 17795 | 100 | 3 | 103 | 98,86% |

P19'da 103 alt birim etiketsizken kabul ediliyor (P18:110). **Etiketsiz olmak kanıtlanmış dilbilimsel hata değildir; doğrulanmış başarı da değildir.** Kabul uyuşmazlığının düşmesi, bütün yayımlanan yorumların doğru olduğunu göstermez. CALIB eşik grubunda etiketsiz alt birim kabulü 26/9.092, DEV'de 103/18.001. Etiket kapsamı ve belge dağılımı değişimi, bir tek küresel eşikle çözülmüş değil. CALIB eşik grubundaki bilinen doğru oranı %99,18 iken DEV'de %98,86.

Örneğin `ofisi''denilen`, `Performans/başarı`, `Özcan"la` gibi kaynaklar birden fazla birime ayrılıyor. Son örnekte `la` bağımsız NOUN adayı olarak kabul edilebiliyor. Bunlar ayrı sözcükler, alıntıya bitişik ekler ve birleşik yapıları aynı sınır politikasıyla ele almanın incelenmesi gerektiğini gösteriyor. Kaynağın bütün etiketi hiçbir parçaya otomatik kopyalanmadı.

P19'un aynı tam seçicisi üzerinde zaten eğitilmiş temel kapı 17586 doğru, 98 uyuşmaz ve 3 belirsiz tam sözcük kabul eder. Sabit ek bağlam düzeltmesi +209 doğru ve +2 uyuşmazlık getiriyor. Bu sonradan yapılan tanıdır, kapı seçmek için kullanılmadı. Kapsam kaybının tamamı ortak bağlam değişikliğine veya tek bir katsayıya atfedilemez; yeni frekanslar, yeniden eğitim ve gerçek birim risk nüfusu birlikte değişti.

## Kalan hata kaynakları

Tam hizalı gerçek DEV morfolojik birimlerinde:

- Kaynak hedefi A1 adaylarında yok: 1217 (yanlış/uyuşmaz kabul 20).
- Doğru aday var, seçici başka yolu seçiyor: 562 (uyuşmaz kabul 80).
- Doğru öneri, kapıdan ret: 3263.
- Tam hizalı kaynak hedefi çözülemiyor: 81 (kabul 3).
- Kaynakla tam hizalanmayan morfolojik birim: 201 (kabul 103).

1.217 aday boşluğu, eski P18'in kaynak token düzeyindeki 1.678'iyle aynı nüfus değildir. Yeni hesap 450 tam non-morfolojik ve 110 bölünmüş/korumalı kaynağı ayrı raporlar; aradaki fark aday başarımı gibi gösterilemez. Aynı kaynak paydasında A1 hedef erişimi 21620/23.478, kapı öncesi doğru seçim 21058/23.478 (%89,69). Bu seçici sabitken kapıyı tamamen açmak bile %90 doğru kabule yetmez.

## Sonraki uygulamanın somut başlangıcı

`training-alignment-review-queue.json` yalnız TRAIN'den hazırlandı: 863 bölünmüş/birleşmiş kaynak kaydı, toplam 1240 hizalanmayan morfolojik birim. Her kayıtta ham cümle, belge/iç rol, kaynak etiketi ve gerçek alt aralıklar var; birim hedefi boş ve kayıt henüz incelenmemiş olarak işaretli. Nokta, alıntı/kesme, eğik çizgi ve tire biçimleri ayrı işaretlendi; işaretler çakışabilir. DEV/CALIB örnekleri bu inceleme listesine taşınmadı.

P20'nin ilk işi bu TRAIN kuyruğundan **gerçek karakter aralıkları için güvenilir hedef üretme ve sözcük/ek grubu sınırını tanımlama** olmalı. Alıntıya bitişik ek, kısaltma, eğik çizgiyle ayrılan iki sözcük, bileşik yapı ve korumalı kod ayrı incelenmeli. Kaynakla hizalanma durumu modelin çalışma zamanı özelliği yapılamaz; gerçek kullanıcı metninde kaynak gold yoktur. Kabul politikasına eklenecek sınır/bağlanma bilgisi yalnız ham metinden üretilebilir olmalı. Kurallar TRAIN incelemesinde genel aileler için kurulmalı; yukarıdaki DEV örneklerini ezberleyen yama yazılmamalı.

Yalnız noktalama artığını ayıran bir etiket dönüşümü düşünülecekse, kaynak çözümün bütün kök/ek yüzeyinin tam bir gerçek birimde yeniden kurulması şartıyla ve incelenmiş örneklerle sınanmalı. Birden fazla morfolojik parçaya dağılan hedef otomatik çoğaltılmamalı. İnsan veya açıkça incelenmiş birim hedefi bulunmayan kabul başarı sayılmamalı; bunu çözmek için belirsizlik sütununu kaldırmak doğru değil.

Ardından eksik A1 yolları ve doğru aday varken yanlış kök/ek seçimi TRAIN kaynakları üzerinden geliştirilip seçici ile kapı birlikte yeniden öğrenilmeli. Önce grup sınırını ve gözetimini düzeltmeden küresel eşiği tekrar yükseltmek aynı kapsam kaybını büyütebilir. %90+ için hem doğru aday/seçim sayısının artması hem doğru seçilenlerin gereksiz reddinin azalması gerekiyor. Bir sonraki deneyde kaynak kapsamı, tüm gerçek birim riski, birleşik yapı sınırı ve byte/offset sözleşmesi birlikte değerlendirilmeli.

## Doğrulama ve dondurma

Beş test; sabit P18 bileşenleriyle 34 metinde birebir ID/karar/offset değişmezliği; iç ve tam seçici/kapı eğitimi; 1.985 DEV cümlesinin bütün kararlarının gerçek çıktı ile eşitliği; 76 ek ham metinde kayıpsız geri çözüm ve aralık kontrolleri; bütün 345.095 ID'nin korunması; bütün byte değerleriyle geri çözüm; P6 girişinin yüklenmesi doğrulandı. Reddedilen analizlerden morfolojik ID sızıntısı yok. Bu, kabul edilen analizlerin hatasız olduğu iddiası değildir.

Tam bağlam tanıları (beklenen yazılmış hedeflerle uyum; insan gold değil):

| Küme | Doğru seçim P18 → P19 | Doğru kabul | Hedefe aykırı kabul |
|---|---:|---:|---:|
| authored216 | 180 → 179 | 138 → 63 | 19 → 9 |
| old13 | 11 → 11 | 8 → 7 | 2 → 1 |
| old32 | 27 → 26 | 15 → 12 | 4 → 4 |

216 hedefte sonraki yükleme bağlanma karşı örneği uyuşmazlığı 3 → 1; doğru kabul 138 → 63 düştüğü için tek başına başarı diye yorumlanamaz. Bütün P18 tanı sayıları yeniden birebir üretildi; hedef/payda değiştirilmedi.

Sonradan eklenen P18 nüfus denetiminin ilk çalıştırmasında yalnız morfolojik birim içeren cümleler döngüye alındığı için toplam kaynak sayısı kontrolü durdu. Yardımcı rapor döngüsü bütün kaynak cümlelerini kapsayacak şekilde düzeltildi; ayrı retry kaydıyla 23.478 kararın tamamı geçti. İlk hata günlüğü korundu; eğitim, model, kapı veya dondurulmuş kod değiştirilmedi.

P9–P18 makbuzları ve P19 eğitim dondurması doğrulandı. Çalıştırılabilir deney `s06e_p19.Tokenizer`; model `results_architecture_p19/native-trained/model`, kapı `results_architecture_p19/admission-model.json`. `selection.json` kapsam gerilemesini ve üretime yükseltmeme kararını, `release-receipt.json` kaynak/sonuç/belge hash'lerini saklar. Sonraki sürüm P20; P8–P19 değişmez.
