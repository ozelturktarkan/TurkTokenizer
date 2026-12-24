# P74 — Yerel codec ve ortografik sınır kararı

**A3/A2 ile aynı Rust sürecine eklenen codec ve ortografik sınır katmanı eşitlik kontrollerini geçti. Tam tokenizer için <10 MiB hedefi hâlâ açık.**

P73'ün doğrulanmış 10 Rust modülü bayt düzeyinde korunur. Yeni katman sabit morfoloji ID araması, ID yüzeyleri, kodlanabilirlik, BPE, morfolojik yol kodlama, bayt çözme ve P20 ortografik sınır kararını yürütür. A1 adayları, model katsayıları/eşiği, ID'ler, sözlük ve BPE kuralları değişmedi.

## Doğrulama

- **345.127 ID yüzeyi** ve **342.815 kök/ek arama kaydı**, hem dışa aktarılan dosyalar yeniden okunarak hem Rust okuyucusuyla kaynakla karşılaştırıldı.
- **69.729 BPE girdisi**: bütün 65.536 bayt çifti, 256 tek bayt, 2.304 sabit BPE parçası; 255/256/257 ve diğer parça sınırları; tekrarlı örüntüler ve sabit tohumlu rastgele ham baytlar. ID dizileri ve geri çözülen baytlar eşit. En uzun temel girdi 16.384 bayt.
- **1.112.064 Unicode skalerinin** isalpha/isalnum/isspace ve casefold sonuçları Python Unicode 14.0.0 ile eşit.
- **377 sınır senaryosu**: Unicode boşlukları, noktalama, birleşik gruplar, kısaltmalar ve açık ABBREVIATION birimi.
- Eksik kök/ek, yanlış morfolojik geri dönüş, boş yol ve ayrı LAYOUT parçalarının BPE sınırları denetlendi. Native çözücü rezerv/taşan ID'leri reddediyor. Python giriş köprüsündeki int/bool ayrımı, yineleyicinin iki kez tüketilmesi ve geçersiz UTF-8 hataları da korundu.
- **2.084 mevcut geliştirme/regresyon metni / 67.594 aday çağrısı** geçti. **193.977 adayın 581.931 puanı**, A3 kararları, A2'nin 3,263,952 ara özelliği ve 61,584 logiti bit düzeyinde aynı.
- Tam koşuda **202,952 aday kodlanabilirlik kontrolü**, **67.594 ortografik sınır kararı**, **50,574 morfolojik yol kodlaması** ve **95,772 BPE kodlaması** Rust tarafından yürütüldü. Native çıktı tam akışta kullanıldı.
- Tam sonuç nesneleri, bütün aday/puan/karar izleri, token ID'leri ve UTF-8 geri dönüşleri eski P59 referansıyla eşleşti.
- Kapalı TEST açılmadı; mevcut regresyonda eşitlik, yeni bağımsız doğruluk ölçümü değildir.

## Bellek

| Ölçüm | MiB |
|---|---:|
| Birleşik native sürecin yükleme RSS'i | 7.758 |
| Tam regresyon sonunda native RSS | 8.680 |
| Tam regresyon native tepe RSS | 8.824 |
| Son native özel bellek | 5.141 |
| Bütün P74 test süreçlerinde en yüksek tepe RSS | 9.078 |
| Son tam tokenizer ölçümü — P70 uzun akış sonu | 91.051 |

Bütün **4 MiB A3 ağırlıkları**, özgün A2 katsayıları, frekans dosyası erişimi, BPE kuralları, codec ve P20 sınır hesapları aynı native süreçte. Yeni codec dosyaları **22.828 MiB disk alanı** kullanır. P73'ün 10.989 MiB frekans dosyaları ve P71 ağırlıkları salt okunur paylaşılır; kopyalanmadı.

Codec/frekans indeksleri ve kayıtları küçük dosya okumalarıyla alınır; tablolar bütünüyle RAM'e veya mmap'e yüklenmez. Codec sorgu önbelleği eklenmedi. Çalışma kümesi zorla boşaltılmadı. OS dosya önbelleği süreç RSS'ine dahil değildir; toplam makine RAM'i kıyası yapılmıyor. Bunlar sonlu test ölçümleridir; her büyüklükte girdi için bellek üst sınırı değildir.

## Kalan işler ve ölçüm kapsamı

**Bu native bileşen ölçümü tam tokenizer belleği değildir.** Python hâlâ A1 aday üretimini, P19 ham metin planını/korunmuş aralıkları, fiziksel yol tercihinin JSON serileştirilmesini ve sonuç nesnesinin birleştirilmesini yürütür. Metin/tip hata köprüsü ve özgün referans doğrulayıcı da Python tarafında.

P74 doğrulama köprüsü üretim yükleyicisi değildir. entries yalnız uzunluğu gereken akış için temsil edilir; bütün Python codec kayıt/Mapping API'sinin yerine geçen genel bir paket iddiası yoktur. Deney protokolünde çerçeve/batch sınırları bulunur. Kararlı yükleyici/seçim değişmedi. Tam Python+native sistem için <10 MiB veya hız kazancı iddiası yoktur; bu koşu hız kıyası değildir.

Tam hedef için kalan A1 ve P19 ham plan katmanlarının aynı davranışla bağımsız yürütülmesi gerekiyor. Bir sonraki yeni deney kalan bu bileşenlere odaklanmalı; başarılı A3/A2/codec hesaplarını yeniden tasarlamamalı.

## Koruma ve yeniden üretim

protocol-v1.json kaynak/veri/test dosyalarını, model/sözleşme kimliklerini, Rust derleyicisini ve komutunu sabitler. binary-v1.json yürütücünün özetini tutar. build.json dışa aktarım ve Unicode tablosu kökenini içerir. Kaynak katmanların hash'leri ve eski makbuzlar kapanışta tekrar doğrulandı.

P70/P71/P72/P73, P69'un 42 kaydı ve C: üzerindeki 323 korunan kaynak/artifact değişmedi. Bütün yeni deney, veri, derleme, sonuç ve geçici dosyalar V: üzerinde. C: tarafında yalnız küçük devam işaretçisi bulunur.
