# P28 — P21 seçimi sabit, roles kanıtı yalnız A2'de

**Bütün P21 A3 puanları ve analiz seçimleri birebir korundu. Doğru tam morfolojik kabul 19293 → 19323 (+30); uyuşmaz kabul 174 → 169; belirsiz kabul 3 → 3.** Deney tamamlandı; kararlı giriş P21 olarak kaldı. Birlikte değerlendirilen kalite koşulları geçti.

## Uygulanan ayrım

P27 roles kolunda doğru kabul 68 artarken doğru analiz seçimi 7 azalmıştı. P28 bu iki etkiyi ayırmak için P21'in aday motorunu, seçtiği fiziksel kök/ek yolunu ve bütün adayların toplam/yerel/bağlam puanlarını sabitledi. P27'nin TRAIN üzerinde öğrendiği 607 durum ve 226.208 komşu hedef çiftine dayalı roles tablosu yeniden eğitilmeden kullanıldı.

İleri–geri zincir hesabının 0,25 etkisi, kırpma ve yumuşatma değerleri aynı. Hesaplanan mesajlar hiçbir A3 puanına eklenmiyor. P21'in seçtiği adayın diğer bütün adaylara karşı log-odds değerinde mesajların yaratacağı değişim hesaplanıyor. Pozitif kısmı `roles_support`, negatif kısmının mutlak değeri `roles_conflict`. Tek adayda veya bütün adayların aynı mesajı aldığı durumda iki değer de tam sıfır. Her değer en çok 2; bu bir doğruluk garantisi değildir.

İki skaler yalnız A2'ye ayrı bir kanaldan veriliyor. A3 karar sözlüğüne ek alan yazılmıyor; fiziksel yol değiştirilemiyor. Aynı sözcük ve aynı analiz başka konumlarda geçse bile kanıtlar öneri nesnesinin kimliğiyle eşleniyor. Önceki cümlenin veya hazırlanmamış bir önerinin kullanılması reddediliyor. A1/345.127 ID/BPE/sınırlar/özel ad korumaları aynen geçerli.

## Tek öğrenme tarifi

P21'in mevcut A2 katsayıları da donuk. Yeni kapı, onun logit değerine yalnız iki öğrenilmiş roles katkısı ekliyor. Yeni sabit terim, kök/sözcük kimliği, frekans özelliği veya genel sıcaklık katsayısı yok. İki özellik, yalnız fit örneklerinde hesaplanan RMS ile ölçeklendi; ortalama çıkarılmadı, dolayısıyla sıfır kanıtın ek katkısı sıfır kaldı.

24 CALIB fit belgesinde, P25'te kayıtlı dört belge ayrılmış temel P21 kapısı yeniden kullanıldı. Her örneğin temel logiti, kendi belgesini öğrenirken görmemiş kapıdan hesaplandı; eş bağlam dışlamaları ve 15.604 eski OOF tanığı doğrulandı. **P25'in dört kalibrasyon katsayısı uygulanmadı.** P21 A3 ve roles tablosu CALIB üzerinde eğitilmedi. Kaynak etiketleri ve P21 hedef/projeksiyon politikası değişmedi.

Öğrenme: ortalama lojistik kayıp + .01 katsayı kareleri, sıfır başlangıç, L-BFGS-B en çok 200 adım; tek tarif, arama yok. 15604 örnek/941 uyuşmaz hedef, 5 adım. Sıfır katkı amaç kaybı 0.112634946, öğrenilmiş amaç 0.111578315. RMS `[0.2793110415870362, 0.10984692502107826]`; ölçeklenmiş katsayılar `[0.17191690455062145, -0.10595778957898457]`. Eğitim amaç kaybı gelişimi, bağımsız başarı kanıtı sayılmadı.

Gerçek kullanımda temel logit, donmuş tam P21 A2'den gelir. Daha küçük belge kümelerinde öğrenilmiş OOF logitlerinden tam kapıya bu geçiş bir sınırlılıktır. Yeni eşik `0.8852188394940301`; diğer 17 CALIB belgesinde aynı P21 ≥300 kabul/≥5 belge/tek taraflı Wilson alt skor ≥.99 ve eşit puan grubunu bölmeme kuralıyla seçildi. Bu nüfus doğruluğu garantisi veya kabul kotası değildir. DEV eşik/özellik/katsayı seçimi için kullanılmadı. Model ve protokol özetleri özellik çıkarımı ve eğitimden önce sabitlendi.

## Doğal DEV sonucu

36 belge, 1.985 cümle, 23.478 kaynak sözcük. Bunlar tekrar kullanılmış geliştirme verisidir; yeni bağımsız test sonucu değildir. Kapalı TEST geliştirmeye sokulmadı. Yarı otomatik referansla uyuşmazlık, doğrudan insan tarafından doğrulanmış hata sayısı değildir.

| Model | Doğru analiz seçimi | Doğru tam MORPH kabul | Uyuşmaz kabul | Belirsiz kabul | Tam sözcük BPE |
|---|---:|---:|---:|---:|---:|
| P21 | 21071 | 19293 | 174 | 3 | 3898 |
| P28 | 21071 | 19323 | 169 | 3 | 3873 |

