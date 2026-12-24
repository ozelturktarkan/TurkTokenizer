# P17: bağlam eğitimi ve seçici–güven kapısının ortak değerlendirmesi

**Bağlam ayrımı gelişti; toplam doğru morfolojik kabul koşulu geçmedi.** Aynı ham sözcüğün iki farklı görevini öğreten eğitim, ayrılmış sekiz kökteki 216 tekil hedef bağlamında beklenen doğru seçimi 96 → 184 yaptı. Bu bağlamlardaki beklenen hedefe aykırı kabul 88 → 8 oldu. Doğal metnin 10.805 sözcüklük iç değerlendirmesinde ise doğru kabul 8.463 → 8.426 geriledi. Bu nedenle P17 tam model/güven kapısı üretilmedi, DEV/CALIB üzerinde yeni tahmin yapılmadı ve üretim seçimi değiştirilmedi. %90+ hedefi tamamlanmadı.

## Uygulanan deney

P16'nın düzeltilmiş doğal TRAIN verisi, P11 adayları ve 345.095 ID korundu. Ek eğitim açıkça **ajan yazımı** olarak işaretlendi: 16 eğitim kökünde 288 çift; ayrı sekiz doğrulama kökünde 144 çift. Her çift aynı ham hedef sözcüğü iki farklı bağlamda ve iki farklı beklenen morfolojik yolla kullanır. Sıfatların araya girdiği üç uzaklık, iyelik/ilgi/belirtme karşıtlıkları ve zamirin sonraki isimleşmiş yükleme bağlandığı karşı örnekler vardır.

Eğitim çiftleri 576 ağırlıklı hedef örneği, 432 tekil hedef bağlamı üretir; doğrulama çiftleri 288 ağırlıklı örnek, 216 tekil bağlam üretir. Tanı sayıları tekil 216 bağlamdan hesaplandı. Bütün beklenen hedeflerin mevcut A1 adaylarında bulunduğu, fiziksel parçaları ve ID'leriyle kodlanabildiği doğrulandı. Doğru hedefi sonradan adaylara ekleme yapılmadı.

Eğitim ve doğrulama kökleri ayrıdır. Eski 13/32 tanıdaki sekiz kök iki gruptan da dışarıda bırakıldı. Yeni yazılmış hiçbir cümle doğal TRAIN cümleleriyle birebir aynı değil. Doğrulama kökleri doğal TRAIN'de bulunabilir: ayrım yalnız eklenen eğitim örneklerine ilişkindir. Doğrulama örnekleri seçici veya güven modelini eğitmedi. Bütün veri insan tarafından uzlaştırılmış altın veri olarak sunulmuyor.

Üç kol aynı 1.048.576 ağırlıklı düzende çalıştı: 524.288 yerel özellik + 524.288 bağlam özelliği. Hepsi aynı dondurulmuş P16 iç split ağırlıklarıyla başladı. Doğal ortalama koşullu çapraz entropi kaybına eklenen terimler:

- Kontrol: ek kayıp yok.
- context_ce: 0,02 × yazılmış örneklerin ortalama çapraz entropisi; mevcut bütün alternatifler yarışır.
- context_pair: aynı CE + 0,02 × iki bağlam arasındaki beklenen tercih farkının softplus kaybı.

Eşli fark matrisinin 524.288 yerel sütununun tamamı sıfırdır. Bu terim ham sözcük/kök ezberinden puan alamaz. CE terimi yerel özellikleri de güncelleyebilir. Her kolda doğal veri kaybı ve L2=1e-6 korunur. En fazla 250 L-BFGS-B adımı, ftol=1e-9, gtol=1e-5. Kontrol 0, CE 38, eşli kol 40 adımda yakınsadı. Kontrolün ağırlıkları P16 başlangıcıyla birebir aynı.

İlk çalıştırmada başlangıç kaybı float32, optimizasyon kaybı float64 hesaplandığından kontrolün kayıp-azalma kontrolü yuvarlama nedeniyle durdu (0,02008170257 karşısında 0,02008214320). İlk başarısız log ve özgün eğitim dosyası korundu. Ayrı `train_precision.py`, başlangıcı her iki hesap için float64'e dönüştürür. Veri, amaç fonksiyonu, ağırlık değerleri ve seçim koşulları değişmedi; düzeltme herhangi bir tamamlanmış P17 model/doğrulama sonucu oluşmadan sabitlendi. Hassasiyet ve birleşik gradyan testleri geçti.

## Seçici ve güven kapısı birlikte nasıl seçildi?

