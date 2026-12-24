# P21: sıfat -CA adayları, temsil düzeltmesi ve ortak yeniden eğitim

**P20 → P21: 19263 → 19293 doğru tam kaynak sözcük kabulü; 172 → 174 referans uyuşmazlığı.** Doğru morfoloji kapsamı %82.17. %90 hedefi henüz sağlanmadı. Önceden sabitlenen P20 karşılaştırma koşulları birlikte geçmedi. Varsayılan P6 aynı; `s06e_p21.Tokenizer` tam eğitilmiş deney olarak saklandı.

Rapor notu: P16/P18 sonuçlarının farklı JSON konumu, yalnız rapor aşamasında `report_compat.py` ile okunmuştur. İlk okuma hatası ve uyarlama `report-compatibility.json` içinde kayıtlıdır; dondurulmuş kaynaklar, eğitim ve ölçümler değişmedi.

## Hangi boşluk düzeltildi?

Yalnız seçiciye ayrılmış TRAIN belgelerindeki ilk tarama, 269.012 bilinen/sınırdan geçen hedefte 11.535 eksik aday buldu: 4.101 yerel yol yok, 3.921 kök türü uyuşmazlığı, 2.407 kök uyuşmazlığı, 1.106 aynı kökte ek yolu uyuşmazlığı. Bunların tamamı gramer hatası değildir. Kaynağın zamiri isim sayması, özel adı sıradan isim göstermesi veya `ikinci` köküne yüzeysiz ikinci bir sıra eki istemesi yeni yanlış adaylarla karşılanmadı.

Bu deney, başvuru gramerinde doğrudan belgelenmiş iki sıfat türetimini tamamladı: ADJ → ADV `Ly` (DERIV_MANNER_CA) ve ADJ → ADJ `AsIf` (CONV_CASINA). Kanıt, sabit `upstream/base/data/TurkishMorphotactics.java` 871–876 satırlarıdır. `açıkça`, `doğruca`, `sessizce`, `yavaşça` gibi biçimler hem mevcut sözlüksel/eşitlik okumalarını hem yeni türetim yollarını taşıyabilir. Bir adayın geçerli olması bağlamdaki doğru seçenek olduğu anlamına gelmez.

Eksiklik üç yerdeydi: mevcut `-CA` kayıtlarının giriş türleri sıfatı dışlıyordu; eski AsIf çalıştırıcısı yalnız fiilden `-CAsInA` bekliyordu; köprü de bütün CONV_ etiketlerini ADV olarak yorumluyordu. Sekiz yeni kayıt ADJ girişini ve gerçek çıkış türünü açıkça belirtir. AsIf geçmişinde AsIf/Ly/yapan adı/With/JustLike varsa yeni AsIf engellenir; Without izinlidir. Eski fiil kuralına dokunulmadı. Eski `isE` yürütme sınıfı kullanıldı; yeni kayıtların giriş/çıkış türleri ve işlev ID'leri ayrıca tanımlıdır. Dört allomorfun ünlü uyumu ve sertleşmesi mevcut fonolojik denetimden geçer. Her yorum gerçek kayıt dizisiyle yeniden yürütülür.

## Aday ve ID hesabı

- 74967 eski benzersiz yüzeyin 6061 tanesi güvenli önbellek yenileme üst kümesine girdi. Bu filtre yalnız yeni ek yüzeyinin ham sözcükte bulunabilmesini sınar; analiz veya kabul kararı vermez.
- 317 yüzeyde 806 yeni işlev yolu üretildi. Kaybolan eski işlev yolu 0; eksiksizken eksik hâle gelen arama 0.
- Yeni fiziksel yol 813; mevcut köklerle ID olarak kodlanabilen 813. Varsa diğer sözlük boşlukları ayrıca kayıttadır.
- Eski 345095 ID aynı sırada ve aynı yüzey/anlam kayıtlarıyla korundu. Sekiz kayıt × dört harf büyüklüğü biçimi = 32 yeni sabit ek ID'si; toplam 345127. BPE ve kök sözlüğü aynı. Girdiye göre ID üretilmez.
- İlk TRAIN boşluk kuyruğunda 205 hedef artık değişmemiş kaynak işlev yolu ve fiziksel ID tanığıyla erişilebilir; 11330 boşluk kalıyor. Bu kaynakla uyuşma hesabıdır, insan anotasyonu değildir.

## Birlikte yeniden eğitim

P20 belge ayrımı, ham bağlam hazırlığı, sınır kapısı, özellikler, kaynak etiketler ve frekanslar korundu. Noktalama içinden hedef aktarımı P20'nin eski aday tanığını kullanmaya devam eder; yeni A1 adayları yeni referans doğruluğu üretmez. Doğal eğitim matrisinde 208107 örneğin özellik satırları aynen taşındı; 1750 eski örneğin aday listesi yeniden kuruldu; 239 örnek eklendi. Önceki 209857 örneğin hiçbiri kaybolmadı. Yeni toplam 210096 örnek/944360 aday satırı. Yeni erişilebilir hedef 233; bunların iç seçici fit grubundaki sayısı 205.

P17 yazılmış TRAIN aday kümelerinin değişmediği denetlenerek aynı yardımcı matris kullanıldı. İç/tam seçiciler sıfırdan doğal CE + .02 yazılmış TRAIN CE, pair0, L2=1e-6 ile eğitildi. İç 166, tam 169 adımda yakınsadı; tam kayıp 1.294604 → 0.021374. Her seçici için kapı tekrar öğrenildi: temel lojistik L2=.001, sabit temel logit üstünde L2=.01 düzeltme. İçte aynı 17 fit/17 eşik/17 değerlendirme TRAIN belgeleri; tamda 24 CALIB fit/17 CALIB eşik belgeleri. Tek taraflı Wilson alt skor ≥.99, en az 300 kabul/5 belge, eşit puanlar birlikte; eşik 0.8818065520447349. Bu nüfus doğruluğu garantisi veya kalibre olasılık iddiası değildir. BPE kotası yok.

