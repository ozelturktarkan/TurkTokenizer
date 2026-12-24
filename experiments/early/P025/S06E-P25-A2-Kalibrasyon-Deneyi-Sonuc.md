# P25 — P21 sabitken A2 kalibrasyonu

**Güven puanının kalibrasyonu iyileşti; doğru morfolojik kabul 21 sözcük azaldı, yanlış kabul değişmedi. P21 kararlı sürüm olarak kaldı.** Bu tek deney tamamlandı; sonuca bakıp yeni eşik, özellik veya katsayı taraması yapılmadı. A1 ve A3 yeniden eğitilmedi.

## Yapılan değişiklik

P21'in mevcut güven puanı, ham seçici softmax'ından ayrı öğrenilmiş bir A2 puanıydı; yine de runtime onu kalibre edilmiş olasılık olarak sunmuyordu. Bu deney bu puanın üzerine dört parametreli bir dönüşüm ekledi:

`yeni_p = sigmoid(a × clip(eski_logit, −12, 12) + b + c × görülmemiş_sözcük + d × tek_aday)`

Öğrenilen katsayılar: `[1.1527823109825728, -0.05253984749778138, -0.013514659200754515, -0.03856329069895838]`. Sözcük kimliği, belirli ek ailesi, yeni aday veya istisna eklenmedi. Parametreler `(1,0,0,0)` özdeşliğine .001 L2 ile yaklaştırıldı; sabit sınırlarla L-BFGS-B, en çok 200 adım. 16 adımda yakınsadı. Başlangıç tarifi, kaynaklar, veri özetleri ve birincil ölçüt `experiment-freeze.json` ile eğitimden önce sabitlendi.

