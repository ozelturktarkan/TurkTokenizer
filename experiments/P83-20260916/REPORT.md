# P83 — Dinamik ek şablonu deneyi

## Sonuç

Dinamik ek paketi Rust'ta kayıpsız çalıştı. evlerimizden sözcüğü kök + ek paketi biçiminde dört konumdan ikiye indi; gerçek clE0001 / ylE0020 / hlE0026 kayıtları, NUMBER_PL / POSS_1_PLUR / CASE_ABL ve ler / imiz / den yüzeyleri korundu.

Bu sürüm genel verimlilikte BPE üstünlüğü göstermedi. Ekleri gruplayarak 84 metinde %8,66 daha az ana model konumu elde edildi; BPE'den hâlâ %65,48 fazla konum gerekiyor. Ek iç yapısını okuyan modelin yalnız paket kimliğini kullanan modele farkı +0,09 yüzde puan; güven aralığı sıfırı içeriyor.

Bu bir tamamlanmış geliştirme deneyi; yeni kararlı sürüm seçimi veya yeni bağımsız doğruluk kanıtı değildir. 10 MiB sınırı kabul koşulu değildir. P21/P82 sözlüğü, adayları, A2/A3 seçimi ve f32 ağırlıkları değişmedi.

## Temsil ve gerçek konum sayıları

| Küme | P82 | Kök + dinamik ek paketi | BPE | P82'ye göre azalma |
|---|---:|---:|---:|---:|
| 84 panel metni | 33.173 | 30.300 | 18.310 | %8,66 |
| 1.600 eğitim yorumu | 158.189 | 144.758 | 66.241 | %8,49 |
| 400 değerlendirme yorumu | 37.191 | 34.089 | 16.957 | %8,34 |

Boşluk, noktalama ve BPE'ye düşen bütün parçalar sayıldı. Sinir ağına bir kök vektörü ve ek zinciri için bir ortak vektör veriliyor; sıfır ekli kökler tek konumda. Paket içinde birden çok atom/bayt bulunması gizlenmedi. Dinamik kimlik sıradan bir LLM sözlük indeksi gibi kullanılmıyor.

### Neden tasarruf sınırlı?

84 metindeki 33.173 konumun 6.209'u kök, 6.344'ü ek atomu, 20.620'si mevcut küçük BPE/yerleşim parçası. 6.344 ek atomu 3.471 pakete iniyor: 2.873 konum tasarrufu. Paketlerin 1.498'i zaten tek ekli. En uzun zincir altı ek.

Mevcut kökleri ve BPE/yerleşim konumlarını sabit tutup bütün ekleri sıfır ek konumla taşıdığımız iyimser alt sınır bile **26.829**; BPE'nin 18.310'undan yüksek. Bu sınır, sonraki ek birleştirme formülünün tek başına açığı kapatamayacağını gösterir. Bütün olası tokenizer mimarileri için bir imkânsızlık iddiası değildir.

Ek tanısı: panelde yalnız boşluk spanları 8.830 token tutuyor. Mevcut küçük BPE'ye düşen sözcükler/korunmuş aralıklar ve boşluk sınırları ayrı araştırma hedefleridir; bu deneyde değiştirilmedi.

### Bayt maliyeti

- P82 u32 ID dizileri: 132.692 bayt.
- P83 ikili paket biçimi: 95.898 bayt.
- Aynı eski ID'lerin basit değişken uzunluklu tamsayı kodlaması: 63.461 bayt.

P83 biçimi u32 dizilerinden küçük, fakat bu basit değişken uzunluklu kodlamadan büyük. Konum sayısındaki azalma, dosya boyutunda aynı oranda sıkıştırma değildir. JSON'daki wire alanı gösterim/taşıma için hex kullanır; ikili bayt sayıları hex uzunluğu değildir.

## Küçük model karşılaştırması

Aynı 1.600/400 film ayrımlı yorum, mevcut yıldız tabanlı etiketler, üç tohum (8301/8302/8303). 24 boyutlu, tek dikkat başlıklı, tüm diziyi kullanan sınıflandırıcı. Kırpma yok. NumPy/CPU; LLM veya otoregresif üretim modeli değil.

