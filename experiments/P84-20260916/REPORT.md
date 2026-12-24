# P84 — Güçlü BPE ve kökte boşluk işareti

## Sonuç

**Konum sayısı belirgin azaldı; genel BPE üstünlüğü gösterilemedi.** 84 metinde P83'ün 30.300 konumu 19.346'ya indi: %36,15 tasarruf. BPE'nin 18.310 konumundan hâlâ %5,66 fazla. 400 yorumda fark %14,58.

Yeni temsilin macro-F1 ortalaması %78,08; BPE %78,33; P83 %79,99. P84–BPE farkı −0,25 yüzde puan; %95 aralık [−3,45; +3,13]. Bu sonuç ne üstünlük ne de eşdeğerlik kanıtıdır. Morfolojik ID'lerin aynı kalması, morfolojik analizin insan doğruluğunun kanıtı değildir.

Küçük modelin sıcak ileri işlem süresi P83'e göre %57,87 düştü. Sıcak uçtan uca süre yalnız %1,69 düştü; morfolojik çözümleme baskın kaldı. Başlangıç dahil ilk kullanım P84'te daha pahalı.

Bu tamamlanmış bir temsil deneyi. Genel giriş turktokenizer.load_selected değiştirilmedi. P21/P81/P82/P83 kaynakları ve kilitleri korunur; 10 MiB sınırı kabul koşulu değildir.

## Ne değişti?

1. P82'nin seçtiği ROOT/AFFIX kimlikleri, A2/A3 ve adayları aynen kaldı. Ardışık eski fallback/yerleşim parçalarının baytları, mevcut standart BPE ile yeniden kodlandı. Yeni BPE eğitilmedi; gerçek sözlük boyutu 26.930.
2. İkinci kolda kökten hemen önceki **yalnız bir ASCII boşluk**, kökün açık prefix bayrağına taşındı. Kökte 24 boyutlu ortak öğrenilen boşluk vektörü var. Boşluk bilgisi hem ikili biçimde hem model girdisinde bulunuyor. Diğer boşluklar, sekmeler, noktalama ve metnin tümü sayıldı.
3. Ek zinciri P83'teki dinamik paket ve sıralı yerel ek kodlayıcısıyla temsil edildi. Bu deneyde kök ve ek paketi hâlâ iki ayrı ana konum.

Örnek: `evlerimizden` = fiziksel `ev` kökü + `ler/imiz/den` ek paketi. ` evlerimizden` aynı iki ana konumda; kök üzerinde prefix=1 bulunur. Ek kayıtları clE0001, ylE0020, hlE0026 ve NUMBER_PL, POSS_1_PLUR, CASE_ABL korunur. Gerçek analizler results/examples.json içinde.

ROOT/AFFIX ID zinciri ve UTF-8 metin tam geri döner. Eski fallback ID zinciri bilerek yenilendi; eski bütün ID dizisinin korunduğu iddia edilmiyor. Yeni BPE ve eski fiziksel ID'ler ayrı tür etiketleriyle ayrılır. Özel yapılı model girdisidir; hazır bir LLM'ye yeni düz sözlük ID'leri gibi takılamaz.

## Konumlar

| Küme | P83 | P84 güçlü BPE | P84 + boşluk | Standart BPE |
|---|---|---|---|---|
| 84 panel metni | 30.300 | 25.307 | 19.346 | 18.310 |
| 1.600 eğitim yorumu | 144.758 | 114.465 | 79.698 | 66.241 |
| 400 değerlendirme yorumu | 34.089 | 27.458 | 19.429 | 16.957 |

Panelde boşluk katlaması 5.961 konum kazandırdı. 6.209 kök, 3.471 ek paketi ve 9.666 BPE konumu kaldı. 3.471 ek paketi içinde 6.344 fiziksel ek atomu hâlâ taşınır ve yerel kodlayıcıda işlenir.

84 metnin yalnız 6'sında P84+boşluk BPE'den kısa; 78'inde uzun. 400 yorumda 10 kısa, 12 eşit, 378 uzun. Toplamdaki yaklaşma her metinde üstünlük değildir.

### Bayt maliyeti

| Küme | P84 + boşluk, ikili biçim | BPE u32 ID dizisi | BPE değişken tamsayı ID yükü |
|---|---|---|---|
| 84 metin | 81.326 | 73.240 | 34.264 |
| 400 yorum | 90.978 | 67.828 | 32.940 |

Bütün değerler bayt. P84 tür etiketleri, kök boşluk bayrağı ve eklerin fiziksel atomlarını taşır. BPE değişken tamsayı sütunu yalnız ID yüküdür; kendi kendini tanımlayan tam dosya değildir. P84, BPE u32 dizisinden bile büyük kaldı. Az ana konum, aynı oranda depolama tasarrufu demek değildir. JSONL wire alanındaki hex karakter sayısı ikili baytın iki katıdır.

## Başarım deneyi

