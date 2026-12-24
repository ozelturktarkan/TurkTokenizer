# P73 — Yerel A3 karar ve A2 güven hesapları

**A3/A2 bileşeninin eşitlik kontrolleri geçti. Tam tokenizer için 10 MiB hedefi hâlâ açık.**

P72 özellik çıkarımı ve float32 puan toplama korunarak aynı Rust yürütücüsüne aday tekilleştirme/tercih sırası, seçim, olasılık, bağlam kanıtı, ad belirsizliği, A2 özellikleri, logit, risk ve kabul/red hesabı eklendi.

## Doğrulama

- **2.084 eski geliştirme/regresyon metni / 67.594 aday çağrısı** geçti.
- **193.977 adayın 581.931 toplam/yerel/bağlam puanı** ve tam A3 kararı birebir eşleşti.
- **3,263,952 A2 özellik değeri ve 61,584 logit** float64 bitleriyle karşılaştırıldı. A2'nin kabul/red sonucu, nedeni, risk ve eşik değerleri de eşit.
- Native kararlar tam Python akışında kullanıldı. Sonuç nesneleri, tüm aday/puan/karar izleri, token ID'leri ve UTF-8 geri dönüşleri eski P59 referansına eşit.
- **122.667 frekans kaydı**: yeni ikili dosyaların özgün değer ve sıra denetimine ek olarak native okuyucuyla her anahtar sorgulandı.
- **45.054 exp/log/log1p sonucu**, **2.224.134 Unicode isupper kontrolü**, **212 seçim senaryosu** ve **48 A2 karar dalı** geçti.
- Kapalı TEST açılmadı. Bu sonuç mevcut geliştirme/regresyon verisinde davranış eşitliğidir; yeni bağımsız doğruluk ölçümü değildir.

## Bellek

| Ölçüm | MiB |
|---|---:|
| Native yükleme RSS | 7.730 |
| Native tam regresyon son RSS | 8.566 |
| Native tam regresyon tepe RSS | 8.617 |
| Native son özel bellek | 5.113 |
| Bütün native test süreçlerinin en yüksek tepe RSS'i | 8.617 |
| Son tam tokenizer ölçümü — P70 uzun akış sonu | 91.051 |

Native süreç bütün **4 MiB A3 ağırlıklarını**, özgün A2 katsayılarını/eşiğini ve frekans okuma işini içerir. Frekans dosyaları toplam **10.989 MiB disk alanı** kullanır; indeksler ve kayıtlar küçük dosya okumalarıyla alınır, tüm tablo RAM'e veya mmap'e açılmaz. Çalışma kümesi zorla boşaltılmadı. İşletim sisteminin dosya önbelleği süreç RSS'ine dahil değildir; bu toplam makine RAM'i kıyası değildir. Ölçümler sonlu test gözlemleridir, her büyüklükte girdi için üst sınır değildir.

## Native dışında kalanlar

Python hâlâ donmuş A1 aday üretimini, fiziksel aday parçalarının tercih metni için JSON serileştirilmesini, codec kodlanabilirlik sorgusunu, ham metin planı/sınırları ve token kodlama/çözmeyi yürütür. Ayrıca bu deneyin doğrulama köprüsü özgün Python referansını da çalıştırır.

**Dolayısıyla native bileşen belleği tam tokenizer belleği değildir.** Doğrulama köprüsü üretim yükleyicisi olarak sunulmaz. P73'ün bütün Python+native sistemi için <10 MiB veya P70'e göre hız kazancı iddiası yoktur. Kararlı yükleyici/seçim değiştirilmedi.

## Kaynak ve model koruması

A1/A2/A3 sözleşme kimlikleri summary.json ve protocol-v1.json içinde. P72 puan toplama ve Unicode tabloları bayt düzeyinde aynı; özellik çıkarımındaki tek değişiklik mevcut yol okuyucusunun görünürlüğü. A2 katsayıları/eşiği ve bütün frekans değerleri özgün ikili sayılarla taşındı; yeniden eğitim veya ayar seçimi yok.

Windows C matematik işlemleri ucrt üzerinden çağrılır; sürümün dosya SHA-256 özeti, Python yerleşik math modülünü taşıyan python311.dll özeti, Rust derleyici sürümü/komutu ve ikili özetleri kaydedildi. İlk ortam kaydı ayrı math.pyd varsayımı nedeniyle protokol/derleme başlamadan durdu; yerleşik modül bilgisiyle düzeltildi. İlk taslak ve açıklama korunur. Native ilk derleme ve bütün temel/pilot/regresyon kontrolleri geçti.

P70/P71/P72/P69 makbuzları ve C: üzerindeki 323 korunan kaynak/artifact dosyası doğrulandı. Yeni deneyin bütün kaynak, veri, derleme ve geçici dosyaları V: üzerinde.

## Devam

Tam <10 MiB hedefi için kalan A1, ham metin planı/sınırları ve codec aynı sözleşmeyle bağımsız yürütülmeli. Sonraki yeni deneyi bu kalan katmanlardan birine ayır; başarılı A3/A2 hesaplarını yeniden tasarlama, eski testleri sebepsiz tekrar çalıştırma.