Birincil karşılaştırma yaklaşık eşit ileri+geri matris çarpımı bütçesinde; ayrıca her kolda aynı ilk 1.000 minibatch kaydedildi. Bütçe Adam, embedding erişimi, aktivasyon, softmax ve kodlamayı kapsamaz; gerçek süreler ayrıca verilir. Tam toplam FLOP veya duvar süresi eşitliği iddia edilmiyor.

| Temsil | Yaklaşık eşit matris bütçesi macro-F1 | Aynı 1.000 adım macro-F1 | Etkin parametre |
|---|---:|---:|---:|
| Standart BPE | %78,33 | %78,00 | 198.937 |
| P82, eski dizi | %79,64 | %79,64 | 198.937 |
| Dinamik paket, yalnız kimlik | %79,90 | %79,98 | 198.937 |
| Dinamik paket, ek yapısını okuyan | %79,99 | %80,16 | 217.609 |

Film kümeleriyle eşli bootstrap, 2.000 tekrar; üç tohum ortalaması üzerinden yüzde puan farkları:

| Ek yapısını okuyan model eksi | Fark | %95 aralık |
|---|---:|---:|
| Standart BPE | 1,66 | [-2,68, 5,98] |
| P82, eski dizi | 0,35 | [-1,47, 2,22] |
| Dinamik paket, yalnız kimlik | 0,09 | [-2,39, 2,58] |

Üç aralık da sıfırı içeriyor. Eklerin iç yapısını paylaşmanın başarı katkısı bu pilotta gösterilemedi. Etiketler morfolojik doğruluk etiketi değildir; mevcut çözümleyicinin hataları bu paketlemeyle düzeltilmiş sayılmaz.

### Model ve değerlendirme sınırları

- Bütün kollarda 8.192 kovadan oluşan sabit hash embedding kullanıldı; standart BPE sözlüğünün gerçek boyutu 26.930, P82'nin fiziksel sözlüğü 345.127. Bu deney tam sözlük embedding/softmax belleğini ölçmez. Çakışma sayıları ham sonuçlarda.
- Ek modeli 752 adet (kural kaydı, morfem) atomunun ortak vektörlerini ve sırayı okuyan küçük tanh yinelemesini kullanır. 18.672 ek parametresi vardır: yaklaşık %9,39 fazla. Eşit parametre iddiası yok.
- Dinamik paket fiziksel ek kimliklerini taşır; aynı anlamlı fakat farklı yazımlı eklerin semantik izdüşümü paylaşılır. Fiziksel yüzey kimliği, yazımın tam geri dönmesini sağlar.
- Eğitimde 1.769 fiziksel, 1.689 semantik ek şablonu görüldü. Değerlendirmedeki 3.878 ek paketinin 193 fiziksel / 172 semantik şablon karşılaşması eğitimde görülmemiştir. Bunlar kayıpsız kodlandı; nadir biçim başarısı ayrıca kanıtlanmış değildir.
- Bütün modeller eğitim kümesinde %100 sınıflandırma başarısına ulaştı; değerlendirme log-loss değerleri yüksek. Bu küçük görevde aşırı öğrenme vardır. Değerlendirme sonucuna göre ayar/erken durdurma seçilmedi.
- Bu değerlendirme daha önce P56/P80'de görülmüştü. Sonuçlar geliştirme kanıtıdır. Kapalı TEST açılmadı.
- Girişteki ek bileşimini sınadık. Kök/ek üreten bir çıktı katmanı, üretim kalitesi ve LLM KV önbelleği ölçülmedi.

## Süre ve bellek

Önce eğitim bitti; ardından aynı ilk 14 değerlendirme yorumu üzerinde her kol için üç yeni süreç çalıştı. Bu 14 yorum, eski raporlardaki 14 panel metniyle aynı değildir. OS dosya önbelleği temizlenmedi. Açılış ayrı tutuldu.

| İlk 14 yorumu kodlama, ortanca | BPE | P83 |
|---|---:|---:|
| Süre | 0,003920 sn | 2,831091 sn |
| Konum | 798 | 1649 |
| İlgili süreç RSS | 24,91 MiB | 12,64 MiB |

BPE ölçümü Rust tokenizers kitaplığını çağıran Python sürecini, P83 ölçümü yalnız bağımsız Rust kodlayıcıyı içerir. Bu satır bütün dil modeli belleği veya eşit dağıtım biçimlerinin bellek karşılaştırması değildir.