P16 iç öğrenme belgeleri yeniden kullanıldı. İç doğrulamadaki 51 belge, sonuçtan önce SHA256 sırasıyla 17 güven eğitimi / 17 eşik / 17 değerlendirme belgesine ayrıldı. İlk iki grup 10.447 ve 11.133 sözcük, son grup 10.805 sözcük içerir. Önceki iç öğrenme/doğrulama cümle tekrarları dışarıda tutuldu; yeni üç rol arasında birebir yinelenen cümle bulunmadığı da denetlendi.

Her seçici için güven modeli ayrı yeniden eğitildi. Frekans öncülleri yalnız doğal iç öğrenme belgelerinden gelir; yazılmış örnekler frekans sayımlarını artırmaz. Lojistik güven modeli ve eşik kuralı P16 ile aynı: L2=.001; tek taraflı Wilson alt skor ≥.99, z=1,6448536269514722, en az 300 kabul ve 5 belge. Belirsiz hedef kabulü başarı sayılmaz. BPE kotası yok.

Seçim koşulları sonuçtan önce sabitlendi: doğal değerlendirmede daha fazla doğru MORPH; kabul uyuşmazlığı + belirsiz kabul artmamalı; doğrulama köklerinde doğru seçim artmalı; sonraki yükleme bağlanma karşı örneklerinde yanlış seçim artmamalı. Her iki yeni kol son üç koşulu geçti, ilk koşulu geçemedi. `joint-selection.json` selected_arm=null. Bu değerlendirme daha önce kullanılmış TRAIN belgeleri içindeki geliştirme/model seçimidir; bağımsız TEST değildir.

## Doğal metin sonucu: aynı 10.805 sözcük

| Kol | Kapı öncesi doğru seçim | Doğru MORPH | Kabul uyuşmazlığı | Belirsiz kabul | BPE |
|---|---:|---:|---:|---:|---:|
| Kontrol | 9687 | 8463 | 61 | 2 | 2279 |
| Bağlam örnekleri (CE) | 9688 | 8426 | 58 | 2 | 2319 |
| CE + eşli fark kaybı | 9688 | 8436 | 58 | 2 | 2309 |

Bu sayılar gerçek tam tokenizer'ın DEV başarısı değil, doğal kaynak sözcükleri üzerinde iç seçici + iç güven kapısı ölçümüdür. Kaynak işlev yoluyla uyum ölçülür; insan tarafından doğrulanmış karakter sınırı/ek ID doğruluğu garantisi değildir. Bütün 32.385 iç doğrulama sözcüğünde kapı öncesi doğru seçim kontrol 28.921, CE 28.918, eşli kol 28.919'dur.

## Bağlam aktarımı: ayrı sekiz kökte 216 tekil hedef

| Kol | Beklenen doğru seçim / 216 | Beklenen doğru kabul | Hedefe aykırı kabul | Sonraki yükleme bağlanmada yanlış seçim / 72 |
|---|---:|---:|---:|---:|
| Kontrol | 96 | 81 | 88 | 38 |
| Bağlam örnekleri (CE) | 184 | 104 | 8 | 11 |
| CE + eşli fark kaybı | 180 | 105 | 11 | 11 |

CE kolu bilgisayar, saat, yüzük, tabak, tarak ve bavul köklerinde 27'şer bağlamın tamamında beklenen yolu seçti. Kalan 32 hedef uyuşmazlığı yastık (17) ve çekiç (15) köklerinde toplandı. Çıktılar yalnız iyelik/durum ayrımını değil, başka kök veya türetim yollarını da içeriyor: yastık yerine yas+PART_DIK, çekiç yerine çek+V_AGENT veya çekici/ADJ.

Bu son kümede yorum belirsizliği vardır. Örneğin “Ben çekici gördüm.” cümlesi yazılmış hedefte çekiç+belirtme olarak amaçlandı; cümle tek başına her rakip sözlüksel yorumu dışlamaz. Bu nedenle 216 bağlamdaki “yanlış” sayısı **yazılmış beklenen hedefe aykırılık** anlamındadır. Bu turdaki dondurulmuş beklentiler veya paydalar sonuçtan sonra değiştirilmedi; bu örnekler otomatik doğal kaynak düzeltmesine dönüştürülmemeli. Sonraki tanıda kök anlamını ayıran daha açık bağlamlar gerekir.

Eski bağlamlar yalnız seçim bittikten sonra incelendi; eğitime katılmadı. Aşağıdaki kapılar tam sürüm kapıları değil, P17 iç kapılarıdır:

| Küme | Doğru seçim kontrol → CE | Doğru kabul | Aykırı kabul |
|---|---:|---:|---:|
| Eski 13 bağlam | 8 → 12 | 7 → 7 | 5 → 1 |
| Eski 32 bağlam | 17 → 27 | 13 → 13 | 12 → 4 |