Aynı film ayrımlı 1.600 eğitim / 400 değerlendirme yorumu, 300 değerlendirme filmi; 8301/8302/8303 tohumları. Normalleştirilmiş tam metin örtüşmesi: 0. Bu değerlendirme daha önce görülmüş geliştirme verisidir. Kapalı TEST açılmadı. Etiketler duygu sınıflandırması içindir.

Model: 24 boyut, tek dikkat başlığı, tüm dizi, 8.192 hash embedding kovası, Adam 0,003; kırpma/erken durdurma/evaluasyona göre ayar yok. Ek kollarında 753 semantik satır ve sıralı ek yinelemesi. Boşluk kolu 24 ek parametreye sahip; eşit parametre iddiası yok.

| Temsil | Eşit matris bütçesi macro-F1 | Aynı 1.000 adım macro-F1 | Parametre |
|---|---|---|---|
| Standart BPE | %78,33 | %78,00 | 198.937 |
| P83, ek yapısını okuyan | %79,99 | %80,16 | 217.609 |
| P84, güçlü BPE | %78,58 | %78,33 | 217.609 |
| P84, güçlü BPE + boşluk işareti | %78,08 | %77,83 | 217.633 |

Birincil koşul her tohum için yaklaşık 59,4 milyar ileri+geri matris çarpımı birikimi; dolgu ve yerel ek yinelemesi dahil. Adam, embedding erişimi, scatter, boşluk vektörü ekleme, aktivasyon, softmax ve tokenizer maliyeti bu bütçenin dışında. Tam FLOP veya toplam süre eşitliği değildir. Bütçeye sığan en uzun tam minibatch öneki kullanıldı.

P83 ve BPE modelleri aynı veri, tohum ve bütçeyle önceden eğitildiğinden tekrar eğitilmedi. Altı tarihsel model tekrar yüklendi ve 400 olasılığın tamamı birebir yeniden üretildi; altı yeni P84 modeli de aynı denetimi geçti. Aynı 1.000 adım karşılaştırması saklanmış tahminlere dayanır; bu ara adım ağırlıkları ayrıca teslim edilmiyor.

### Farkların belirsizliği

| P84 + boşluk eksi | Yüzde puan fark | %95 aralık |
|---|---|---|
| Standart BPE | -0,25 | [-3,45; 3,13] |
| P83, ek yapısını okuyan | -1,91 | [-5,17; 1,49] |
| P84, güçlü BPE | -0,50 | [-1,70; 0,58] |

Film kümelerine göre eşli bootstrap, 2.000 tekrar; üç tohum ortalaması. Aralıklar sıfırı içeriyor. Çoklu karşılaştırma düzeltmesi yok ve bu bağımsız yeni test değil. Sonucun istatistiksel olarak belirsiz olması kalite korunmuştur anlamına gelmez; önceden tanımlanmış bir eşdeğerlik sınaması yapılmadı.

Bütün modeller eğitimde %100 sınıflandırma başarısına ulaştı; değerlendirme log-loss değerleri yaklaşık 1,12–1,38. Aşırı öğrenme var. Hash çakışmaları gerçek sözlük maliyetini ve nadir biçim davranışını sınırlar; atomları da kapsayan sayımlar results/model-accounting.json içindedir. Bu bir LLM, üretim, perplexity veya KV-cache deneyi değildir.

## Gerçek süre ve bellek

Eğitim bittikten sonra aynı ilk 14 değerlendirme yorumu, her kol/tohum için ayrı süreçte ölçüldü. İlk kullanım üç süreç ortancası; sıcak kullanım 9 tekrar ortancası. OS dosya önbelleği temizlenmedi. Bu 14 yorum eski ekran görüntüsündeki 14 panel metniyle aynı küme değildir.

| Temsil | Açılış + ilk 14, sn | Sıcak toplam 14, ms | Sıcak yalnız model, ms | Konum |
|---|---|---|---|---|
| Standart BPE | 0,1429 | 8,11 | 4,20 | 798 |
| Standart BPE, yeni Rust uygulaması | 0,4442 | 9,94 | 4,44 | 798 |
| P83, ek yapısını okuyan | 3,5846 | 263,09 | 15,09 | 1.649 |
| P84, güçlü BPE | 3,8926 | 261,11 | 9,22 | 1.254 |
| P84, güçlü BPE + boşluk işareti | 3,8811 | 258,65 | 6,36 | 908 |

Açılış + ilk sütunu tokenizer/model açılışını ve ilk kodlama/özellik/tensor/model işlemini toplar; Python başlangıcı ve ortak NumPy importları hariçtir. Bu toplama gereklidir: P84 P82 motorunu ilk encode çağrısında açarken P83 daha önce açar. Yalnız ilk encode sürelerini yan yana koymak açılış maliyetini farklı sütunlara taşır.

BPE ana referansı mevcut Hugging Face Rust tokenizers kitaplığıdır. Ayrıca aynı standart BPE'nin yeni, oracle ile doğrulanmış saf Rust uygulaması aynı JSONL alt süreç yolu üzerinden ölçüldü. Böylece fark yalnız Python/Rust veya mesaj taşıma farkına bağlanamaz.

