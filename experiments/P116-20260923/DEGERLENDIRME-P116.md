# P116 — Ön filtre planı: küçük, ölçülmüş yerel kazanım

## Karar

**Tekrar geçişinin toplam süresi yaklaşık %2,07 azaldı; ilk geçişte kazanım belirsiz kaldı.** Bu yüzden ön kayıtlı “ilk ve sıcak birlikte kazanım” koşulu geçmedi. P116, sonraki çalışmada karşılaştırılabilecek bir aday olarak korunuyor; kararlı seçim veya genel BPE üstünlüğü ilan edilmedi.

Bu değişiklik, önceki sözcüklerin cevaplarını saklayan önbelleği büyütmüyor. Her hedef için ek maskesini üretirken yapılan tekrarlı işi azaltıyor. Önbellek 4 MiB / 1.024 kayıt olarak kaldı.

## Ne değişti?

876 kural satırının değişmeyen koşulları bir kez hazırlanıyor. Aynı koşula sahip satırlar 531 ortak kontrol kullanıyor; her hedefte sonuçlar özgün 876 satırlık maskeye geri açılıyor. Ek metni yanında fiil/şimdiki zaman koşulu ve koşulsuz kabul ayrımları korunuyor. Hedef metinleri veya cevapları bu planda saklanmıyor.

Plan ilk gerçek filtre çağrısında kuruluyor. Açılıştaki gözlem çağrıları planı önceden hazırlamadı; bunun koşusu sırasında doğrulaması da yapıldı. Ana ölçümlerde profil ve oracle kodu kapalıydı.

## Aynı 84 metindeki süreler

Altı taze süreç çifti, dönüşümlü AB/BA sırası. Her süreçte ilk geçiş ve üç tekrar; sıcak değer önce süreç içi, sonra süreçler arası medyan. BPE üç taze süreçte aynı yerel Rust sürücüsüyle ölçüldü.

| Ölçüm | Referans | P116 |
|---|---:|---:|
| İlk 84 metin | 7,031 sn | 6,905 sn |
| Tekrar 84 metin | 6,495 sn | 6,350 sn |
| Açılış + init + ilk geçiş | 8,181 sn | 8,042 sn |

Karar tablodaki bağımsız medyan farkından değil, altı eşleştirilmiş oran üzerinden verildi. 50.000 bootstrap örneği, sabit seed 1162026:

| Ölçüm | Aday/referans geometrik oranı | %95 aralık | Sonuç |
|---|---:|---:|---|
| İlk | 0,989727 | 0,976852–1,008858 | Belirsiz |
| Tekrar | 0,979270 | 0,969563–0,990105 | Yerel kazanım |
| Açılış + init + ilk | 0,990027 | 0,978955–1,006608 | Belirsiz |

Sıcak sürede tahmini azalma %2,07; bu yöntemin %95 aralığı yaklaşık %0,99–%3,04 azalma. İlk geçişte aday bir çiftte daha yavaştı; o çift çıkarılmadı, ölçümler başarı elde etmek için tekrarlanmadı. OS önbelleği boşaltılmadı. İlk panel kendi içindeki sözcük tekrarlarından yararlanabilir; bu, her sözcüğün önbelleksiz ölçümü değildir.

Ek taze süreçlerde tek “evlerimizden” çağrısının medyanı 3,902 ms → 4,439 ms oldu; altı çiftin beşinde aday daha yavaştı. Bu ölçüm ilk plan kurulumunu içeriyor ancak bütün farkı tek başına plan kurucusuna atfetmiyor. Büyük panelin ilk geçişi ile tek sözcüğün ilk çağrısı farklı kullanım durumlarıdır.

## Ön filtrede ne oldu?

Ayrı birer tanı sürecinin üç tekrar medyanları:

| Kapsam | Referans | P116 |
|---|---:|---:|
| Ön filtre | 0,327862 sn | 0,133913 sn |
| Bütün arama | 3,833395 sn | 3,630112 sn |
| Kural döngüsü, çocuk işlemleri dahil | 2,197147 sn | 2,194178 sn |

Ön filtrenin ölçülen süresi yaklaşık %59,2 azaldı. Bu tek tanı çiftinin betimleyici sonucudur; alt kapsam için altı çiftlik ayrı bir güven aralığı veya yeni bir ölçüm yükü kabulü yapılmadı. Ana hız sonucu yukarıdaki araçsız altı çift hesabıdır. Kural döngüsünün büyük maliyeti devam ediyor.

## Bellek bedeli

- Planın hesaplanan kalıcı heap kapasitesi: **58.784 bayt / 57,41 KiB**; sabit OnceLock alanı 56 bayt.
- Her hedefte 531 bool değerlik ek geçici dizi; önceki 876 bool çıktısı da üretiliyor. Tahsis sayıları ve kapasite, allocator üst yükü dahil toplam RAM değildir.
- Çalıştırılabilir dosya: 1.388.544 → 1.389.568 bayt, **+1 KiB**.
- Son native WS medyanı: 75,891 → 75,680 MiB; özel ayrılmış bellek medyanı: 18,924 → 19,025 MiB.