Kalibrasyonun amacı güven sayısıyla gerçekleşen uyumu yaklaştırmaktır; tek başına aday seçimini düzeltmez. Küçük bir sonradan kalibrasyon katmanını ayrı değerlendirme fikri [Guo ve diğerleri, 2017](https://proceedings.mlr.press/v70/guo17a.html) ile ilişkilidir. Buradaki dört parametreli, grup bilgili tarif bu projeye ait deneydir; makaledeki sıcaklık ölçeklemesinin birebir uygulaması değildir.

## Veri ayrımı

Tam P21 A3 bütün TRAIN ile eğitilmiş olduğundan, o modelin kendi TRAIN tahminlerini A2 hedefi olarak kullanmak iyimser bir ölçüm riski taşır. Bu nedenle yeni A2 düzeltmesi, A3 eğitiminden ayrı **24 CALIB kapı-fit belgesindeki 15604 uygun ve çözümlenmiş birimle** eğitildi. Bunların 941 tanesinde seçilmiş yol referansla uyuşmuyordu. Kolay/doğru örnekler de dahil bütün uygun dağılım kullanıldı; hata kuyruğundan örnek seçilmedi.

Bu 24 belge, belge kimliğinin sabit özetiyle altışar belgelik dört gruba ayrıldı. Her grubun puanlarını üretirken temel A2 yalnız diğer 18 belgeyle yeniden eğitildi; P21'in aynı temel ve bağlam kanıtı tarifi kullanıldı. Puanlanan belge kendi A2 eğitiminde bulunmadı. Yeni dört parametre bütün bu grup dışı tahminlerle bir kez öğrenildi. Runtime'da yine tam, donmuş P21 temel kapısı kullanılıyor; 18 belgeyle öğrenilen ara kapılardan 24 belgeli temel kapıya geçiş bu yöntemin bir sınırlılığıdır.

Eşik ayrı **17 CALIB belgesinde** P21 ile aynı kuralla seçildi: en az 300 kabul, 5 belge ve tek taraflı Wilson alt skoru ≥.99; eşit puanlar bölünmedi. Yeni eşik `0.9047052514666858`. Bu bir nüfus doğruluğu garantisi değildir. **36 DEV belgesi** yalnız önceden tanımlanmış değerlendirme için kullanıldı; bu belgeler geçmiş deneylerde görüldüğü için yeni bağımsız test sayılmaz.

Belge kimlikleri ve mevcut tokenizer'ın gözlediği tam bağlam imzaları denetlendi. Kapı-fit/eşik/DEV ile A3'ün tuttuğu TRAIN bağlamları arasında eşleşme bulunmadı; birincil DEV ölçümünden çıkarılan cümle sayısı 0. Bu kontrol, benzer anlatım veya geçmiş deneylere göre uyarlama olmadığını kanıtlamaz. P23 etiket değişiklikleri aktarılmadı; kapalı TEST açılmadı.

## Güven puanı ile kabul kalitesi ayrı sonuçlar

Kalibrasyon ölçümü, referansı çözümlenmiş ve kapı değerlendirmesine uygun tam kaynak sözcüklerde yapıldı. Brier ve log-loss için düşük değer daha iyi; ECE 10 eşit genişlikli aralığa dayalı betimsel ölçüdür.

| Sürüm | Kalibrasyon sözcüğü | Brier | Log-loss | ECE |
|---|---:|---:|---:|---:|
| P21 | 22390 | 0.02866790 | 0.10417308 | 0.01032450 |
| P25 | 22390 | 0.02856208 | 0.10175885 | 0.00532951 |

Birincil Brier farkı P25−P21 **-0.00010582**. Belge düzeyinde 2.000 eşlenmiş yeniden örneklemenin %95 yüzdelik aralığı [-0.00018567, -0.00003649]. Bu, yeniden kullanılan DEV'in betimsel belirsizliğidir; bağımsız yeni dağılıma başarı garantisi vermez.

| Grup | Sözcük | Brier P21 → P25 |
|---|---:|---:|
| seen | 18193 | 0.01315312 → 0.01311107 |
| unseen | 4197 | 0.09592076 → 0.09553850 |
| unique | 6745 | 0.01960436 → 0.01907498 |
| ambiguous | 15645 | 0.03257544 → 0.03265223 |

Çok adaylı grupta Brier bir miktar kötüleşti. Genel ortalamanın iyileşmesi, her belirsizlik türünün daha iyi çözüldüğü anlamına gelmiyor.

Aynı 1.985 cümledeki **23.478 kaynak sözcüğün tamamı** üzerindeki gerçek kabul:

| Sürüm | Doğru tam MORPH | Uyuşmaz kabul | Belirsiz kabul | Tam sözcük BPE |
|---|---:|---:|---:|---:|
| P21 | 19293 | 174 | 3 | 3898 |
| P25 | 19272 | 174 | 3 | 3919 |

Her iki sürümde ayrıca 110 bölünmüş kaynak sözcük var; bunların 2'sinde bazı MORPH alt aralıkları bulunuyor. Alt parçalar tam sözcük başarısı sayılmadı. P25 **23 doğru kabulü kaldırıp 2 doğru kabul ekledi**; mevcut 174 uyuşmaz ve 3 belirsiz kabul aynı kaldı. Toplam doğru kabul farkı −21; belge yeniden örneklemesinin betimsel %95 aralığı −32 ile −11. Olasılık kalibrasyonunun iyileşmesini kapsam artışı diye sunmuyoruz.

Risk–kapsam eğrileri `P21-risk-coverage.json.gz` ve `P25-risk-coverage.json.gz` dosyalarında, gerçekleşen değişiklikler `routing-changes.json` içinde saklandı. Eğriler yalnız tanılama içindir; DEV üzerinde yeni eşik seçilmedi.

## A2 sınırı hakkında öğrendiğimiz

P21'in kabul ettiği 174 referans uyuşmazlığının **133** tanesinde doğru aday mevcut, **41** tanesinde mevcut aday kümesinde yok. Bunların 19 tanesi tek adaylı, 57 tanesi TRAIN frekanslarında görülmemiş yüzey. Yanlış kabul sınıfları: kök/kök türü 122, ek dizisi/kapsam 52, son tür 0.

Doğru seçilmiş fakat P21 tarafından reddedilmiş tam kaynak sözcük 1778; bunların 1762 tanesi öğrenilmiş kapının uygunluk alanında, 16 tanesi sabit korumalara takılıyor. Bu sayılar aynı yarı otomatik referansa göredir. Sabit korumalar kaldırılmadı, eksik adayı olan örneğe yeni A1 kuralı yazılmadı.

Dört parametreli dönüşüm mevcut puanı yeniden ölçekledi; yanlış seçimleri güvenilir biçimde ayıran yeni bağlam bilgisi sağlamadı. Yeni bir eşik turuyla aynı sonuçları kovalamak yerine sonraki deney A3'ün mevcut adaylar arasındaki bağlam seçimine odaklanmalı; yeni A3 kendi tahminleriyle yeniden eğitilmiş A2 ile birlikte ölçülmeli.

## Çalıştırma doğrulaması

Beş yeni test geçti: optimizasyon gradyanı, hedef bilgisi almayan sabit özellikler, grup dışı belgelerin ayrımı, yanlış seçici kimliğini reddetme ve korunmuş aralıkların BPE'de kalması. İki gerçek tokenizer bütün 1.985 DEV cümlesinde çalıştırıldı; 23.119 birimde önerilen yollar ve sınırlar aynı, yayımlanan kabul/retler değerlendirmeyle birebir uyumlu. Bütün 345.127 ID, 256 byte değeri ve 76 ek ham metin doğrulandı; reddedilen aralıklardan MORPH ID sızıntısı sıfır.

| Yazılmış regresyon kümesi | Doğru seçim | Doğru kabul | Uyuşmaz kabul |
|---|---:|---:|---:|
| authored216 | 179 → 179 | 141 → 141 | 17 → 17 |
| old13 | 11 → 11 | 9 → 9 | 2 → 2 |
| old32 | 27 → 27 | 15 → 15 | 4 → 4 |

İlk QA döngüsü yalnız MORPH önerisi olan cümlelerden yürüdüğü için iki sayı cümlesini atladı; toplam sayım denetimi bunu yakaladı. Test bütün kaynak cümlelerinden yürütülerek tekrarlandı. Eğitim, model, eşik ve referans değişmedi; başarısız ilk günlük saklandı.

20 cümlelik sıcak önbellekle tek sıralı maliyet ölçümü sonuç JSON'undadır; genel hız karşılaştırması değildir. P21 ve P24 makbuzları ile kararlı sürüm kilidi tekrar doğrulandı.

Kalite koşulları: `{"primary_Brier_improved": true, "no_fewer_correct_source": false, "no_more_source_risk": true, "no_more_unit_risk": true, "no_more_authored216_mismatches": true, "no_more_old13_mismatches": true, "no_more_old32_mismatches": true}`. Birlikte genel kalite iyileşmesi koşulları geçmedi. Kararlı genel giriş hâlâ `turktokenizer.load_selected()`; P25 ayrı deney olarak `a23.gate_p25.tokenizer()` ile çağrılabilir.
