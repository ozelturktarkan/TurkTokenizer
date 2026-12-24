# P82 — daha hızlı, daha az bellek kullanan Rust çalışma zamanı

## Sonuç

P82 kabul edildi: aynı oturumda tekrar ölçülen P81'e göre ilk kodlama **1,73 kat**, sıcak kodlama **1,73 kat** hızlı; ilk 14 metinden sonraki tüm uygulama RSS'si **%10,89 daha düşük**. Bütün davranış kontrolleri geçti.

## Aynı oturumda P81 / P82

| Ölçüm — üç yeni sürecin ortancası | P81, 8 MiB aday önbelleği | P82, 4 MiB aday önbelleği |
|---|---:|---:|
| İlk 14 metni kodlama | 16,93 sn | 9,80 sn |
| Aynı metinlerin iki sıcak turu, toplam 28 kodlama | 3,22 sn | 1,86 sn |
| İlk 14 sonrası tüm uygulama RSS | 17,76 MiB | 15,83 MiB |
| Sıcak turlar sonrası RSS | 18,14 MiB | 15,75 MiB |
| Açılış | 0,74 sn | 0,75 sn |

Koşu sırası P81, P82, P82, P81, P81, P82. Aynı donmuş 14 metin, aynı model dosyaları ve ID kontrolleri kullanıldı. Her uygulama tek Rust süreci; Python DLL'si/alt süreci yok. Dış fixture doğrulama aracı uygulama dışında kalır ve model hesabı yapmaz.

Kodlama isteği/yanıt aktarımı süreye dahil, decode ve sonuç kontrolleri hariç. Açılış ayrı ölçüldü; 16 model dosyasının SHA-256 kontrolünü içerir. İşletim sistemi dosya önbelleği temizlenmedi, çalışma kümesi yapay olarak küçültülmedi. RSS fiziksel çalışma kümesi anlık görüntüsüdür; tepe değerleri ve min/max örnekler summary.json içinde. Bunlar yerel geliştirme/regresyon ölçümleridir.

## İki değişiklik

1. **Küçük okumaları önbelleğe alma.** Her model tablosu/lexeme dosyası en fazla sekiz adet 4 KiB sayfa tutar. Konum değişimi mantıksal imleci günceller; sayfa bellekteyse tekrar işletim sistemi okuması yapılmaz. 13 dosya için sayfa verisi üst sınırı 416 KiB; yönetim bilgileri ayrıca yer kaplar. Dosyalar değişmez ve açılışta hash kontrolünden geçer.
2. **Kullanılmayan metin kapasitesini kaldırma.** Aday önbelleğinin JSON metinleri String yerine Box<str> ile tam uzunlukta tutulur. Geliştirme ölçümünde P81'in 3,20 MiB içerik için yaklaşık 6,46 MiB ayırdığı görüldü. Aynı 964 aday kümesi P82'de yaklaşık 3,25 MiB ücretlendirilen alana sığıyor; 4 MiB sınır yeterli. Girdi sayısı sınırı 1.024 olarak kaldı.

Bu iki değişiklik f32 bitlerine, model aritmetiğine veya dil kurallarına dokunmaz. Yeni bir sıkıştırma formatı/harici bağımlılık yok. Profil sayaçları son uygulamanın modül ağacından çıkarıldı.

Geliştirme amaçlı eş profillerde 491.754 tablo araması 7,85 saniyeden 1,08 saniyeye indi. Bu süre tablo arama kodunu ve okumayı birlikte ölçer; yalnız fiziksel disk bekleme süresi veya ayrıntılı CPU örnekleme profili değildir. Geliştirme sonuçları resmi karşılaştırmanın yerine kullanılmadı.

## Uzun kullanım ve bellek sınırları

