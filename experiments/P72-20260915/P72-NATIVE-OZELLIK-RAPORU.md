# P72 — Yerel A3 özellik çıkarımı ve puan toplama

**Bileşen eşitliği geçti. Tam tokenizer için 10 MiB hedefi henüz sağlanmadı.**

P72, P71'deki özgün float32 toplama işlemini koruyup A3 özellik çıkarımını aynı Rust yürütücüsüne ekledi. Türkçe normalleştirme, Unicode 14.0.0 işlemleri, kanonik JSON yolunu okuma, bütün yerel/bağlam özellikleri, CRC32, indeks sıralama/tekilleştirme ve toplam/yerel/bağlam puanları native süreçte çalışır.

## Doğrulama

- **3.360.482 Unicode kontrolü**: bütün Unicode skalerleri tek başına ve iki sigma bağlamında; kanonik ayrışmalar, Hangul birleşimi, işaret sırası ve ek diziler. Türkçe lower ve ilk karakter isupper sonuçları özgün Python 3.11.9 ile aynı.
- Mevcut 12 özel durumdaki **113 gerçek aday**, ayrıca **420** JSON kaçış/bağlam/noktalama denemesi geçti.
- Eski geliştirme/regresyon verisindeki **2.084 metin / 67.594 aday çağrısı** geçti.
- Bu akışta **193,977 aday özellik dizisi**, **13,537,805 indeks** ve **581,931 float32 puan** karşılaştırıldı. Tam yerel/bağlam CRC32 dizileri de karşılaştırıldı.
- Native puanlar sonraki Python seçim/güven/kodlama akışına verildi. Tam aday/puan/karar izleri, sonuç nesneleri, token ID'leri ve UTF-8 geri dönüşleri eski P59 referansıyla eşleşti.
- Kapalı TEST kullanılmadı. Bunlar davranış eşitliği/regresyon denetimleridir; yeni bağımsız doğruluk ölçümü değildir.

## Bellek ve kapsam

| Ölçüm | MiB |
|---|---:|
| P72 native yükleme RSS | 7.719 |
| P72 native son RSS | 8.273 |
| P72 native süreç tepe RSS | 8.301 |
| P72 bütün kontrol süreçlerinin en yüksek tepe RSS değeri | 8.543 |
| P72 native son özel bellek | 4.898 |
| P70 tam tokenizer uzun akış son RSS | 91.051 |

P72 native süreç özgün **4 MiB A3 ağırlıklarının tamamını** içerir. Çalışma kümesi zorla boşaltılmadı. Son ve tepe RSS, tek tam regresyon geçişindeki sonlu gözlemlerdir; her girdi için genel bir üst sınır değildir.

**Aday üretimi, A3 seçim/kanıt düzenleme, A2 güven kapısı, kodlama ve Python doğrulayıcı bu native ölçümüne dahil değildir.** Bu nedenle P72 sayısı P70/P69 tam tokenizer sayısıyla eşdeğer kapsamda değildir. Python ile native bileşenin birlikte çalıştığı tüm sistem için <10 MiB iddiası yoktur. P72 kararlı girişe kurulmadı.

Hız deneyi yapılmadı; karşılaştırma ve iz toplama süresini üretim hızı diye kullanma. P70'in kısa tekrarlı kıyasında analiz süresi yaklaşık 5,02 katına çıkmıştı; P72 bu maliyetin tüm motor düzeyinde giderildiğini kanıtlamaz.

## Kayıtlar ve koruma

protocol-v1.json native kaynakları ve ilk çalıştırıcıyı dondurur. İlk izole başlatmada betik yolu eksikti; derleme/doğrulama başlamadan düzeltildi. İlk pilotta yardımcı common adı donmuş proje modülüyle çakıştı; native çağrı başlamadan durdu. protocol-harness-v2.json yardımcı modül adının ayrı sürümde düzeltilmesini kaydeder. İlk dosyalar/loglar, başarılı Unicode sonucu ve aynı native ikili korundu; yeniden derlenmedi.

P70/P71 makbuzları, P69 ve C: üzerinde korunan eski kaynaklar yeniden SHA-256 ile doğrulandı. P21 model, sözlük, aday, ID ve ham sınır değerleri değişmedi. Deneyin kaynakları, derleme/geçici dosyaları ve kayıtları V: üzerinde.

## Devam

Tam <10 MiB hedefi için kalan seçim/kanıt, A2 ve aday/kodlama katmanlarının aynı sözleşmeyle bağımsız yürütülmesi gerekir. Sonraki yeni deneyde önce A3 karar/kanıt ve A2 sayısal akışını incele; ölçüme dahil olmayan parçaları bellekte yokmuş gibi sayma. P70/P71/P72 bitmiş denetimlerini sebepsiz yeniden çalıştırma.