A1'de erişilebilir doğru hedef 21.634 ve doğru aday mevcutken seçim hatası 563 olarak aynı kaldı. Her iki modelde ayrıca 110 bölünmüş kaynak sözcük var; alt aralık kabulü tam sözcük başarısı sayılmadı. Alt aralık sayımları gerçek runtime raporunda ayrı bulunur.

Doğru kabulde 109 kazanım, 79 kayıp. 14 eski riskli kabul kalktı; 9 yeni riskli kabul oluştu. Risk, uyuşmaz ve belirsiz kabul toplamıdır. Bütün kabul/ret değişimleri aynı seçilmiş fiziksel yol üzerinde oldu; seçim değişimi sıfır. Belge bootstrap 2.000 tekrar/tohum 2801: doğru kabul farkı %95 aralığı `[4.0, 56.0]`, risk farkı aralığı `[-15.0, 5.0]`. Aralıklar tekrar kullanılmış DEV üzerinde betimseldir.

| TRAIN yüzeyi | Sözcük | Doğru kabul P21 → P28 | Riskli kabul P21 → P28 |
|---|---:|---:|---:|
| seen | 18343 | 17167 → 17183 | 118 → 110 |
| unseen | 5135 | 2126 → 2140 | 59 → 62 |

Uygun ve etiketi çözülmüş birimlerde olasılık tanıları: `{"P21": {"eligible_resolved_units": 22393, "brier": 0.028693264767078, "log_loss": 0.10423323516490146}, "P28": {"eligible_resolved_units": 22393, "brier": 0.028467517222417936, "log_loss": 0.10302382541525401}}`. Brier/log-loss kabul edilenler üzerinde değil, bütün uygun ve etiketli birimlerde hesaplandı.

## Eşik etkisini ayıran sabit kontroller

| Önceden tanımlı kontrol | Doğru kabul | Uyuşmaz | Belirsiz | BPE |
|---|---:|---:|---:|---:|
| P21_scores_P28_threshold | 19228 | 171 | 3 | 3966 |
| P28_scores_P21_threshold | 19374 | 175 | 3 | 3816 |

Bu iki kontrol yeni bir eşik seçmedi: P21 puanlarını P28 eşiğinde ve P28 puanlarını eski P21 eşiğinde raporladı. Amaç yalnız yeni kanıt ile işletim eşiğinin etkilerini görünür kılmak. Roles kanıtı sıfır olan birimde eski A2 olasılığı aynen korunur; yeni eşik nedeniyle o birimin kabul kararı yine değişebilir.

## Doğrulama ve kayıt

11 test geçti: log-odds hesabı, nötr/sıfır davranışı, sıralama ve ortak kaydırma değişmezliği, gradyan denetimi, her A3 puanının korunması, öneri kopyalama ve konum kimliği, yanlış model çiftini reddetme, gerçek temel olasılığın korunması, sınır ve eski bağlam reddi.

Gerçek P21 ve P28 tokenizer'ları 1.985 cümlede çalıştı. **73348 adayın toplam, yerel ve bağlam puanları** birebir aynı; 23.119 birimin bütün öneri sözlükleri ve seçilmiş fiziksel yolları aynı. A2 özellikleri ve kabul kararları kayıtlı değerlendirmeyle eşleşti. Bütün 345.127 ID, 256 byte değeri ve 76 ek ham metin kayıpsız doğrulandı; ret aralıklarından MORPH ID sızıntısı sıfır. P21/P24/P25/P26/P27 makbuzları ve kararlı seçim kilidi doğrulandı.

| Yazılmış küme | Doğru seçim P21 → P28 | Doğru kabul | Uyuşmaz kabul |
|---|---:|---:|---:|
| authored216 | 179 → 179 | 141 → 136 | 17 → 16 |
| old13 | 11 → 11 | 9 → 9 | 2 → 2 |
| old32 | 27 → 27 | 15 → 16 | 4 → 4 |

20 cümle/sıcak önbellek/tek geçiş: P21 0.234 sn, P28 0.345 sn. Küçük sıralı ölçüm genel hız kıyaslaması değildir. Kalite koşulları: `{"selected_correct_unchanged": true, "more_correct_source_accepts": true, "no_more_source_risk": true, "no_more_unit_risk": true, "no_more_authored216_mismatches": true, "no_more_old13_mismatches": true, "no_more_old32_mismatches": true}`.

## Karar

P28 ayrı deney olarak saklandı: `from a23.gate_p28 import tokenizer`. Kararlı giriş `from turktokenizer import load_selected` olarak aynı. Bu turdaki ölçüm, yalnız bu iki sinyalli sabit A2 tarifini sınar; bütün roles kanıtı tasarımlarını kanıtlamaz veya elemez. Aynı DEV'ye göre katsayı, özellik veya eşik taraması yapılmadı. Yeni bağımsız başarım iddiası için tasarımda kullanılmamış ve belge/içerik örtüşmesi denetlenmiş değerlendirme gerekir. A1 ve P21 A3'ün donuk kalması kullanıcı talimatıdır; sonraki çalışma bunu kendiliğinden açmamalı.
