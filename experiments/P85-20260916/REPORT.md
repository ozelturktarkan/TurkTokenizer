# P85 — Kök ve ek paketini tek ana konumda birleştirme

## Sonuç

**BPE'den daha az ana model konumu üreten, kayıpsız bir temsil artık çalışıyor.** 84 metinde 15.940 konum, BPE'de 18.310: %12,94 azalma. 400 yorumda azalma %8,14. Bu sonuç bu ölçülen veri grupları içindir; bütün metinler için garanti değildir.

Basit birleşim macro-F1 %78,75; BPE %78,33. +0,42 yüzde puanlık farkın ek keşifsel %95 aralığı [−2,69; +3,59]; **doğruluk üstünlüğü veya eşdeğerlik kanıtı yok**. Önceden birincil seçilen öğrenilen birleşim %77,08 verdi; BPE'ye −1,25 puan, %95 aralık [−4,66; +1,91]. Ek parametreli birleşim bu pilotta beklenen faydayı vermedi. İki sonuç da saklandı; birincil sonuç sonradan basit birleşimle değiştirilmedi.

Basit birleşimde yalnız küçük model süresi P84'e göre %25,18 kısaldı. Uçtan uca sıcak süre yaklaşık 258,90 ms; BPE 8,13 ms. Morfolojik çözümleme baskın kaldı. Depolama ve toplam çalışma süresinde BPE üstünlüğü gösterilmedi.

Genel giriş ve kararlı sürüm değişmedi. P21/P81/P82/P83/P84, f32 ağırlıklar ve morfolojik kararlar korunur. 10 MiB hedefi yoktur.

## Birleştirme ne yapıyor?

P84'ün her bitişik ROOT + ek paketi çifti yeni bir bileşik bloğa dönüşür. Bloğun içinde fiziksel kök ID, önceki ASCII boşluğun açık bayrağı ve sıralı fiziksel ek ID paketi tutulur. Diğer BPE, kök ve kökü olmayan ek blokları aynen kalır. Arada başka blok varsa birleştirme yapılmaz.

`evlerimizden` artık **bir ana konum**: kök `ev`, ek zinciri `ler + imiz + den`. ` evlerimizden` de bir ana konum; boşluk bayrağı 1. clE0001 / ylE0020 / hlE0026 kayıtları ve NUMBER_PL / POSS_1_PLUR / CASE_ABL işlevleri aynı fiziksel ID'lerle korunur. Gerçek çalıştırılmış örnekler results/examples.json içinde.

Ek zinciri, P83/P84'teki sıralı yerel kodlayıcıdan geçirilir. İki seçenek:

- **Basit birleşim:** `(kök_vektörü + ek_vektörü) / sqrt(2)`. Yeni öğrenilen parametre yok.
- **Öğrenilen birleşim:** `tanh(kök_vektörü @ R + ek_vektörü @ T + f)`. R ve T başlangıçta I/sqrt(2), f sıfır; 1.176 ek parametre.

Ardından varsa ortak boşluk vektörü eklenir. Böylece ana dikkat katmanı tek konum görür, yerel ek kodlayıcısı ekleri okumaya devam eder. Bileşik sözcük başına yeni embedding satırı ayrılmaz. BPE'yi değiştiren ön işlem P84'ten aynen kullanıldı; bu deneyde yeni BPE eğitilmedi.

**Kayıpsız olan ikili veri biçimidir.** Öğrenilen tek vektörden özgün kök/ek ID'lerinin geri çıkarılabildiği iddia edilmiyor. `unfuse` P84'ün bütün blok dizisini birebir geri verir; `decode` metni verir. Bu özel bir yapılı model girdisidir; hazır LLM'ye sıradan düz token ID'leri gibi takılamaz. Üretim için ayrıca uygun çıktı/çözme modeli gerekir.

## Konumlar ve gerçek bayt maliyeti

| Küme | P84 | P85, her iki birleşim | Standart BPE | BPE’ye göre azalma |
|---|---|---|---|---|
| 84 panel metni | 19.346 | 15.940 | 18.310 | %12,94 |
| 1.600 eğitim yorumu | 79.698 | 62.918 | 66.241 | %5,02 |
| 400 değerlendirme yorumu | 19.429 | 15.576 | 16.957 | %8,14 |

Panelde 3.406 kök+ek çifti birleştirildi. 2.803 kök tek başına, 65 ek paketi bitişik kök olmadan kaldı. Ana konumlar azalsa da paneldeki 6.344 ek atomu ve değerlendirmedeki 6.980 ek atomu hâlâ taşınır/işlenir.

