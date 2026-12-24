# P23: eğitim etiketlerini ayırma ve yeniden eğitim

**P21 → P23: 19293 → 19270 doğru tam kaynak sözcük kabulü; 174 → 176 referans uyuşmazlığı.** Doğru kapsam %82.08; %90 hedefi henüz sağlanmadı. Kalite koşulları birlikte geçmedi. Varsayılan P6 korunuyor; bu tam deney `s06e_p23.Tokenizer` girişinde saklandı. P22'nin başarısız yeni bağlam katmanı kullanılmadı.

## Hangi girdiler düzeltildi?

P21'in önceden incelenmiş 17 TRAIN kapı-fit belgesindeki **247 doğru-aday-mevcut uyuşmazlığın tamamı** cümle bağlamıyla incelendi:

| Karar | Kayıt |
|---|---:|
| Açık kaynak hatası; tam cümleye özgü düzeltme | 92 |
| Bağlamın desteklediği gerçek model hatası | 82 |
| Kök/türetim/tür temsili çözülememiş | 57 |
| Gönderge veya kapsam belirsiz | 15 |
| Bozuk yüzey; eğitim hedefi karantinaya alındı | 1 |

Ayrıca tarife ailesinin **TRAIN'deki 23 kullanımının tamamı** okundu. Uyuşmazlık kuyruğu dışındaki `tarifeleri ... hazırlıyor` örneğinde bir belirtme/iyelik hatası daha düzeltildi. Toplam **93 düzeltme ve 1 karantina** uygulandı. Her kayıtta eski kaynak etiketi, yeni hedef, cümle, belge, kaynak satırı, cümle özeti ve gerekçe bulunuyor. Kaynak dosyaları değiştirilmedi; yeni TRAIN adaptörü eski etiketi de koruyor. Yüzeye bağlı toplu değiştirme kuralı yok.

Örnekler: ücret çizelgesindeki `tarife`, `tarif+e` olmaktan çıkarıldı; `doktorunuz kıyaslayacak` içindeki doktorunuz ikinci çoğul iyelikli özne yapıldı; `kimlerin ... kullanması` ve `yılların başı` genitif olarak işlendi. `Evleri yağma edip`, `bir günü ... ayırıyor`, `farklı karakterleri canlandırmak` örneklerinde kaynak ve seçici birlikte hatalıydı. Kuyrukta **9 yeni hedef mevcut model önerisinden de farklı**. Model önerisini eğitim doğrusu sayan bir yöntem kullanılmadı.

`Özledir` yüzeyi bağlamda `özeldir` yazım hatası görünüyor; ham metni değiştirmeden buna kesin anlam yolu atanmadı. Bu tek hedef doğal eğitimden çıkarıldı. Diğer 72 çözülemeyen kayıt bu turda korunuyor; doğru olarak onaylanmış değiller. Özellikle sözlükselleşmiş kök/üretken türetim ve çoğul iyelik kapsamı ayrı bir temsil kararı gerektiriyor.

Bu, **ajanın bağlam incelemesi**; bağımsız insan gold'u değildir. Seçki model uyuşmazlıklarından geldiği için 92/247 oranı bütün veri kümesinin etiket hata oranı değildir. Eski P21/P22 ölçümleri yeniden yazılmadı; DEV, CALIB ve kapalı TEST etiketleri değiştirilmedi. Kapalı TEST okunmadı.

## Eğitim etkisini nasıl ayırdık?

A1, bütün 345.127 ID, BPE, ham bağlam, sözcük sınırı koruması, seçici özellikleri ve P17'nin 576 yazılmış eğitim hedefi aynı kaldı. P21'in 944360 satırlı özellik matrisi değişmedi. 93 örneğin yalnız pozitif aday etiketi değişti; 1 örnek çıkarıldı. Tam eğitim 210095 örnek / 944357 aday satırı kullandı. TRAIN frekansları aynı kesin değişikliklerle güncellendi.

94 kaydın hepsi iç seçici eğitimine ayrılmayan **TRAIN kapı-fit belgelerinde**. İç seçicinin bütün girdileri aynı olduğu sayısal olarak doğrulandı; P21 iç ağırlıkları ve önerileri birebir tekrar kullanıldı. Kontrol kapısı eski etiketlerle, yeni kapı düzeltilmiş fit etiketleriyle eğitildi. Eşik ve değerlendirme belgelerinin etiketleri değişmedi. İncelenmiş fit örneklerini yeniden etiketleyince artan uyum, yeni tahmin başarısı sayılmadı.

