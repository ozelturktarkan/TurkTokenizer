# P20: sözcük grubu sınırı ve güvenli hedef aktarımı

**P19 → P20 gerçek kaynak sözcük sonucu: 17795 → 19263 doğru kabul, 100 → 172 referans uyuşmazlığı.** Doğru kapsam %82,05. P18'e göre doğru kabul farkı -68, uyuşmazlık farkı -10. Önceden belirlenen bütün kalite koşulları geçmedi. %90+ doğru kapsam henüz sağlanmadı. Varsayılan P6 değiştirilmedi; P20 tam deney çalıştırılabilir olarak saklandı.

## Yapılan sınır düzeltmesi

P19'un kayıpsız bağlam hazırlayıcısı ve A1 adayları korundu. Yeni `boundary_p20`, yalnız ham metinde boşluksuz bitişen parçaları inceler. Aynı grupta birden fazla morfolojik birim veya tek birimin dışında harf/rakam varsa, parçalar bağımsız kök/ek ID'leriyle yayımlanmaz. `yaban"a`, `G.Saray`, `büyük/küçük`, dosya yolları gibi yapıların tamamı bu aşamada byte BPE'ye gider. Atomik kısaltmalar, noktalı tek harfler ve TRAIN'de incelenmiş dokuz kısaltma biçimi de çekim yapısı çözülene kadar kabul edilmez. Noktalama işaretleriyle çevrili tek sıradan sözcük normal güven kapısından geçebilir.

Bu politika bitişik her parçanın dilbilimsel olarak hatalı olduğunu söylemez. Örneğin `ev,oda` içindeki iki sözcük de BPE'ye gider; gelecekte grup düzeyinde çözümlemenin geri kazanabileceği kapsam vardır. Kaynak token sınırı, kaynak gold, doğru komşu analizi veya seçicinin puanı bu sınır kararına verilmez. Bilinmeyen şirket/kod parçalarını bildik bir sözcükmüş gibi yayımlamayı önleyen muhafazakâr bir ilk uygulamadır.

`pipeline_p20` bu kararı gerçek çıktı üretiminde uygular; eğitim ve kalibrasyondaki uygunluk kontrolü de aynı bilgiyi kullanır. Yüksek güven puanı sınır reddini aşamaz. Reddedilen bütün parçalarda yalnız BPE ID'leri bulunur; ham byte'lar, boşluklar ve offset'ler aynen geri çözülür. Ortak bağlamın gördüğü sözcük dizisi değişmedi.

## Güvenilir tek sözcük hedefleri

`beni.` gibi bir kaynak kaydında tam bir sözcük ve dışarıda yalnız noktalama varsa, mevcut kaynak hedefi şu koşullarla sözcüğe hizalanabilir: içeride tek morfolojik birim bulunması; diğer parçaların sabit izinli noktalama kümesinde kalması; sınır denetiminin izin vermesi; eksiksiz A1 aramasında değişmemiş hedef anahtarının zaten bulunması; mevcut kök/ek ID'lerinin çekirdeği karakter karakter geri üretmesi. Seçicinin tahmini etiket üretmez. Eksik aday eklenmez ve kaynak etiketi düzeltilmez. Birden fazla çekirdeğe dağılan hedef kopyalanmaz.

Bu, fiziksel kanıtla sınırlandırılmış **kaynak referansı dönüşümüdür; insan anotasyonu değildir**. Bir etiketin bu dönüşüme uygun olması, bağlamdaki anlamsal doğruluğunu ayrıca kanıtlamaz. Uyumsuz veya kanıtlanamayan dönüşümler belirsiz kalır. Bütün hedefler ve ID yüzey tanıkları `matrix-verification.json` içinde korunur.

TRAIN'deki eski 863 inceleme kaydının hesabı:

| İşlem | Kaynak kaydı |
|---|---:|
| Tek çekirdeğe fiziksel kanıtla hizalanan | 128 |
| Sözcük grubu sınırı nedeniyle BPE | 677 |
| Korumalı veya morfolojik olmayan aralık | 40 |
| Hâlâ doğrulanmış birim hedefi olmayan | 18 |

128 hedefin 86'sı çok adaylı yeni sıralama örneğidir; 42'si tek adaylı olduğundan sıralama kaybına katılmaz, doğal frekans ve referans hesabında bulunur. Önceki 209.771 örneğin tamamı, aday sırası, hedefi ve özellik satırlarıyla korundu. Yeni matris 209857 örnek ve 939183 aday satırından oluşur. A1 ve 345.095 fiziksel ID aynı. Yazılmış P17 TRAIN matrisi de aynı bağlam sayesinde değişmez.

