# P14: bağlamı yanlış öğreten iyelik etiketlerinin onarımı

P14 tamamlandı. 19 tam TRAIN bağlamındaki kaynak etiketi düzeltildi; bir kök/tür hatası belirsiz hedef olarak ayrıldı. Mevcut seçici ve güven kapısı yeniden eğitildi. A1 adayları ve 345.095 ID aynı. Bu sonuç, başarısız P13/P13W özellik denemelerinden ayrı tutuluyor.

Canlı DEV'de ortak referansla doğru MORPH kapsamı %81,14 → %81,31; doğru kabul net +41. Kabul edilen kaynak uyuşmazlığı 181 → 195. Kabul uyuşmazlığının artması nedeniyle bu sonuç genel bir kalite kazanımı sayılmıyor. %90 hedefi tamamlanmış sayılmıyor; P14 deney olarak tutuluyor.

## Bu turda bulunan neden

Komşu sözcüklerin bütün A1 adaylarından tür/durum/iyelik/kişi özeti çıkartan P13 denemesi, ayrılmış TRAIN belgelerinde 135 hatayı düzeltip 218 seçimi bozdu (net -83). İki kolun aynı öğrenilmiş başlangıçtan devam ettiği P13W kontrolünde 99 düzeltme, 109 gerileme oldu (net -10). İkisinde de tam model ve yeni DEV/CALIB değerlendirmesine geçilmedi; özellikler P14'e eklenmedi.

13 kısa kök–ek karşıtlığında P12'nin açık iyelik/ilgi/belirtme hatalarını kabul ettiği görüldü. TRAIN taraması da benzer çelişkili hedefler buldu. İncelenen `senin + isim` alt grubunda 22 örneğin 15'i kişi/tamlama denetimine takıldı; `benim/bizim/sizin` alt gruplarında aynı denetim sorunu çıkmadı. Bu dar tarama bütün TRAIN doğruluğu değildir.

Örnekler: `senin evinde` üçüncü kişi iyeliği, `Senin özelliğin ne?` içindeki `özelliğin` ilgi eki, `onun işi değildir` içindeki `işi` belirtme durumu olarak etiketlenmişti. Bunlar öğrenilen bağlam işaretlerine çelişkili hedef veriyordu.

## Uygulanan düzeltme ve sınırı

- 19 bağlamda kişi/iyelik/durum hedefi düzeltildi. Her biri cümle kimliği, belge, token indeksi, ham sözcük, eski etiket, kaynak satırı ve tam bağlam özetiyle sabitlendi. Her yeni hedef mevcut A1 ve codec üzerinde yürütülebilir bir yola sahip.
- `senin politikanın gordiyon düğümü`: politika + ikinci kişi iyeliği + ilgi durumu. İç içe tamlamanın ilgi eki korunuyor.
- `onun başkalarını anlayabileceğini`: zamir ilerideki isimleşmiş yükleme bağlanabilir; bitişiklikten otomatik iyelik düzeltmesi yapılmadı.
- `senin neyine`: kaynak `ney` sözcüğünü isim kabul ediyor. Kök/tür sorunu yalnız iyelik kişisi değiştirilerek çözülmedi; bu tam TRAIN örneği belirsiz hedef olarak ayrıldı.
- Genel zamir kuralı, üretim sırasında referans kullanımı, yeni aday veya dinamik ID yok. Kaynak dosya korunuyor. P12'nin önceki kaynak incelemeleri korunuyor.

İncelemeler ajan tarafından yapıldı; insan onaylı karakter sınırı/ek ID altın verisi değildir. Düzeltmeler yalnız TRAIN'de. DEV/CALIB etiketi değişmedi. Önceden incelenmiş 13 kısa bağlam artık geliştirme tanısıdır; eğitim örneği veya bağımsız test olarak kullanılmadı.

## Aynı referansta ölçülen sonuç

1.985 DEV cümlesi, 23.478 sözcük iki gerçek tokenizer ile çalıştırıldı. P12'nin önceki canlı ölçümü birebir yeniden üretildi.

| Ölçüm | P12 | P14 |
|---|---:|---:|
| Doğru MORPH | 19050 (%81,14) | 19091 (%81,31) |
| Kabul uyuşmazlığı | 181 | 195 |
| Kabulü belirsiz | 3 | 3 |
| Tam sözcük BPE | 4134 | 4079 |
| Parçalanan kaynak sözcük | 110 | 110 |

Parçalanan kaynak sözcükler doğru sayılmadı; P14'te bunların 87 tanesinde bazı alt parçalar morfolojik ID taşıdı. Kaynak tokenler tek boşlukla birleştirildi, özgün ham boşluk düzeni bilinmiyor.

Sözcük düzeyi seçici: 21031 → 21039 doğru seçim; 24 düzeldi, 16 geriledi. Doğru aday erişimi 21620, eksik aday 1678 ve belirsiz hedef 180 aynı kaldı. Kapıdan önce doğru seçim kapsamı %89,61; doğru seçilip kapıda reddedilen 1945.

