# P78 — son doğrulama

## Sonuç

A1 geçiş, bağlam, koşul ve durum genişletme işlemleri Rust'a taşındı. 2.084 mevcut regresyon metninde 67.594 aday çağrısının bütün sonuçları, puanları, kararları, ID'leri ve UTF-8 dönüşleri referansla eşit. 564.000 doğrudan geçiş kontrolü ve 69 aynı süreç stres planı geçti.

| Rust süreci ölçümü | MiB |
|---|---:|
| Regresyon son RSS | 9,449219 |
| Regresyon tepe RSS | 9,667969 |
| Bütün kontrollerde tepe RSS | **10,054688** |

**10 MiB altı koşulu sağlanmadı:** stres tepesi sınırı 56 KiB aştı. Bunlar Rust alt sürecinin ölçümleridir; tam tokenizer ölçümü değildir. Python arama, projeksiyon, replay döngüsü ve sonuç/API işlemleri hâlâ kalıyor. Son tam motor ölçümü P70: son 91,05078125 MiB / tepe 102,5390625 MiB.

## Kayıt düzeltmesi

[Ayrıntılı ilk rapordaki](P78-NATIVE-KURAL-RAPORU.md) üretilmiş Rust kural kaynağı için yazılmış “337.660 bayt” bilgisi **338.596 bayt** olmalıdır. summary.json ve dosyanın gerçek boyutu zaten 338.596 bayttır. Bu düzeltme kaynak, binary, protokol, test sonucu veya RSS değerini değiştirmez. İlk rapor ve makbuz korunmuştur.

İlk makbuz, PowerShell SHA-256 ile bağımsız doğrulandı: 81 dosya / 13.011.473 bayt. P70–P77/P69 kayıtları ile C üzerindeki 323 korunan dosya aynı. Geçici klasör boş; __pycache__ ve çalışan P78 native süreç yok.

## Devam

Önce Rust çekirdeğinde bellek payı açılmalı. Bütün f32 bitlerini koruyarak işaret/mantis ve üs alanlarını ayrı saklama hesabı, 4 MiB ağırlık için yaklaşık 3,6783 MiB temsil öngörüyor (337.301 bayt kazanç). **Bu yalnızca boyut hesabıdır; uygulanmış bir native/RSS sonucu değildir.** Yeni deneyde bütün 1.048.576 katsayının bit eşitliği ve çalışma sırası korunarak doğrulanmalıdır.

Sonrasında donmuş DFS araması, tam ham analiz/fingerprint, tipli replay ve aday projeksiyonu taşınacak. Arama geçmişlerini dallar arasında paylaşmak, aynı bağlam ve izlerin sürekli kopyalanmasını önlemeli.

Tüm yeni deney dosyaları V diskinde. P21 seçimi, sözlük, kurallar, modeller ve 345.127 ID değişmedi. Kapalı TEST açılmadı; bu sonuçlar mevcut geliştirme/regresyon verisine aittir.

## Makbuzlar

- release-receipt.json: ilk kapanışın değişmemiş 81 dosyası.
- closure-receipt.json: ilk makbuz ve bu düzeltme notunu da kapsayan son ek makbuz.
- Kaynak ve binary sürümü **P78-v1** olarak kalır. Tamamlanmış testleri tekrar çalıştırma.
