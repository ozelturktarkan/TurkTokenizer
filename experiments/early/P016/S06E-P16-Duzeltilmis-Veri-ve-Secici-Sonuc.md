# P16: düzeltilmiş kaynakla eşit boyutlu seçici kontrolü ve yeniden kalibrasyon

P15'te hazırlanmış 21 TRAIN etiket düzeltmesi ve 1 belirsiz bağlam karantinası bu kez gerçek eğitime taşındı. Üç seçici aynı düzeltilmiş veride karşılaştırıldı. Seçilen yapı **Ortak 1.048.576**; tüm TRAIN üzerinde sıfırdan yeniden eğitildi ve güven kapısı yeni seçiciyle yeniden kalibre edildi. A1 adayları, fiziksel ek yolları, 345.095 ID ve DEV/CALIB referansları değişmedi.

Canlı DEV'de doğru MORPH 19091 (%81,31) → 18960 (%80,76); kabul uyuşmazlığı 195 → 180; belirsiz kabul 3 → 3. Önceden belirlenen üç geliştirme koşulu birlikte karşılanmadı; genel kalite kazanımı ilan edilmiyor. %90+ doğru morfolojik kabul hedefi henüz karşılanmadı. P16 ayrı deney girişidir; varsayılan P6 seçimi değiştirilmedi.

## Ne değişti ve nasıl kontrol edildi?

- Kaynak: P15'in cümle/token/ham sözcük/eski etiket/tam bağlam SHA ile sabitlenen örtüsü kullanıldı. 21 düzeltmenin her biri yeni hedefe geçti; bozuk bağlam hedefi eğitim kaybına alınmadı. Ham kaynak ve eski etiketler korunur. Bunlar ajan incelemeleridir, insan tarafından uzlaştırılmış altın veri değildir.
- Özellik anlamı: P14/P15 ile aynı. Kök/yol/ham sözcük/büyük harf/son karakterler ve gözlenen komşu sözcükler. Yeni sözdizim kuralı, sentaktik altın baş, doğru komşu analizi, sentetik eğitim cümlesi veya dinamik ID yok.
- Kapasite kontrolü: original 524.288 ortak CRC32 alanı; merged 1.048.576 ortak alan; split 524.288 yerel + 524.288 bağlam alanı. Son iki kolun toplam ağırlık sayısı eşit. 938846 aday satırının tamamında her iki büyük düzen, küçük hash alanına indirgenince orijinal özellikleri birebir üretti. Aday anahtarları ve sırası aynı.
- Eğitim matrisi: 209790 ulaşılabilir ve çok adaylı örnek. TRAIN'deki 17721 eksik olumlu hedef adaylara eklenmedi. 1442 sözcüğün kaynağı belirsiz; bunlar doğru hedef diye öğretilmedi.

## TRAIN iç seçimi

Aynı P13 belge ayrımı yeniden kullanıldı: 188901 öğrenme, 20875 doğrulama örneği; gruplar arasında yinelenen 14 örnek dışarıda. Bu daha önce kullanılmış geliştirme doğrulamasıdır. Aşağıdaki sayılar bütün sözcükler üzerindeki MORPH kabul başarısı değildir.

Her kol sıfırdan başladı; L2=1e-6, en fazla 250 L-BFGS-B adımı, ftol=1e-9, gtol=1e-5. Seçim kuralı sonuçtan önce sabitlendi: toplam doğru seçim küçük kontrolü geçmeli, iyelik/durum alt grubunda gerilememeli; uygun kollar arasında en yüksek toplam, ardından alt grup sayısı seçilir. Tam eşitlikte merged tercih edilir. Hiçbiri iyileşmese düzeltilmiş kaynakla original yeniden eğitilecekti.

| Özellik düzeni | Doğru / 20875 | İyelik-durum doğru / 4.606 | İterasyon |
|---|---:|---:|---:|
| Ortak 524.288 | 20090 | 4315 | 162 |
| Ortak 1.048.576 | 20141 | 4334 | 161 |
| Ayrı 524.288 + 524.288 | 20132 | 4333 | 159 |

Eşit boyutlu merged → split karşılaştırması: 70 düzelme, 79 gerileme. Bu sonuç yalnız bu veri/CRC düzeni için gözlemdir. Belge bazında 5.000 yeniden örneklemeli betimleyici bootstrap, doğruluk farkını yüzde puan olarak [-0.162, 0.067] aralığında veriyor. Bu aralık yeniden kullanılan doğrulama veya model seçimi yanlılığını düzeltmez; bağımsız TEST güvence aralığı değildir ve model seçiminde kullanılmadı.

