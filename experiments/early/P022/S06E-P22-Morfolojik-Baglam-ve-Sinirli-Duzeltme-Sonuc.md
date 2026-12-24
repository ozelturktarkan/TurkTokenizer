# P22: morfolojik bağlam ve sınırlı düzeltme

**P21 → P22: 19293 → 19289 doğru tam kaynak sözcük kabulü, 174 → 178 referans uyuşmazlığı.** Doğru kapsam %82.16; %90 hedefi henüz sağlanmadı. Önceden belirlenen kalite koşulları birlikte geçmedi. Varsayılan P6 korunuyor; tam deney `s06e_p22.Tokenizer` olarak saklandı.

## Sorunun ayrılması

Yalnız eski iç kapının 17 TRAIN fit belgesi incelendi. 247 doğru-aday-mevcut uyuşmazlığı: 101 aynı kökte işlev, 74 kök türü, 72 başka kök. Doğru öneri reddi 1.161; bunun 1.156'sı güven puanı, 5'i ad belirsizliği vetosu. Bu sayılar DEV değildir. Bazı kaynak etiketleri de şüpheli: `tarife uygulaması` içindeki `tarife` için `tarif+e` istenmesi gibi. İnceleme, kaynak etiketini veya çalışma anı analizini otomatik değiştirmedi.

Eski seçicinin bağlamı ham komşu sözcükler ve büyük/küçük harf bilgisiydi. Yeni katman, **komşuların henüz seçilmemiş bütün A1 adaylarının** olası sözcük türü, hâl, iyelik, sayı, kişi, zaman ve fiilimsi bilgilerini öğrenilen ipucu olarak kullanır. Özellik bütün adaylarda varsa ALL, yalnız bazılarında varsa SOME olur. Bir olasılık kesin komşu analizi sayılmaz. Kök adı yeni bağlam özelliklerinde ezberlenmez; kapalı kişi zamirleri dışında sözlüksel komşu kökü kullanılmaz.

±1/2 konumları ayrı; solda/sağda 3–8 arası daha uzak ipuçları ayrı kümelerdir. Virgül ve güçlü noktalama ile korumalı bölge sınırları bu yeni bağlamı keser. Sınırdan reddedilmiş alt parçalar, eksik arama ve bilinmeyen sözcükler `yalın isim` gibi varsayılan morfoloji üretmez. Destek veren hiçbir dilbilgisel komşu yoksa düzeltme tam sıfırdır. Kaynak etiket, bağımlılık başı ve seçilmiş komşu yorumları özelliklere verilmez.

## Eski davranışı koruma mekanizması

P21'in hem iç hem tam seçici ağırlıkları kendi aşamalarında sabit kaldı. Yeni puan `P21 puanı + 2*tanh(bağlam_puanı/2)` olur. Her adayın düzeltmesi [-2,+2] aralığındadır; dolayısıyla **eski kazananın puan farkı 4'ten büyükse seçimi değişemez**. Bu, düşük farkla doğru seçilmiş bütün örneklerin korunacağı garantisi değildir; onların kazanım/kayıpları ayrıca sayılır. Sıfır düzeltmeyle P21 kararları, puanları ve olasılıkları birebir yeniden üretildi.

Doğal kayıp CE + .5 KL(eski dağılım || yeni dağılım) + .1 yalnız-bağlam CE; yardımcı yazılmış TRAIN kaybı aynı bileşenlerle .02, düzeltme L2=.0001. Yalnız-bağlam kaybı, eski model eğitim hedefini ezberlemiş olsa bile yeni genel bağlam özelliklerine öğrenme sinyali verir. Eski dağılıma uzaklaşmanın cezalandırılması gereksiz oynamaları azaltmayı amaçlar; doğruluğu garanti etmez. Tüm 210.096 örnek, 944.360 aday satırı, kaynak hedefleri, sırası, P21 temel özellik matrisi ve 576 yazılmış TRAIN hedefi aynı. Yalnız 126487523 etkin öğeli, 131.072 boyutlu yeni bağlam matrisi kuruldu. A1, 345.127 ID, BPE, sözcük sınırı, referans aktarımı, frekanslar ve belge dışlamaları değişmedi.

İç düzeltme 55, tam düzeltme 49 adımda yakınsadı; tam amaç kaybı 0.136919 → 0.082292. Düzeltmenin yanında güven kapısı da yeniden öğrenildi. Kapıya eski/yeni seçim ayrılığı, eski puan farkı, sınırlı düzeltme, yeni bağlamın desteği eklendi. Temel lojistik L2=.001 ve sabit temel logit üstünde L2=.01 düzeltme korundu. İç 17 fit/17 eşik/17 değerlendirme TRAIN belgeleri; tam 24 CALIB fit/17 CALIB eşik belgeleri. Wilson tek taraflı alt skor ≥.99, en az 300 kabul/5 belge, puan eşitlikleri bölünmeden; tam eşik 0.8772221525522463. Bu kalibre olasılık veya nüfus doğruluğu garantisi değildir.