İç kontrol, **P20 iç seçici ağırlıkları + P21 adayları + yeniden öğrenilmiş kapı** kullanır. Böylece iki kolun farkı yeni adaylarla seçici yeniden eğitiminin etkisidir; eski P20 dağıtımının tamamı değildir.

| İç değerlendirme kolu | Doğru kabul | Uyuşmazlık | Belirsiz kabul |
|---|---:|---:|---:|
| control | 8567 | 61 | 2 |
| aligned | 8555 | 61 | 2 |

Tek tarif, kaliteye göre değiştirilmeden iç ve tam eğitimde bitirildi. `experiment-freeze.json` yeni eğitim sonuçlarından önce sabitlendi. DEV üzerinde ayar/etiket değişikliği yok; kapalı TEST açılmadı. DEV ve bu geliştirme grupları daha önce kullanıldığı için sonuç yeni bağımsız test tahmini değildir.

## Gerçek çıktı karşılaştırması

1.985 DEV cümlesi, değişmeyen 23.478 kaynak sözcük paydası:

| Sürüm | Doğru MORPH | Uyuşmazlık | Belirsiz | Tam sözcük BPE |
|---|---:|---:|---:|---:|
| P16 | 18960 (%80.76) | 180 | 3 | 4225 |
| P18 | 19331 (%82.34) | 182 | 3 | 3852 |
| P19 | 17795 (%75.79) | 100 | 3 | 5470 |
| P20 | 19263 (%82.05) | 172 | 3 | 3930 |
| P21 | 19293 (%82.17) | 174 | 3 | 3898 |

110 kaynak kaydı aynı tam morfolojik aralığa hizalanmaz; alt parça kabulü tam sözcük başarısı sayılmaz. P21'de bunların 2 tanesinde MORPH alt parçası vardır. P20'nin eski adaylarıyla gerçek çıktıları yeniden üretildi; eski modele yeni adaylar verilerek kıyas değiştirilmedi. P16/P18/P19/P20 kararları aynı id/token/ham yüzey/hedefle eşlendi. P20'ye göre 68 doğru kazanım, 38 doğru kayıp; 5 yeni uyuşmaz/belirsiz kabul, 3 kaldırılan uyuşmaz/belirsiz kabul.

Aynı 23.119 birim referansında P20 doğru/uyuşmaz/belirsiz 19265/172/3; P21 19295/174/3. P20 ve P21 referans anahtarları, kaynak kökeni, sınırları ve offset'leri ayrıca birebir doğrulandı.

DEV'de 14 hedef ilk kez A1'de bulunuyor; bunların 13 tanesi doğru seçildi, 11 tanesi doğru kabul edildi. Genel seçici doğru kazanımı/kaybı 22/8; yeni ek üst kümesi dışındaki yüzeylerde 8/8. Yeniden eğitim bütün ağırlıkları etkilediğinden toplam değişim yalnız yeni ekli kelimelerin sayısına indirgenmez.

## Kalan darboğaz ve koşullar

Kapı öncesi doğru tam kaynak sözcük seçimi 21071/23.478 (%89.75); A1 doğru adaya erişim 21634. Gerçek birimlerde eksik A1 hedefi 1203, doğru aday varken yanlış seçim 564, doğru öneriye ret 1778. Bu aile eksik yolları kapatır; tüm sözlüğü, birleşik sözcükleri veya bağlam seçimini çözmez.

Önceden belirlenen P20 koşulları: `{"more_correct_source_than_P20": true, "no_more_source_risk_than_P20": false, "no_more_actual_unit_risk_than_P20": false, "no_more_authored216_mismatch_than_P20": true, "no_more_old13_mismatch_than_P20": true, "no_more_old32_mismatch_than_P20": true}`. Eski P18/P19 kıyası: `{"P18": {"more_correct": false, "no_more_source_risk": true}, "P19": {"more_correct": true, "no_more_source_risk": false}}`. Geri çözümün kusursuz olması anlamsal hata yok demek değildir; referans uyuşmazlıkları açıkça sayılır. Sonraki çalışma TRAIN'de kalan gerçek temsil/kök boşluklarını kaynak sorunlarından ayırmalı ve seçicinin doğru aday varken yaptığı hataları gruplamalı. Yeni aday eklemenin daha önce doğru seçilen kök/türetim yollarına etkisi her tur bu şekilde ölçülmeli. Eşiği gevşetmek tek başına doğru seçim tavanını yükseltmez.

| Yazılmış bağlam hedefi | Doğru seçim P20 → P21 | Doğru kabul | Hedefe aykırı kabul |
|---|---:|---:|---:|
| authored216 | 179 → 179 | 142 → 141 | 18 → 17 |
| old13 | 11 → 11 | 9 → 9 | 2 → 2 |
| old32 | 26 → 27 | 15 → 15 | 4 → 4 |

Bunlar 216/13/32 aynı yazılmış beklentidir, insan gold değildir. 12 yapısal test (5 yeni gramer, 7 mevcut sınır), 744 taze A1/önbellek karşılaştırması, 1.985 cümlede iki gerçek runtime, 23.119 birim ve 23.478 kaynak karar eşitliği, 76 ek ham metin, eski bütün ID'ler ve 256 byte değeri geri çözümü doğrulandı. Retten MORPH ID sızıntısı sıfır. P6 seçili giriş hâlâ yükleniyor. Eski makbuzlar ve P21 eğitim dondurması doğrulandı.