Tam model 167 iterasyonda eğitildi; optimizer success=True, kayıp 1.273722 → 0.021121. P14 tam modeli 100 adım sınırı kullanıyordu. P14/P16 canlı farkı kaynak düzeltmesi, seçilmiş özellik düzeni ve tamamlanan optimizasyonun birleşik sonucudur; yalnız bir değişikliğe atfedilmiyor.

## Güven kapısı ve aynı referansta canlı sonuç

Düzeltilmiş TRAIN'den sözcük/yol öncülleri yeniden çıkarıldı. Seçici tahminleri üzerinde aynı 24 CALIB fit belgesi ve 17 eşik belgesi kullanıldı. Risk özellikleri P14 ile aynı; lojistik L2=.001, en çok 200 adım. Eşik 0.8763993277818739. Önceden sabitlenen tek taraflı Wilson alt skor ≥0,99, z=1,6448536269514722, en az 300 kabul/5 belge koşulu korundu. Bilinmeyen hedef kabulü hata sayıldı. BPE kotası yok; DEV'e göre eşik/özellik ayarlanmadı. Bu istatistiksel nüfus doğruluğu garantisi değildir.

1.985 DEV cümlesi iki gerçek tokenizer ile işlendi; P14'ün eski sonucu birebir yeniden üretildi. Aynı 23.478 sözcük ve aynı kaynak hedefleri kullanıldı.

| Canlı ölçüm | P14 | P16 |
|---|---:|---:|
| Doğru MORPH | 19091 (%81,31) | 18960 (%80,76) |
| Kabul uyuşmazlığı | 195 | 180 |
| Kabulü belirsiz | 3 | 3 |
| Tam sözcük BPE | 4079 | 4225 |
| Ayrı parçalara bölünen kaynak sözcük | 110 | 110 |

Kaynak sözcük bölünmeleri doğru sayılmadı; P16'da 87 bölünmüş kaynak sözcük bazı alt parçalarda MORPH ID taşıyor. Kaynak tokenler tek boşlukla birleştirildi; özgün ham boşluk düzeni bilinmiyor. Kaynak işlev yolu uyumu, insan tarafından doğrulanmış karakter sınırı/ek ID doğruluğuyla aynı ölçü değildir.

Sözcük düzeyi seçici doğru sayısı 21039 → 21061; 71 düzeldi, 49 geriledi. Canlı doğru kabul 101 sözcükte kazanıldı, 232 sözcükte kaybedildi.

## Doğrudan bağlam ve fiziksel ek tanıları

| Küme | Doğru öneri P14 → P16 | Doğru kabul P14 → P16 | Aykırı kabul P14 → P16 |
|---|---:|---:|---:|
| Önceden görülmüş 13 bağlam | 8 → 8 | 7 → 7 | 5 → 5 |
| Altı kökte 32 yeni bağlam | 17 → 17 | 14 → 13 | 12 → 12 |
| Düzeltilmiş 21 TRAIN bağlamı | 0 → 21 | 0 → 18 | 21 → 0 |

13 kısa bağlam daha önce görülmüştür. 32 yeni bağlam, tam model oluşmadan ve o cümlelerin model çıktısına bakılmadan sabitlendi: kalem, defter, telefon, çocuk, göz, yüz köklerinde iyelik/ilgi/belirtme karşıtlıkları. Bu kökler TRAIN'de bulunabilir; 32 cümle model, özellik veya eşik seçiminde kullanılmadı. Her hedef için mevcut A1/codec üzerinde fiziksel parça ve ID tanığı doğrulandı. İki kök için yapılan etiket onarımının öteki köklere taşınmasını inceler; nüfus doğruluğu ölçütü değildir. 21 düzeltilmiş TRAIN bağlamı model tarafından görüldü, sonuçları yalnız eğitim uyumu tanısıdır. Üç küme de ajan incelemesidir, insan altın test değildir.

## Kalan hatanın hangi aşamada olduğu

`admission-error-funnel.json`, değişmeyen yarı otomatik DEV referansına göre şu ayrımı yapıyor:

- Doğru yol A1 adaylarında yok: 1678; bunların 46 tanesi MORPH kabul edilmiş.
- Doğru yol mevcut, seçici başka yolu seçmiş: 559; bunların 131 tanesi kabul edilmiş.
- Doğru seçilmiş: 21061; bunların 2098 tanesi kapıda reddedilmiş.
- Kaynak hedefi belirsiz: 180; bunların 3 tanesi kabul edilmiş.

Bu kaynakla A1 erişimi hâlâ 21.620/23.478 (%92,09). Eksik kaynak yolu her zaman yanlış fiziksel çözüm anlamına gelmez; kaynak/temsil uyuşmazlığı da olabilir. Sonraki iyileştirme bu aşamaları ayrı izlemeli. Kabul edilen hataları yalnız genel doğrulukla gizlemek veya kapıyı gevşeterek %90 kotası doldurmak uygun değil. 617 kaynak inceleme adayı da otomatik hata listesi olarak kullanılmamalı.

Mevcut seçicinin kapıdan önceki doğru kapsamı %89,71. Dolayısıyla yalnız kapıyı değiştirerek bu sabit seçiciyle %90 doğru kabul elde etmek mümkün değil. Ayrıca 2098 doğru önerinin reddedilmesi, seçici doğruluğuyla güvenli kabul kapsamının ayrı ölçülmesi gerektiğini gösteriyor.

## Sonraki deneyin odağı

21 düzeltilmiş eğitim cümlesinin öğrenilmesi ve 13/32 bağlam tanısında doğru seçimin aynı kalması, bu düzeltmelerin genel bağlam ayrımını henüz iyileştirmediğini gösteriyor. `remaining-score-audit.json` yanlış önerilerde yerel, bağlam ve ortak hash kovalarının puanını ayırıyor: {'seen13': {'wrong_proposals': 5, 'context_only_favors_expected': 4, 'local_only_favors_selected': 5}, 'transfer32': {'wrong_proposals': 15, 'context_only_favors_expected': 11, 'local_only_favors_selected': 15}}. Bu döküm tanısaldır; hash çakışmaları nedeniyle tek başına nedensellik kanıtı değildir.

Sonraki sürümde temel deney, farklı köklerde aynı iyelik/ilgi/belirtme karşıtlığını öğreten, kaynağı gözden geçirilmiş bağlam çiftleri olmalı. Araya sıfat girmesi ve zamirin sonraki isimleşmiş yükleme bağlanması gibi karşı örnekler de bulunmalı; “yakında senin varsa ikinci kişi iyeliği seç” biçiminde üretim kuralı yazılmamalı. Mevcut 13 ve 32 tanı eğitim cümlesine dönüştürülmemeli; bunlar artık geliştirmede görülmüş tanılardır. Ajan tarafından hazırlanacak yeni eğitim örnekleri açıkça işaretlenmeli, mevcut A1/codec tanığıyla doğrulanmalı ve insan altın veri olarak sunulmamalı.

Model seçimi de TRAIN içindeki belge ayrımlarında seçici ve güven kapısını birlikte değerlendirmeli: sabit risk koşulunda doğru MORPH kapsamı, yanlış kabul ve bu bağlam karşıtlıkları beraber izlenmeli. Bu turda salt doğru seçim sayısının artması, kapı sonrasında kapsam artışına dönüşmedi. DEV/CALIB sonucuna bakıp mevcut katsayıları veya eşiği elle ayarlamak yerine, yeni hipotezin ölçütleri yeni deneyden önce sabitlenmeli.

## Doğrulama ve kullanım

7 özellik/kaynak testi, bütün eğitim matrisi eşdeğerlik denetimi, 101 canlı metinde offset/byte/ID kontrolleri, iki sürümde 1.985'er DEV cümlesi, 13 + 32 + 21 bağlam tanısı tamamlandı. Bütün 345.095 ID aynı. BPE'ye reddedilen öneriden morfolojik ID sızıntısı görülmedi; bu kabul edilen her morfolojik yorumun doğru olduğu iddiası değildir. Eski P6 yüklenip roundtrip yaptı. Önceki P9–P15 makbuzları ve bu turun eğitim/politika sabitlemeleri doğrulandı. Kapalı TEST açılmadı.

Yeni deney girişi: `s06e_p16.Tokenizer`. Model: `results_architecture_p16/native-trained/model`; yeniden eğitilmiş kapı: `results_architecture_p16/admission-model.json`. Varsayılan üretim seçimi P6. P16 otomatik üretime yükseltilmedi.