CALIB eşiği 0.8633989356986997; aynı tek taraflı Wilson alt skor ≥0,99, z=1,6448536269514722, en az 300 kabul/5 belge ve 24 fit/17 eşik belgesi koşulu kullanıldı. Bu nüfus doğruluğu garantisi değildir. DEV sonucuna göre eşik ayarlanmadı. BPE kotası yok.

## Doğrudan bağlam ve ek sınırı tanısı

| Küme ve ölçüm | P12 | P14 |
|---|---:|---:|
| 13 kısa karşıtlık: doğru öneri | 8 | 8 |
| 13 kısa karşıtlık: doğru MORPH kabul | 7 | 7 |
| 13 kısa karşıtlık: aykırı MORPH kabul | 5 | 5 |
| Düzeltilen 19 TRAIN bağlamı: doğru öneri | 0 | 17 |
| Düzeltilen 19 TRAIN bağlamı: doğru kabul | 0 | 6 |
| Düzeltilen 19 TRAIN bağlamı: aykırı kabul | 18 | 1 |

TRAIN bağlamları model tarafından görüldü; tablodaki başarı genelleme ölçütü değildir. 13 kısa tanı da daha önce incelendiği için bağımsız test sayılamaz. Ayrıntılı kayıtlar beklenen kökü, sıralı ek işlevlerini, fiziksel karakter parçalarını ve ID tanıklarını koruyor. `kitab + ın + ı` ile `kitab + ı + nı` ayrımı böylece yalnız sözcük türü puanına indirgenmiyor.

## Kalan beş hatanın puan tanısı

`remaining-score-audit.json`, yanlış öneri ile beklenen önerinin puan farkını yerel özellikler (kök/yol/ham sözcük/büyük harf/son karakterler) ve komşu bağlam özellikleri olarak ayırıyor. Kalan beş kısa karşıtlığın dördünde bağlam zaten doğru öneriyi destekliyor; yerel puan farkı bunu bastırıyor. Örneğin `Senin kitabını gördüm.` için yanlış üçüncü kişi önerisinin yerel avantajı yaklaşık +6,60, bağlam dezavantajı -3,72; toplam +2,88 kaldığı için yanlış öneri kazanıyor. `Evi gördüm.` örneğinde ise bağlam puanı da yanlış öneriyi destekliyor.

Bu, belirli örneklerde gözlenen puan dökümüdür; hash çakışmaları tam anlamsal ayrıştırmayı engelleyebileceği için evrensel nedensellik iddiası değildir. Bu puanlara bakarak modeli veya eşiği yeniden ayarlamadık. Dört örnekte sırf daha çok bağlam özelliği eklemek yerine yerel ve bağlam puanlarının eğitimdeki dengesini sınamak için somut gerekçe oluştu.

## Doğrulama ve kalan iş

P14 için 4 kaynak-örtüsü testi, 101 canlı metin/offset/ID kontrolü, iki sürüm için 1.985'er cümle roundtrip geçti. P13'teki 8 özellik testi ve bütün eski TRAIN matris sütunlarının aynılık kontrolü de ayrı kayıtlı. Bütün 345.095 ID aynı; reddedilen öneriden morfolojik ID sızıntısı görülmedi. Bu, kabul edilen her ek işlevinin doğru olduğu iddiası değildir. Önceki seçili P6 yükleniyor. P12/P13/P13W ve eski makbuzlar doğrulandı. Kapalı TEST açılmadı.

Seçici 100 adım sınırında durdu: optimizer success=False, kayıp 1.273719 → 0.023501. Sonlu ağırlık/azalan kayıp kontrolü geçti; optimizasyonun tamamen yakınsadığı iddia edilmez.

Sonraki öncelik, yerel sözcük/yol puanı ile bağlam puanını ayrı düzenlileştiren veya aynı yüzey için karşıt bağlamları birlikte öğreten bir seçiciyi TRAIN iç kontrolünde sınamak. Başarı ölçütü yalnız ortalama kaynak uyumu değil; iyelik/ilgi/belirtme karşıtlıkları ile kabul uyuşmazlığının birlikte iyileşmesi olmalı. Kişiye bağlı iyelik etiketlerini bitişik örneklerin ötesinde incelemek, araya sıfat giren tamlamalar ile zamirin ilerideki isimleşmiş yükleme bağlandığı yapıları ayırmak da gerekiyor. Bunlar test edilecek hipotezler; doğrulanmış çözüm ilan edilmiyor. A1'de adayı bulunmayan tür/sözlükselleşme kuyruğu ayrı kaldı.

Deney girişi: `s06e_p14.Tokenizer`. Varsayılan üretim seçimi P6. P14 üretime yükseltilmedi.