Tek deney tarifi sonuçlardan önce `experiment-freeze.json` ile sabitlendi. İç sonuçlara göre alternatif seçilmedi; tam deney de bitirildi. DEV üzerinde ayar/etiket değişikliği yok, kapalı TEST açılmadı. Bu geliştirme belgeleri daha önce kullanıldığından sonuç yeni bağımsız test tahmini değildir. BPE kotası yok.

## Düzeltme ile güven kapısını ayıran kontrol

Kontrol: aynı yeni bağlam gözlemleri, **sıfır seçici düzeltmesi** ve ayrıca öğrenilen yeni kapı. Asıl kol: öğrenilmiş sınırlı düzeltme ve kendi yeniden öğrenilen kapısı. Bu kontrol, eski P21 dağıtımının kendisi değildir. Gerçek eski P21 ayrıca kendi kapısıyla çalıştırıldı.

| İç değerlendirme kolu | Doğru kabul | Uyuşmazlık | Belirsiz |
|---|---:|---:|---:|
| control | 8560 | 64 | 2 |
| aligned | 8456 | 56 | 2 |

Tam DEV'de yalnız yeni kapılı kontrol 19254 doğru, 173 uyuşmaz, 3 belirsiz kabul verdi. Öğrenilmiş düzeltmeli P22 19289 / 178 / 3 verdi. Kontrol DEV sonucuna bakılarak alternatif model olarak seçilmedi.

## Gerçek çıktı ve kalan hata

1.985 cümle, değişmeyen 23.478 kaynak sözcük:

| Sürüm | Doğru MORPH | Referans uyuşmazlığı | Belirsiz | Tam sözcük BPE |
|---|---:|---:|---:|---:|
| P16 | 18960 (%80.76) | 180 | 3 | 4225 |
| P18 | 19331 (%82.34) | 182 | 3 | 3852 |
| P19 | 17795 (%75.79) | 100 | 3 | 5470 |
| P20 | 19263 (%82.05) | 172 | 3 | 3930 |
| P21 | 19293 (%82.17) | 174 | 3 | 3898 |
| P22 | 19289 (%82.16) | 178 | 3 | 3898 |

110 kaynak kaydı aynı tam morfolojik aralığa hizalanmaz; alt parça kabulü tam sözcük başarısı sayılmaz. P22'de bunların 2 tanesinde MORPH alt parçası bulunur. P21 → P22 eşlenmiş doğru kazanım/kayıp 128/132; uyuşmaz/belirsiz kabul ekleme/kaldırma 14/10.

Yeni katman 152 birimde öneriyi değiştirdi; doğru öneri kazanımı 34, kaybı 95. Eski puan farkı 4'ten büyük 12748 karar korunarak kaldı. Dilbilgisel komşu desteği olmayan 413 öneride düzeltme sıfır ve karar aynı. Bütün A1 erişilebilirlikleri ve referans anahtarları aynı doğrulandı.

Kapı öncesi doğru tam kaynak seçimi 21010/23.478 (%89.49); A1 doğru adaya erişim 21634. Birimlerde eksik hedef 1203, doğru aday varken yanlış seçim 625, doğru öneriye ret 1721. Bu sayılar kaynak referansıyla uyuşmayı ölçer; insan tarafından doğrulanmış semantik doğruluk değildir. Şüpheli kaynak hedefleri otomatik düzeltilmedi.

Kalite koşulları: `{"more_correct_source_than_P21": false, "no_more_source_risk_than_P21": false, "no_more_actual_unit_risk_than_P21": false, "no_more_authored216_mismatch_than_P21": true, "no_more_old13_mismatch_than_P21": true, "no_more_old32_mismatch_than_P21": true}`. Sonraki çalışma, bu sabit puan/düzeltme ayrımını kullanarak TRAIN'deki doğru aday-mevcut uyuşmazlıklarını ve güven retlerini incelemeli. Kural eklemek, düşük farkla doğru seçilmiş okumaların kaybını görünmez kılmamalı. Gerçek etiket sorunları ayrıca kanıtla ele alınmalı; modelin tahmini eğitim doğrusu yapılmamalı.

| Yazılmış hedef kümesi | Doğru seçim P21 → P22 | Doğru kabul | Hedefe aykırı kabul |
|---|---:|---:|---:|
| authored216 | 179 → 190 | 141 → 131 | 17 → 11 |
| old13 | 11 → 11 | 9 → 8 | 2 → 2 |
| old32 | 27 → 27 | 15 → 15 | 4 → 4 |

Aynı 216/13/32 yazılmış beklenti, insan gold değildir. Altı yeni test; sayısal gradyan, sıfır düzeltme eşitliği, belirsizlik/protection/sınır kontrolleri; 10532 A1/bağlam özeti eşitliği; 23.119 birim ve 23.478 kaynak kararının gerçek çıktı eşitliği; 76 ek ham metin; bütün 345.127 ID ve 256 byte değerinin geri çözümü doğrulandı. Retten MORPH ID sızıntısı sıfır, P6 giriş noktası hâlâ çalışıyor. Eski makbuzlar ve P22 eğitim dondurması doğrulandı.