| Değişmeyen iç değerlendirme belgeleri | Doğru kabul | Uyuşmazlık | Belirsiz |
|---|---:|---:|---:|
| control | 8555 | 61 | 2 |
| aligned | 8326 | 72 | 3 |

Tam seçici sıfırdan tek sabit tarifle yeniden eğitildi: doğal CE + .02 yazılmış CE, L2=1e-6; en çok 250 L-BFGS adımı, ftol=1e-9, gtol=1e-5. 164 adımda yakınsadı; amaç kaybı 1.294605 → 0.021308. Kapı da gerçek yeni öneriler üstünde yeniden eğitildi: temel L2=.001, sabit temel logit üstünde kanıt katmanı L2=.01; 24 CALIB fit/17 eşik belge. Aynı Wilson tek taraflı alt skor ≥.99, en az 300 kabul/5 belge ve eşit puanları bölmeme kuralı. Tam eşik 0.8833644625330992; bu nüfus doğruluğu garantisi değildir. Sonuçlardan önce tarif ve dosya özetleri sabitlendi; iç sonuca göre varyant seçilmedi ve DEV üzerinde ayar yapılmadı.

## Değişmeyen ölçümde gerçek çıktı

1.985 cümle ve aynı 23.478 kaynak sözcük:

| Sürüm | Doğru MORPH | Uyuşmazlık | Belirsiz | Tam sözcük BPE |
|---|---:|---:|---:|---:|
| P21 | 19293 (%82.17) | 174 | 3 | 3898 |
| P22 | 19289 (%82.16) | 178 | 3 | 3898 |
| P23 | 19270 (%82.08) | 176 | 3 | 3919 |

110 kaynak kaydı tam tek morfolojik aralığa hizalanmaz; bunlardan 2 tanesinde MORPH alt parçası vardır. Alt parçalar tam sözcük başarısı sayılmadı. P21'e göre eşlenmiş doğru kabul kazanımı/kaybı 20/43; riskli kabul ekleme/kaldırma 4/2.

Kapı öncesi doğru tam kaynak seçimi 21071/23.478; A1 erişimi 21634. Birimlerde eksik doğru aday 1203, doğru aday varken yanlış seçim 564, doğru seçilmiş öneriye ret 1801. Bu sayılar değiştirilmemiş yarı otomatik referansla uyumdur; insan tarafından doğrulanmış semantik doğruluk değildir.

| Yazılmış beklenti kümesi | Doğru seçim P21 → P23 | Doğru kabul | Uyuşmaz kabul |
|---|---:|---:|---:|
| authored216 | 179 → 179 | 141 → 142 | 17 → 16 |
| old13 | 11 → 11 | 9 → 9 | 2 → 2 |
| old32 | 27 → 27 | 15 → 15 | 4 → 4 |

Kalite koşulları: `{"more_correct_source_than_P21": false, "no_more_source_risk_than_P21": false, "no_more_unit_risk_than_P21": false, "no_more_authored216_mismatch": true, "no_more_old13_mismatch": true, "no_more_old32_mismatch": true}`.

## Doğrulama ve devam

Dört test geçti: bütün inceleme kararları ve fiziksel A1/ID tanıkları; eskimiş bağlamı reddetme ve girdiyi yerinde değiştirmeme; TRAIN'de tam 94 etiket değişimiyle ham kaynak alanlarını koruma; DEV/CALIB birebir eşitliği. Gerçek tokenizer, 23.119 birim ve 23.478 kaynak kararında değerlendirme kayıtlarıyla aynı. Bütün 345.127 ID korundu, tüm byte değerleri ve 76 ek ham metin kayıpsız geri çözüldü. Reddedilmiş birimlerden MORPH ID sızıntısı sıfır. P6 giriş noktası çalışıyor. Eski deney makbuzları ve yeni eğitim dondurması doğrulandı.

Sonraki çalışma için 82 model hatası somut karşı örnekleriyle ayrı kaldı. 57 temsil belirsizliğini modelin seçimine göre kapatmak yerine, sözlükselleşmiş kök ile üretken türetim ve aynı morfolojik olayın kapsamı için tutarlı hedef sözleşmesi kurulmalı. 15 bağlam belirsizliği tek doğru varmış gibi kullanılmamalı. Bu kararlar bütün verinin temizlendiği anlamına gelmiyor; 93 kesin düzenlemenin genelleme etkisi yukarıdaki değiştirilmemiş değerlendirmeyle ölçüldü.