- Yeni P82 ile aynı süreçte 2.084 belgeyi yalnız encode/decode: son RSS **19,05 MiB**, tepe **19,82 MiB**.
- Bütün adayları/puanları/tam sonuçları döken P82 doğrulaması: tepe **55,04 MiB**.
- P81'in önceki makbuzlu aynı uzun kodlama deneyinde tepe **23,17 MiB**, ayrıntılı doğrulamada **58,07 MiB** idi. Bu iki P81 uzun deney bu oturumda yeniden çalıştırılmadı.

4 MiB toplam uygulama RAM kotası değildir. Ağırlıklar, sonuç nesneleri, geçici çalışma alanı, disk sayfaları ve bellek ayırıcının ek alanı ayrıca yer kaplar. Tam uygulama için <10 MiB veya tüm girdilerde sabit bir tepe değeri iddia edilmiyor. Aday önbelleğini çok küçültmek yeniden hesaplamayı artırabilir.

## Doğrulama

- **2.084/2.084 belge ve 67594 sözcük karşılaşması:** tam sonuç, bütün adaylar, bütün A3 puanları, kararlar, ID'ler ve UTF-8 geri dönüş P59/P56 referanslarıyla eşit. Kanonik özetler float bitlerini ve tuple/list ayrımını kapsar.
- Her belgede hızlı encode, tam analiz ID'leriyle eşleşti; ayrıca 2.084 belge yalnız encode/decode yolundan geçti.
- 12 küçük tam sonuç; 32 uç tam sonuç; 86 ham analiz; 86 aday kümesi; 288 arama bütçesi; 14 bayt geri dönüşü; 15 geçersiz ID; 14 JSON kontrolü.
- Yeni sayfa okuyucusu 12.000 okuma/sayfa sınırı/tampon değiştirme/EOF durumunda normal File ile eşit; başarısız negatif/taşan konum ve boş okuma kontrolleri geçti.
- Rust kütüphanesi ve örneği doğrudan çevrimdışı rustc ile derlendi, encode/decode/analyze eşitliği geçti. Kaynak Cargo manifesti dış crate gerektirmez.
- Teslim exe'si temiz PATH/geçersiz PYTHONHOME ortamında 12 tam sonuçla doğrulandı; yalnız bir Rust süreci ve sıfır Python DLL'si gözlendi.
- PowerShell kullanım örneklerinin sözdizimi ve Unicode/JSONL çağrıları doğrulandı.

Aday motoru, arama bütçeleri, ID'ler, sözlük/ek kuralları, sınırlar, BPE ve A2/A3 aritmetiği değişmedi. Kaynak farkları results/source-audit.json içinde. Kapalı TEST açılmadı, yeni eğitim yapılmadı; yeniden kullanılan veriler bağımsız morfolojik doğruluk kanıtı sayılmıyor. P80 sınıflandırma sonuçları tarihsel sonuç olarak kalıyor.

## Teslim ve disk alanı

V diskinde başlangıçta yaklaşık 87 MiB boş alan vardı. 94,35 MiB model dosyası kopyalanmadı; P82 mevcut **V:\TurkTokenizer\Deneyler\P81-20260916\data** dosyalarını hash doğrulamasıyla salt okunur kullanır. Eski P81 veya başka kullanıcı dosyası silinmedi.

- Paket kullanımı (yerel kayıt)
- [Rust kaynak API'si](src/runtime.rs), [Rust örneği](examples/roundtrip.rs), [P82 derleme betiği](build-p82.ps1)
- [Ölçüm özeti](summary.json), [donmuş protokol](protocol-v1.json), [nihai makbuz](release-receipt.json)

Eski Python load_selected girişini değiştirmedik; yeni sürüm exe veya turktokenizer_p82 Rust kütüphanesidir. Yeni kaynak/derleme/geçici/sonuç dosyaları V diskindedir; C diskinde yalnız yeni DEVAM-NOKTASI-P82.md devam notu tutulur. Kaynakta protocol-v1 kapsamındaki build.ps1 P81'den devralınan hazırlık kopyasıdır; paylaşılan veri yolunu doğru gösteren teslim betiği build-p82.ps1'dir.