P84+boşluğun sıcak turunda yaklaşık 237,63 ms P82 çözümlemesi, 7,04 ms yeni temsile çevirme, 5,32 ms özellik/tensor hazırlama ve 6,36 ms model işlemesi var. Bileşen ortancaları toplam ortancaya tam eşit olmak zorunda değildir. Eski morfolojik çözümleme değiştirilmedi; yeni BPE'ye çevirmenin de ek maliyeti var.

| Temsil | İlk tur RSS toplamı, MiB | Yalnız Rust alt süreci, MiB |
|---|---|---|
| Standart BPE | 40,99 | Ayrı süreç yok |
| Standart BPE, yeni Rust uygulaması | 40,57 | 6,37 |
| P83, ek yapısını okuyan | 46,96 | 12,67 |
| P84, güçlü BPE | 49,07 | 14,60 |
| P84, güçlü BPE + boşluk işareti | 48,77 | 14,52 |

Python/NumPy sınıflandırıcı iki tarafta da araştırma aracıdır; P84 Rust tokenizerı Python başlatmaz. Çıkarımda Adam durumları bütün kollarda atıldı. Bu nedenle RSS değerleri önceki P83 raporundaki optimizer durumu tutulan deneyden farklıdır; bu tablodaki kollar aynı koşullarda yeniden ölçüldü. Toplam RSS paylaşılan sayfaları iki kez sayabilir; eşzamanlı tepe/VRAM veya üretim dağıtımı değildir.

### Eğitim maliyeti

| Temsil | 1.000 adım, sn | Eşit matris bütçesi, sn | Bütçeye sığan adımlar |
|---|---|---|---|
| Standart BPE | 11,02 | 41,21 | 3940/3925/3936 |
| P83, ek yapısını okuyan | 28,97 | 31,60 | 1083/1091/1092 |
| P84, güçlü BPE | 19,35 | 35,73 | 1856/1855/1870 |
| P84, güçlü BPE + boşluk işareti | 13,91 | 44,06 | 3223/3225/3225 |

Süreler tensor hazırlama hariç, üç tohum ortalamasıdır. BPE/P83 eğitim süreleri tarihsel P83 ölçümleridir; yeniden zamanlanan çıkarımla karıştırılmamalı. Kısa diziler daha fazla güncelleme sığdırır; bütçe dışındaki Adam maliyeti de artar.

## Doğrulama ve dosyalar

- 2.084 metin, iki yeni temsil: Rust/Python wire eşitliği, birebir UTF-8 ve seçilmiş morfolojik ID sırası.
- Bütün 2.084 metinde yeni Rust standart BPE ID'leri HF referansıyla eşit. Ek 5331 Unicode/rastgele/sınır durumu geçti. Unicode L/N/boşluk tabloları aynı regex motorundan bütün geçerli kod noktaları taranarak çıkarıldı.
- 1463 bozuk/kesilmiş paket reddedildi. 12 tam analiz örneği ve 14 yeni encode P82 referansına eşit.
- 141 sayısal türev koordinatı: en büyük mutlak hata 8,46e-12; dolgu değişmezliği ve küçük eğitim kontrolü geçti.
- Altı yeni ve altı tarihsel model yeniden yüklendi; kaydedilmiş değerlendirme olasılıkları aynen üretildi. Altı yeni koşulun bütçe/toplam adım hesabı ayrıca doğrulandı.
- protocol.json ve pre-training-freeze.json kalite eğitimi başlamadan yazıldı. Kaynak/veri/önceki sürüm SHA-256 denetimleri release-receipt.json ile kapanır.

Ana dosyalar: summary.json, protocol.json, results/classification-summary.json, results/benchmark-*.json, results/native-validation.json, results/examples.json, src/*.rs, scripts/*.py, models/*.npz. Yeni BPE ikili verisi yalnız 740.317 bayt; mevcut P81 model verileri çoğaltılmadı.

## Karar ve sonraki soru

P84 yeni bir araştırma temsili olarak saklanır. Dürüst kazanım: daha az ana model konumu, daha az küçük-model dikkat hesabı ve kayıpsız morfolojik bilgi. Kanıtlanmayanlar: BPE'den daha az toplam konum, daha iyi duygu sınıflandırması, daha hızlı uçtan uca işlem veya daha küçük toplam depolama.

Bir sonraki temsil hipotezi, kök ve ek paketini tek ana konumda birleştirip içeride kök/ek ayrımını korumaktır. Salt konum sayımı, bitişik kök+ek çiftleri birleştirilirse panelde 15.940, değerlendirmede 15.576 konum olabileceğini gösteriyor. **Bu henüz uygulanmış/eğitilmiş bir sonuç değil**; yerel birleşim, çıktı/geri çözme ve kalite maliyeti ayrıca sınanmalı. Daha kısa temsil tek başına P82 çözümleme süresini azaltmaz. Yeni A1 kural/aday geliştirme döngüsü açılmadı.

Disk durumu: rapor hazırlanırken V'de yaklaşık 18,75 MiB boş alan vardı. Eski deneyler silinmedi.