84 metnin tamamı BPE'den kısa. 400 yorumun 333'ü kısa, 67'si eşit; bu grupta uzun çıkan yok. Eğitim dahil 2.084 belge boyunca kayıpsızlık ve BPE referans ID'leri doğrulandı. Bu, görülmemiş metinler için uzunluk garantisi değildir.

| Küme | P84 ikili | P85 ikili | BPE u32 dizisi | BPE değişken tamsayı yükü |
|---|---|---|---|---|
| 84 metin | 81.326 | 77.913 | 73.240 | 34.264 |
| 400 yorum | 90.978 | 87.118 | 67.828 | 32.940 |

Tablodaki değerler bayt. P85, P84'ten küçük fakat BPE u32 dizisinden büyük: panelde 77.913'e karşı 73.240, değerlendirmede 87.118'e karşı 67.828. Değişken tamsayı sütunu yalnız BPE ID yüküdür; tam kendini tanımlayan dosya değildir. JSONL hex alanı ikili veriden iki kat karakter taşır. **Daha az ana konum, daha az toplam bayt anlamına gelmedi.**

## Kalite deneyi

Aynı 1.600 eğitim / 400 değerlendirme yorumu; 300 değerlendirme filmi, üç tohum 8301/8302/8303. Eğitim/değerlendirme film ve normalleştirilmiş tam metin örtüşmesi sıfır. Değerlendirme daha önce tekrar tekrar görüldüğünden geliştirme verisidir. Kapalı TEST kullanılmadı; insan morfolojik doğruluk sınaması yapılmadı.

24 boyut, tek dikkat başlığı, tüm dizi, 8.192 hash embedding kovası, 753 semantik ek satırı, Adam 0,003, norm kırpma 5. Dizi kesme ve değerlendirmeye göre erken durdurma/ayar seçimi yok. BPE'nin gerçek sözlük boyutu 26.930; deney sınıflandırıcısı tam sözlük embedding/softmax tablosu kullanmıyor.

| Temsil | Eşit matris bütçesi macro-F1 | Aynı 1.000 adım macro-F1 | Eşit bütçe log-loss ↓ | Parametre |
|---|---|---|---|---|
| Standart BPE | %78,33 | %78,00 | 1,278 | 198.937 |
| P84, kök + ayrı ek paketi | %78,08 | %77,83 | 1,375 | 217.633 |
| P85, basit birleşim | %78,75 | %78,50 | 1,387 | 217.633 |
| P85, öğrenilen birleşim | %77,08 | %76,83 | 1,506 | 218.809 |

Log-loss küçük olduğunda daha iyidir. Basit birleşimin F1'i sayısal olarak BPE'den yüksek olsa da log-loss'u daha kötü. Bütün kollar eğitimde %100 sınıflandırma başarısına ulaştı; bu küçük görevde aşırı öğrenme var. Morfolojik kimliklerin korunması, bu kararların insan referansına göre doğru olduğu anlamına gelmez.

### Hesap bütçesi ve referanslar

Birincil koşul, her tohumda yaklaşık 59,4 milyar ileri+geri matris çarpımı birikimi. Dolgulu dikkat, projeksiyonlar, ek yinelemesi ve öğrenilen birleşimin iki projeksiyonu dahil. Bütçeye sığan en uzun tam minibatch öneki kullanıldı ve ayrıca tekrar hesaplandı. Adam, embedding/scatter, doğrusal olmayan işlemler, basit toplama, boşluk vektörü ekleme, softmax ve tokenizer hariç. **Eşit toplam FLOP veya duvar süresi iddiası yok.** İlk 1.000 adım sonuçları da saklandı.

BPE/P84 modelleri aynı veri, tohum ve bütçeyle daha önce eğitildiği için yerinde yeniden kullanıldı. Altı referans ve altı yeni model yüklendi; 400 değerlendirme olasılığı tamamında birebir yeniden üretildi. 1.000 adım ara sonuçlarında saklanmış tahminler kullanılır; bu ara ağırlıklar ayrıca teslim edilmez.

P84 ve iki P85 kolu aynı kök, BPE ve ek atomu embedding anahtarlarını kullanır; tüm atomları içeren hash çakışma sayıları aynıdır. Basit birleşimin P84'e göre parametre sayısı da aynı. Öğrenilen kol 1.176 parametre ekler. BPE daha az parametre kullanır; eşit parametre iddiası yok.

### Ön kayıtlı birincil ve ikincil farklar

| Ön kayıtlı öğrenilen birleşim eksi | Fark, yüzde puan | %95 aralık |
|---|---|---|
| Standart BPE | -1,25 | [-4,66; 1,91] |
| P84, kök + ayrı ek paketi | -1,00 | [-3,08; 1,06] |
| P85, basit birleşim | -1,67 | [-3,90; 0,67] |