Eşli fark kolu bu eski iki kümede CE ile aynı sayıları verdi. Ek fark kaybının CE'ye karşı üstünlüğü gösterilmedi; sekiz kökte CE daha çok beklenen yolu seçti.

## Doğal kapsam kaybının yeri

CE iç değerlendirmede 1 seçimi düzeltti, hiçbir doğru seçimi yanlış yola çevirmedi. Doğru kabulde 2 kazanım / 39 kayıp; yeni yanlış kabul 0, kaldırılan yanlış kabul 3. Eşli kolda aynı seçim farkı, doğru kabulde 3 kazanım / 30 kayıp ve kaldırılan yanlış kabul 3 var. CE'nin kaybettiği 39 ve eşli kolun kaybettiği 30 doğru kabulün tamamında seçilmiş yol kontrolle aynı.

Seçimden sonraki tanısal çapraz uygulama, CE tahminlerine eski iç kapı uygulanınca 8.465 doğru/61 uyuşmazlık/2 belirsiz; eski tahminlere CE iç kapısı uygulanınca 8.425 doğru/59 uyuşmazlık/2 belirsiz verdi. CE'nin 39 kaybının 34'ü yeni kapının eski tahminlere uygulanmasında da, 5'i eski kapının yeni tahminlere uygulanmasında da kayboluyor. Bu kümeler toplamsal nedensel ayrıştırma değildir. Yine de bu bölümdeki kabul kaybının doğru analizlerin bozulmasından gelmediğini açıkça gösterir.

Bu çapraz kombinasyonlar seçim bittikten sonra yapılan tanıdır. Yeni kapı adayı seçmek veya eski kapıyı yeni seçiciye üretimde bağlamak için kullanılmadı; modelle değişen güven davranışı bağımsız olarak sınanmış değildir.

## Sonraki uygulama noktası

1. Bağlam örnekleriyle öğrenme korunabilecek bir adaydır; ayrı eşli kaybı zorunlu sayma. Yeni hipotez, doğal veri ile iyelik/durum gibi bağlam karşıtlıklarında güveni birlikte öğrenmek olmalı. Kök/yol desteği, yerel ve bağlamsal tercihlerin uyuşması ve sözlüksel/türetim rakipleri gibi gözlenebilir risk özellikleri ayrı denenebilir. Doğru komşu analizi veya altın sözdizim başı modele verilmemeli.
2. Güven modelinin eğitiminde seçicinin görmediği belge tahminleri kullanılmalı. İncelenmiş bağlam örneklerinin doğal frekans öncüllerini şişirmesine izin verilmemeli. Değişiklik bütün doğal sözcüklerde doğru kabul, yanlış kabul ve karşı örneklerle birlikte seçilmeli. Eşiği mevcut değerlendirme sonucuna göre gevşetmek çözüm olarak kabul edilmemeli.
3. Yastık/çekiç gibi rakip kök ve türetim yolları için daha açık anlam bağlamları hazırlanmalı. Mevcut A1 rakiplerini otomatik silme veya kaynaktaki her eş adlı sözcüğü aynı köke yeniden etiketleme. Ek görevini ayırma ile kök anlamını ayırma iki ayrı tanı olarak izlenmeli.
4. Bu yeni koşullar TRAIN iç seçiminde birlikte geçerse tam seçici + kapı yeniden eğitilip değişmeyen DEV üzerinde gerçek tokenizer çalıştırılmalı. %90 hedefi bütün sözcükler üzerinde doğru kabul olarak kalmalı; bu dar bağlam yüzdesiyle karıştırılmamalı.

## Doğrulama ve sürüm durumu

Üç test (kök ayrımı, birleşik kayıp gradyanı, sayısal hassasiyet), üç yakınsayan eğitim, eşli yerel özellik iptali, doğal hedeflerde üç modelin codec roundtrip denetimi, eski 45 hedefte iç kapı/ID denetimi, 345.095 ID'nin birebir korunması ve bütün byte değerlerinin BPE roundtrip kontrolü tamamlandı. P6 seçili giriş yüklenip roundtrip yaptı. P9–P16 eski makbuzları, P17 eğitim ve hassasiyet sabitlemeleri doğrulandı. Kapalı TEST açılmadı.

P17'nin üç iç ağırlık dosyası ve üç iç güven modeli inceleme için korunur. **Tam P17 modeli ve deploy edilebilir güven kapısı yoktur.** `s06e_p17.py` hazırlanmış deney iskeletidir; bu tur sonunda kullanıma hazır yeni tokenizer değildir. P16/P14 sonuçları ve mevcut üretim seçimi değiştirilmedi. Rapor, karar, veriler ve kaynaklar `results_architecture_p17/release-receipt.json` ile sabitlenir.