## Önceden sabitlenmiş deney

Kural aileleri yalnız dondurulmuş TRAIN inceleme kuyruğundan çıkarıldı. `protocol.json` ve `experiment-freeze.json`, yeni model sonucu çıkmadan sabitlendi. Tek mimari tarifi hem iç hem tam eğitimde tamamlandı; iç değerlendirmeye bakıp alternatif kapı/model seçilmedi. Sıfırdan doğal CE + .02 P17 yazılmış TRAIN CE, pair0, L2=1e-6 kullanıldı. İç seçici 143, tam seçici 156 adımda yakınsadı. Tam kayıp 1.291162 → 0.021327.

P19'un belge rolleri ve bağlam/sözcük dizisi tekrar dışlamaları aynen korundu. Frekanslar yalnız seçici fit grubundaki doğal, sınırdan geçen, tam veya fiziksel kanıtla hizalanmış hedeflerden çıkarıldı. İç kapı aynı 17 fit/17 eşik/17 değerlendirme belgeleriyle; tam kapı 24 CALIB fit/17 CALIB eşik belgesiyle öğrenildi. Tek `anchored_evidence` tarifi, temel lojistik L2=.001 ve sabit temel logit üstünde L2=.01 düzeltmedir. Etiketsiz birimler lojistik fit kaybına katılmaz; kabul edilirlerse eşik hesabında başarı sayılmaz. Sınır reddi nüfustan çıkarılmaz, kabul edilemez olur.

Eşik kuralı aynı tek taraflı Wilson alt skor ≥.99, z=1,6448536269514722, en az 300 kabul/5 belge ve bölünmeyen puan eşitlikleridir. Tam eşik 0.8800688389020617. Bu nüfus doğruluğu garantisi değildir. DEV üzerinde kural, katsayı, etiket veya eşik ayarlanmadı; kapalı TEST açılmadı. BPE kotası yok.

İç kontrol P19'un dondurulmuş iç seçicisi + yeni P20 sınır/referans koşullarında yeniden öğrenilen kapıdır. Eski P19 politikasının birebir karşılığı değildir. İki kol aynı 10.805 kaynak sözcükte:

| İç kol | Doğru kabul | Uyuşmazlık | Tam sözcük belirsiz | Hizalanmayan alt birim kabulü |
|---|---:|---:|---:|---:|
| control | 8587 | 64 | 2 | 0 |
| aligned | 8573 | 58 | 2 | 0 |

Yeni eğitim bu kontrolün doğru kabulünden -14, uyuşmaz/belirsiz kabulünden -6 farklıdır. Yeni 86 örneğin tek başına kapsamı artırdığı iddia edilemez. Eski P19 iç politikasındaki 6.940 doğru / 21 uyuşmaz / 1 tam belirsiz / 41 hizalanmayan belirsiz kabul, sınır politikası ve kalibrasyon birlikte değiştiği için ayrı bir karşılaştırmadır.

## Değişmeyen kaynak sözcük paydası

1.985 cümlede gerçek P19 ve P20 tokenizer'ları çalıştırıldı. P19'un 23.478 eski kaynak kararı yeniden üretildi; P16/P18 dondurulmuş kararları aynı id/token/ham metin/hedef üzerinden hizalandı. P20'nin bütün 23.119 birim önerileri, sınır kararları ve kabul sonuçları kaydedilmiş ölçümle birebir eşit. Kaynak sözcük ölçümü de gerçek aralıklarla aynı.

| Gerçek tokenizer, 23.478 kaynak sözcük | Doğru MORPH | Uyuşmazlık | Belirsiz | Tam sözcük BPE |
|---|---:|---:|---:|---:|
| P16 | 18960 (%80,76) | 180 | 3 | 4225 |
| P18 | 19331 (%82,34) | 182 | 3 | 3852 |
| P19 | 17795 (%75,79) | 100 | 3 | 5470 |
| P20 | 19263 (%82,05) | 172 | 3 | 3930 |

110 kaynak kaydı hâlâ bölünmüş veya daha geniş korumalı aralıkta kalır; bunlar doğru tam sözcük kabulü sayılmaz. P20'de bunların 2 tanesinde en az bir MORPH alt parçası var. **Yeni hedef aktarımı kaynak paydasını veya bu doğru kabul sütununu büyütmedi.** P19 → P20 eşlenmiş kazanım/kayıp: 1469 doğru kazanım, 1 kayıp; 72 uyuşmaz/belirsiz kabul ekleme, 0 kaldırma.

## Birim referansı değişiminin açık hesabı