Film kümelerine göre eşli bootstrap, 2.000 tekrar, üç tohum ortalaması; çoklu karşılaştırma düzeltmesi yok. Aralıklar sıfırı içeriyor; bu sonuçlardan üstünlük veya eşdeğerlik çıkarılamaz.

### Basit birleşimin ek keşifsel karşılaştırması

| Ek keşifsel basit birleşim eksi | Fark, yüzde puan | %95 aralık |
|---|---|---|
| Standart BPE | 0,42 | [-2,69; 3,59] |
| P84, kök + ayrı ek paketi | 0,67 | [-0,67; 1,97] |

Bu iki aralık eğitim sonuçları görüldükten sonra basit birleşimi yorumlamak için eklendi; ön kayıtlı birincil sınama değildir. Protokol, model, eşik veya eğitim sonuçları değiştirilmedi. Bu ayrım results/exploratory-simple-comparison.json içinde açıkça kayıtlı.

### Yeni kök-ek birleşimleri

Eğitimde 6.439 farklı fiziksel kök+ek birleşimi vardı. Değerlendirmedeki 3.853 bileşik karşılaşmanın 1.001'i eğitimde görülmemiş kök+ek birleşimi; 193'i görülmemiş fiziksel ek zinciri içeriyor. Hepsi yeni sözlük satırı ayırmadan kayıpsız kodlandı. Bu sayılar nadir sözcük doğruluğu kanıtı değildir.

## Süre ve bellek

Eğitim bittikten sonra her kol/tohum için yeni süreç, aynı ilk 14 değerlendirme yorumu kullanıldı. Bu yorumlar eski ekran görüntüsündeki 14 panel metni değildir. Açılış ve ilk tur üç süreç ortancası; sıcak değerler dokuz tekrar ortancası. OS dosya önbelleği temizlenmedi.

| Temsil | Açılış + ilk 14, sn | Sıcak toplam 14, ms | Sıcak yalnız model, ms | Ana konum |
|---|---|---|---|---|
| Standart BPE | 0,1409 | 8,13 | 4,14 | 798 |
| Standart BPE, saf Rust/JSONL | 0,4461 | 9,67 | 4,35 | 798 |
| P84, kök + ayrı ek paketi | 3,8836 | 257,17 | 6,17 | 908 |
| P85, basit birleşim | 3,8918 | 258,90 | 4,62 | 755 |
| P85, öğrenilen birleşim | 3,8883 | 255,82 | 4,67 | 755 |

Açılış + ilk sütunu model/tokenizer açılışı ve ilk kodlama/özellik/tensor/model işlemini kapsar; Python başlangıcı ve ortak NumPy importları hariç. P84/P85 P82 motorunu ilk encode sırasında açar. Basit ve öğrenilen birleşim aynı Rust wire çıktısını kullanır; sadece küçük modelin birleşim hesabı farklıdır.

BPE ana referansı Hugging Face'in Rust tokenizers kitaplığıdır. Ek saf Rust/JSONL satırı aynı BPE ID'lerini, P85 ile aynı alt süreç taşımasını kullanarak üretir. Bu satır da BPE'nin çok daha hızlı olduğunu gösteriyor; fark yalnız Python/Rust diline bağlanamaz.

Basit birleşimin sıcak turunda yaklaşık 240,37 ms P82 çözümleme, 6,99 ms temsile çevirme, 5,18 ms özellik/tensor ve 4,62 ms model var. Bileşen ortancaları toplam ortancaya tam eşit olmak zorunda değildir.

Daha az konum, modelin kendi süresini P84'e göre azalttı. Uçtan uca P84/P85 farkları yaklaşık yüzde birin altında; bu gürültülü küçük zaman farklarını güvenilir hız üstünlüğü diye yorumlamıyoruz. Yerel ek kodlayıcısının maliyeti sürdüğünden yalnız model süresi de bu CPU/küçük-model koşulunda BPE'den düşük değil. Büyük LLM veya GPU için genelleme yapılmadı.

| Temsil | İlk tur RSS toplamı, MiB | Yalnız Rust alt süreci, MiB |
|---|---|---|
| Standart BPE | 40,96 | Ayrı süreç yok |
| Standart BPE, saf Rust/JSONL | 40,29 | 6,39 |
| P84, kök + ayrı ek paketi | 48,64 | 14,47 |
| P85, basit birleşim | 48,54 | 14,47 |
| P85, öğrenilen birleşim | 48,74 | 14,50 |

