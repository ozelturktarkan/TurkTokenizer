# P63 — Şablonlu kompakt codec deneyi

Sonuç: **KABUL**, ayrı deney girişi `optimized_p63.load()`.
Üçer taze süreç ortancasında toplam çalışma süreci RAM'i
**436.64 → 226.02 MiB**:
**210.62 MiB / %48.24 azalma**.
Standart BPE aynı ölçümde **26.83 MiB**.
P63'ün BPE altında RAM kullanması bu deneyde **sağlanmadı**.

## Ne değişti?

345.127 kayıt, 9 veri kayıt şablonu ve ortak byte havuzu üzerinden temsil edilir.
ID'ler, adaylar, A1 kuralları, A2/A3, ham sınırlar ve BPE aynıdır. Kök/ek kodlaması
zaten ayrıdır; bu deney mevcut kayıtların bellekteki biçimini değiştirir.

`models/codec-p63/image.bin`: **21621577 byte / 20.62 MiB**.
Alan sırası şablonda, yüzeyler ortak byte havuzunda, alan değerleri küçük sayısal
indekslerde saklanır. `key` JSON metni ve `surface_hex` ihtiyaç anında oluşturulur.
8 özel, 2.304 BPE, 340.572 kök yüzeyi ve 2.243 ek yüzeyi kaydı korunur.

Arama indeksi deterministik CRC32 ile yer bulur, ardından **tam anahtarı** kontrol
eder; hash çakışması farklı parçayı aynı ID saydırmaz. Aynı sorguların yeniden
oluşturma maliyeti 4.096 kayıt / 1 MiB hesaplanan saklama bütçeli LRU ile azaltılır.
Bu bütçe toplam RAM üst sınırı değildir.

İkili görüntü yalnız bir kez, doğrulanmış P62/P21 codec'inden çevrimdışı üretildi.
Bu hazırlık tam eski codec'i yükler; çalışma zamanında ise görüntü salt okunur
`mmap` ile açılır. Eski büyük codec önce kurulup sonra boşaltılmaz. Ayrı başlangıç
izlemesi tam codec kurucularının çağrılmadığını doğruladı. ID atama dinamik değildir;
mevcut ID'ye ait kayıt ihtiyaç anında üretilir.

## Eşitlik ve güvenilirlik

- Dört test geçti. Bütün 345.127 kaydın değerleri ve **alan sırası**, arama
  eşleşmeleri/iterasyon sırası, yüzey byte'ları ve metadata eşit.
- 345.119 geçerli byte ID'sinin çözülmesi ve 256 byte değeri kayıpsız doğrulandı.
  Olmayan anahtarlar, Unicode, geçersiz ID, dönen kaydı değiştirme ve cache sınırı denetlendi.
- 2.084 eski regresyon metni ve 67.594 aday çağrısında tam sonuç, aday yapıları ve
  sıraları, tüm A3 puanları, A2 yönlendirmesi ve ID'ler P21 referansıyla birebir.
  `float.hex` ve tuple/list ayrımı korunur; tolerans sıfırdır.
- Workspace girişi, bozuk ayrı görüntünün reddi, map'in kapanması ve kapanmış
  örneğin tekrar kullanılamaması doğrulandı. Asıl görüntü değiştirilmedi.
- 166 kilitli P21 dosyası, P62 makbuzundaki 74 kayıt,
  P61'deki 95 kayıt ve önceki paketten 1830 kayıt korundu.

## Aynı koşullarda performans

Her kol üç ayrı süreçte; sıralar P62–P63–BPE, P63–BPE–P62, BPE–P62–P63.
Aynı 14 metin ve iki tekrar kullanıldı. Aşağıdaki değerler ortancadır. Tüm kollar
aynı yorumlayıcıda **doğrudan süreç içi API** ile ölçüldü; JSON IPC yoktur.
Yükleme süreleri runtime importlarını içerir; yorumlayıcı başlangıcını içermez.
Zamanlamada profiler, izleyici, zorunlu GC veya paralel ölçüm yoktur.
P62'nin önceki paket/IPC sayıları bu tabloya karıştırılmadı.