Eşleştirilmiş bellek farklarının yönleri karışık. Örneğin özel bellekte çift farklarının medyanı −0,268 MiB iken iki grubun medyan farkı +0,102 MiB. Bunlar farklı özetlerdir; planın pozitif tahsis bedelini “RAM kazancı”na çevirmiyoruz. Süreç tepe sayaçları planın geçici kurulum maliyetini tek başına ayırmaz; önceki büyük init tepesi bunu örtebilir.

## Eşitlik ve kapsam

2.084 metinde fiziksel ID, wire, UTF-8 ve geri açma; 484 tam analiz eşleşti. Eski P115 analiz özeti değişmedi. 396 ham arama/sınır durumu ve önbellek kenar durumları geçti.

Değişmeden tutulan eski possible() fonksiyonu bağımsız referans olarak kullanıldı:

- Gerçek 2.084 metnin 39.642 filtre çağrısında **34.726.392 satır eşitliği**.
- Doğrudan ham sınır kontrolleriyle toplam 40.036 çağrı / 35.071.536 satır eşitliği.
- 5.922 sentetik/Unicode hedefte ham ve Rust-normalize biçimleriyle 10.375.344 ek satır karşılaştırması.
- Aynı ekin farklı bayrakları, boş/None ek, TAM_IMP, COP_PRESENT ve dört şimdiki zaman varyantı; mevcut prefix-implication ve profiler testleri.

24 ana geçişin önbellek durumları referans ve P115 ile eşit. Ayrı tanı çiftinin dört geçişinde iş sayaçları ve önbellek eşit. Kurallar, adaylar, arama sırası/bütçesi, skorlar, ID ve f32 sözleşmesi korundu. Bu, bağımsız insan morfoloji doğruluğu veya yeni F1 başarısı iddiası değildir; kapalı TEST kullanılmadı.

138 deney dosyası ve 134 dış dosya makbuzla doğrulandı. Makbuz SHA-256: 94895de714deb2faa9b5eecd481941c392f1f52151353b0653f748ed762cdb31.

Muhalif ayrıca bütün bu dosya özetlerini, altı çiftin üç bootstrap hesabını, 48 TürkTokenizer ve 12 BPE geçişini, 24 önbellek karşılaştırmasını ve sekiz tanı geçişinin süre ağacını bağımsız yeniden kontrol etti. İnceleme geçti; sıcak kazanım/ilk belirsizlik/RAM kazancı yok hükmünü destekledi. Bu, aynı yerel verinin ayrı ajan denetimidir; yeni bağımsız değerlendirme verisi veya insan doğruluk onayı değildir.

## BPE'ye göre durum

BPE tekrar süresi 0,047864 sn; P116'nınki 6,350 sn. Bu yerel arayüz ölçümünde arada hâlâ yaklaşık 133 kat süre farkı var. TürkTokenizer'ın 15.940 birleşik sözcük/şablon konumu ile BPE'nin 18.310 düz ID'si eşit düz LLM sözlüğü/embedding işi değildir. Bu deney genel BPE üstünlüğü göstermedi.

## Sonraki hipotez

Sıcak 84 metinde, ön filtrenin zaten reddettiği kural/mid adımları döngüde **27.056.068 kez** yeniden görülüp atlanıyor. Gerçek kural denemesi 1.301.854, durum genişletmesi 179.293. Bu sayı 27 milyon pahalı kural uygulaması yapıldığı anlamına gelmez; çoğu ucuz maske kontrolü ve döngü adımıdır.

Somut aday: her hedef için sınıflara göre izinli kural listesini bir kez hazırlamak; eski sıra, tekrarlar ve mid sırasını koruyarak her arama durumunda bu listeyi kullanmak. Böylece elenmiş kuralların tekrar dolaşılması azaltılabilir. Liste oluşturma, geçici bellek, skipped sayacının eşdeğer muhasebesi ve suffix_oracle davranışı ayrıca kontrol edilmelidir. Mevcut kodun atlayacağı sınıfları atlama sırası da değişmemelidir.

Bu hipotez henüz uygulanmadı veya ölçülmedi. 27 milyon ucuz kontrolün ne kadar süre tuttuğu bilinmiyor; %57'lik döngü payının tamamı buna yazılamaz. P117 başlatılmadı; otomatik devam kapalı.

Muhalif'in sonraki hipotez için koşulu: surface::classes ve PROPN/quote/NoQuote kontrolleri aynı kalmalı. Ön hesaplı skipped toplamı yalnız gerçekten ziyaret edilen ve PROPN kontrolünden geçen sınıfa eklenmeli. suffix_oracle derlemesinde eski yürüyüş ve yanlış reddi arayan apply kontrolleri özgün sırada korunmalı. Yeni izinli çift listesi ve atlanan adet, her sınıfta eski iç içe döngüyle birebir karşılaştırılmalı. Liste oluşturma ve geçici bellek maliyeti saklanmamalı.