P83'te ilk 14 yorumun ek paketleme aşaması toplam 0,1114 ms. Paketleme belirgin bir darboğaz değil; morfolojik çözümleme süresi korunuyor. Ayrı Rust paketleme denemesi 84.000 belgeyi 0,803 sn'de işledi; bu analiz süresi hariçtir.

### Gerçek araştırma hattı: metin -> kodlama -> özellik/tensor hazırlama -> model

Her iki kolda aynı Python/NumPy sınıflandırıcısı; P83 ayrıca Rust alt sürecini kullanır. İlk 14 yorum, üç tohum/süreç ortancası. Model açılışı hariç; sıcak tekrarlarda tokenizer önbelleği devrededir.

| Ölçüm | BPE hattı | Yapıyı okuyan P83 hattı |
|---|---:|---:|
| İlk 14 toplam süre | 0,010082 sn | 2,860651 sn |
| Sıcak 14 toplam süre | 0,007808 sn | 0,261711 sn |
| İlk tur süreç RSS toplamı | 43,29 MiB | 49,37 MiB |

RSS toplamı paylaşılan sayfaları birden çok sayabilir; eşzamanlı toplam tepe veya üretim LLM sistemi değildir. Deney sınıflandırıcısının Python belleği iki kola da dahildir; P83 Rust kodlayıcısı Python başlatmaz.

| Modelin 400 yorumu ileri işlemesi, kodlama hariç | Ortalama süre |
|---|---:|
| Standart BPE | 0,1009 sn |
| P82, eski dizi | 0,3617 sn |
| Dinamik paket, yalnız kimlik | 0,3208 sn |
| Dinamik paket, ek yapısını okuyan | 0,3208 sn |

| Eğitim, üç tohum ortalama (tensor hazırlama hariç) | Aynı 1.000 adım | Yaklaşık eşit matris bütçesi |
|---|---:|---:|
| Standart BPE | 11,02 sn | 41,21 sn |
| P82, eski dizi | 29,04 sn | 29,04 sn |
| Dinamik paket, yalnız kimlik | 28,27 sn | 31,09 sn |
| Dinamik paket, ek yapısını okuyan | 28,97 sn | 31,60 sn |

BPE daha kısa dizilerle eşit matris bütçesinde yaklaşık 3.930 güncelleme yapabildi; P82 1.000, opak paket yaklaşık 1.101, yapılı paket yaklaşık 1.089. Güncelleme sayısı Adam gibi bütçe dışındaki maliyetleri artırır. Bu nedenle matris bütçesi ile gerçek eğitim süresi aynı şey değildir.

## Doğrulama

- 2.084 belge: Rust/Python paket biçimleri eşit; açılan eski ID'ler ve UTF-8 metin birebir aynı.
- 50 rastgele ek akışı, 129 ek uzunluğuna kadar; 150 bozuk paket reddi. Rust birim kontrolü ayrıca 1–299 ek uzunluklarını sınadı.
- 12 mevcut tam analiz örneği P82 ile eşit; ilk 14 değerlendirme yorumunun yeni Rust çıktısı eski doğrulanmış ID'lerle eşit.
- 137 sayısal türev kontrolünde en büyük mutlak hata 1,44e-11'den küçük; dolgu değişmezliği ve küçük eğitim kaybı düşüşü geçti.
- 12 kaydedilmiş model yeniden yüklendi; değerlendirme olasılıklarının tamamı yeniden üretildi.
- Baştaki kaynak/protokol/veri özetleri pre-training-freeze.json içinde. Kapanış makbuzu P21/P81/P82 ve ortak veri dosyalarını ayrıca korur.

## Karar ve sonraki anlamlı soru

P83 bir araştırma prototipi olarak korunur; mevcut genel giriş değiştirilmez. Bu uygulamayla 'BPE'den daha az token ve daha yüksek doğruluk' iddiası desteklenmiyor.

Sonraki deney için gerekçeli hedef, aynı morfolojik bilgiyi korurken küçük BPE'ye düşen parçaların ve ayrı boşluk konumlarının maliyetini azaltmaktır. Bu, ayrı temsil/arayüz deneyi olmalı; mevcut donmuş sürümlere sessizce aktarılmamalı. Otomatik yeni A1 aday/kural geliştirme döngüsü başlatılmadı.

Dosyalar: summary.json; protocol.json; results/classification-summary.json; results/native-validation.json; results/position-diagnostics.json; results/e2e-*.json; models/*.npz; src/*.rs; scripts/*.py.