NumPy sınıflandırıcısı bütün kollarda Python içindedir. Rust tokenizer Python başlatmaz. Çıkarımda optimizer durumlarının belleği bütün kollarda serbest bırakıldı; yukarıdaki RSS toplamları paylaşılan sayfaları iki kez sayabilir. Eşzamanlı tepe, VRAM veya üretim dağıtımı değildir. Yalnız Rust BPE yaklaşık 6,39 MiB; Rust P85 yaklaşık 14,47–14,50 MiB. Bellekte genel BPE üstünlüğü gösterilmedi.

### Eğitim süresi

| Temsil | Aynı 1.000 adım, sn | Eşit matris bütçesi, sn | Bütçeye sığan adımlar |
|---|---|---|---|
| Standart BPE | 11,02 | 41,21 | 3940/3925/3936 |
| P84, kök + ayrı ek paketi | 13,91 | 44,06 | 3223/3225/3225 |
| P85, basit birleşim | 13,05 | 52,13 | 4137/4128/4140 |
| P85, öğrenilen birleşim | 13,45 | 52,35 | 3980/3966/3979 |

Üç tohum ortalaması, tensor hazırlama hariç. BPE/P84 eğitim süreleri önceki deneylerin tarihsel ölçümleridir; çıkarım süreleri bu deneyde yeniden ölçüldü. Daha kısa dizi bütçeye daha çok güncelleme sığdırabilir; bütçe dışındaki optimizer maliyeti büyür. Birinci 1.000 adımda P85 basit kolunun matris bütçesi BPE'den küçük olsa da duvar süresi daha uzundur.

## Doğrulama ve yeniden üretme

- 2.084 metin: Rust/Python wire eşitliği, tam P84 blok dizisine geri dönüş, seçilmiş fiziksel kök/ek ID'leri ve UTF-8 eşitliği.
- Aynı 2.084 metinde P85'in kullandığı donmuş Rust BPE, HF oracle ID'leriyle eşit. P84'teki 5.331 Unicode/sınır testi korunmuş kaynak makbuzunun parçasıdır; bu deneyde tekrar çalıştırılmış gibi sayılmadı.
- 1–150 ek uzunluğunda 150 rastgele akış; 1394 bozuk/kesilmiş/kanonik olmayan paket reddi. 12 tam analiz ve 14 yeni encode P82 referansıyla eşit.
- Basit birleşim 153, öğrenilen birleşim 189 sayısal türev koordinatı; en büyük mutlak hata 1,14e-11 altında. Dolgu değişmezliği ve küçük sentetik öğrenme kontrolü geçti.
- Altı yeni + altı eski modelin tamamı yeniden yüklendi. Altı yeni bütçe ve azami tam-adım hesabı tekrar doğrulandı. 15 zamanlama süreci, 60 fazda gerçek metin -> wire -> model tahminleri kontrol edildi.
- protocol.json ve pre-training-freeze.json kalite eğitimi başlamadan yazıldı. Kapanış makbuzu önceki sürümlerin ve yeni çıktıların SHA-256 değerlerini korur.

Çalıştırma ve wire biçimi README.md'de. Native kaynak src/word.rs ve src/main.rs; önceki motor kaynakları yerinde salt okunur kullanılır. Betikler scripts altında; altı yeni model models altında. Hiçbir eski model/veri çoğaltılmadı ve eski deney silinmedi.

## Karar

Kullanıcının dinamik kök:ek fikrinin **konum sayısı ve kayıpsız bilgi taşıma** kısmı bu deneyde çalıştı. Basit birleşim yeni araştırmalar için daha sade bir referans; doğruluk kazananı veya yeni kararlı sürüm ilan edilmedi. Öğrenilen birleşim de olumsuz sonucu ile korunur.

Şimdiki dürüst cevap: Bu veri gruplarında BPE'den kısa ana diziler, korunmuş morfolojik bilgi ve birleşim başına yeni dev sözlük gerektirmeyen giriş temsili elde ettik. BPE'den genel olarak daha doğru, daha hızlı veya daha az bellek/depolama kullanan bir tokenizer elde ettiğimizi söyleyemiyoruz.

Bir sonraki yararlı adım, aynı aday/puan/ID sonuçlarını koruyarak P82 çözümleme süresinin hangi Rust aşamalarında harcandığını ölçmektir. Bu öneri yeni A1 kural/aday genişletme döngüsü değildir. Daha güçlü kalite iddiası için bu eski 400 yorumu tekrar ayarlamak yerine bağımsız değerlendirme gerekir. Bu deneyde yeni ayar döngüsü başlatılmadı.

Disk: rapor yazılırken V'de yaklaşık 10,24 MiB boş alan kaldı. Yeni büyük veri/model kopyası için alan yetersiz; mevcut sürümler korunuyor.