Hem eski hem yeni model aynı yeni birim referansına göre ölçüldü. Ayrıca yeni model eski P19 birim referansına göre de raporlandı. “Doğru” sütunu kaynak işlev yoluyla uyuşmayı ölçer; fiziksel tanıklı yeni hizalamalar son sütunda ayrıdır.

| Model ve birim referansı, 23.119 birim | Doğru kabul | Uyuşmazlık | Etiketsiz kabul | Bunların içinde yeni hizalamayla doğru |
|---|---:|---:|---:|---:|
| P19_on_P20_reference | 17797 | 100 | 104 | 2 |
| P20_on_P20_reference | 19265 | 172 | 3 | 2 |
| P20_on_P19_reference | 19263 | 172 | 5 | 0 |

Sınır filtresi tek başına, eski P19 model/kapı/frekans/eşiği korunarak ölçüldüğünde 101 kabulü kaldırır. Aynı yeni referansta filtre sonrası 17797 doğru, 100 uyuşmaz, 3 belirsiz birim kabulü kalır. Bu yalnız tanıdır; hangi kapının seçileceğini belirlemez. Böylece yeni etiket kapsamından gelen ölçüm farkı, sınır reddi ve yeniden eğitimin sonucu birbirine karıştırılmaz.

## Kalan sorun

Yeni birim referansında A1 hedef boşluğu 1217 (kabul 40); doğru aday varken yanlış seçim 564 (kabul 132); doğru öneriye ret 1794; etiketsiz birim 279 (kabul 3). Sınır nedeniyle 199 birim kabul edilmedi; bunların 0 tanesinde bilinen doğru öneri vardı. BPE'ye ayırmanın kapsam maliyeti gizlenmiyor.

Değişmeyen kaynak paydasında doğru aday erişimi 21620/23.478; kapı öncesi doğru seçim 21057/23.478 (%89,69). Yalnız güven eşiğini değiştirmek bu seçici tavanını aşamaz. Sonraki çalışmanın ağırlığı A1'deki eksik kök/ek yolları ve doğru aday varken yanlış kök/türetim seçimi olmalı. TRAIN üzerinde eksik hedefler sözlük/temsil eksikliği, fiziksel ek yolu eksikliği ve şüpheli kaynak etiketi diye kanıtlarıyla ayrılmalı; DEV hedefleri otomatik düzeltme listesi yapılmamalı. Sonra değişen adaylarla seçici ve kapı birlikte yeniden öğrenilmeli.

Bu tur birleşik sözcüklerin bütün morfolojisini çözmedi. Çözülemeyen grupların parçalarına yanlış kesinlik verilmesini engelleyen ayrı kontrolü ve güvenilir tek sözcük gözetimini kurdu. %90+ hedefi için bu temel üzerinde aday/seçim başarımının artması gerekiyor.

## Bağlam tanıları ve doğrulama

| Yazılmış hedef kümesi | Doğru seçim P18 → P20 | Doğru kabul | Hedefe aykırı kabul |
|---|---:|---:|---:|
| authored216 | 180 → 179 | 138 → 142 | 19 → 18 |
| old13 | 11 → 11 | 8 → 9 | 2 → 2 |
| old32 | 27 → 26 | 15 → 15 | 4 → 4 |

216/13/32 örneğin hedefleri ve paydaları aynı; bunlar amaçlanan yazılmış hedeflerdir, insan gold değil. Bütün eski P18 sayıları yeniden üretildi. İç tanılar `inner-context-diagnostics.json` dosyasında ayrıca bulunur. Bunlara göre DEV modeli yeniden seçilmedi.

Yedi yapısal test, 1.985 cümlede iki gerçek tokenizer'ın byte/offset/geri çözüm kontrolleri, bütün P20 birim ve kaynak kararlarının eşitliği, 76 ek ham metin, bütün 345.095 ID'nin korunması, tüm byte değerlerinin geri çözümü ve P6 girişinin yüklenmesi doğrulandı. Sınırdan veya güven kapısından reddedilen yorumdan MORPH ID sızıntısı sıfır; kabul edilen her yorumun semantik olarak doğru olduğu anlamına gelmez. P9–P19 makbuzları ve P20 eğitim dondurması doğrulandı.

Çalıştırılabilir deney: `s06e_p20.Tokenizer`; tam model `results_architecture_p20/native-trained/model`, kapı `results_architecture_p20/admission-model.json`. `selection.json` kalite koşullarını, `release-receipt.json` kaynak/sonuç/belge hash'lerini içerir. Sonraki sürüm P21; P8–P20 değişmez.