| Ölçüm | P62 çalışma motoru | P63 kompakt | Standart BPE |
|---|---:|---:|---:|
| Yükleme, saniye | 9.0496 | 4.8536 | 0.1065 |
| İlk 14 encode, saniye | 28.9028 | 28.8462 | 0.0101 |
| Tekrar 28 encode, saniye | 1.6494 | 1.6994 | 0.0126 |
| Tekrar 28 decode, saniye | 0.0028 | 0.0197 | 0.0022 |
| Yükleme sonrası RAM, MiB | 404.89 | 186.64 | 24.79 |
| İşlem sonrası RAM, MiB | 436.64 | 226.02 | 26.83 |
| Süreç tepe RAM, MiB | 436.64 | 226.02 | 41.85 |
| Son private commit, MiB | 426.99 | 209.21 | 18.06 |

P63/P62: yükleme -46.37%; ilk encode -0.20%;
tekrar encode +3.03%. Decode +593.20% değişti;
28 çağrıdaki ek süre **16.89 ms**.
Yüzeylerin tembel okunması decode maliyetini artırabilir; bu maliyet gizlenmedi.

Kabul ölçütleri ölçümden önce kaydedildi: tam eşitlik, son RSS'de en az %15 azalma,
ilk encode'da en çok %10, tekrarda %20, yüklemede %25 gerileme; 28 decode için
en fazla 100 ms ek maliyet. BPE'nin altına inmek kabul kotası yapılmadı.
`results_architecture_p63/summary.json` bütün ölçütlerin sonucunu içerir.

## Sınırlar ve kullanım

Dosyanın 20,6 MiB olması toplam RAM'in 20,6 MiB olduğu anlamına gelmez.
Sözcük sözlüğü, aday motoru, A2/A3 ve diğer cache'ler çalışmaya devam eder.
Mmap sayfaları kullanıldığında RAM'e girer. Görüntü dosyası boyutu ile önceki
codec Python nesne grafiği farklı ölçümlerdir; ikisi birbirinden çıkarılmadı.
Bu kısa iş yükü sınırsız akış için RAM tavanı, yeni doğruluk veya görev üstünlüğü
kanıtlamaz. Standart BPE P56'nın donmuş 26.930 tokenlık karşılaştırıcısıdır.

345.127 dış ID değişmediği için tüketici dil modelinin klasik embedding tablosu
bu deneyle küçülmez. Ortak bileşenlerden embedding üretimi ayrı model/eğitim işidir.
Kapalı TEST, yeni etiket veya eğitim kullanılmadı. Deney P62 paketini güncellemedi.

Python 3.11 ve mevcut proje bağımlılıklarıyla, proje kökünde:

```python
from optimized_p63 import load
with load() as tokenizer:
    text = "Çocuklar evlerimizden çıktılar."
    assert tokenizer.decode(tokenizer.encode(text)) == text
    print(tokenizer.info()["compact_storage"])
```

İki yeni `.py` dosyası, `models/codec-p63` ve aynı donmuş P21/P59/P60/P61
dosyaları gerekir. Özel codec tablo alanları artık salt okunur görünümdür;
metadata erişimi bağımsız bir dict döndürür. Kurulu genel API değişmedi.
Kompakt görüntü manifesti SHA-256: `34fb1fdda5dce1579a04f57962d71c59f8bcce301c13181320b0ce08ee3530db`.

Sonraki somut adım, bu kabul edilmiş deney yolunun ayrı paket adayına alınmasıdır
(kabul durumu yukarıdadır). Yeni A1 genişletmesi veya embedding değişimi bunun içine
katılmamalı; kalan belleği azaltma çalışması ayrıca ölçülmelidir.
