# P61 — Codec metinlerini yükleme sırasında ortaklaştırma

Önerilen yeni çalışma girişi **`optimized_p61_load.load()`**. Üç seri
koşunun medyanında süreç RAM'i **566,73 → 436,50 MiB**: **130,23 MiB,
%22,98 tasarruf**. Aynı iş yükünde tepe çalışma kümesi de bu oranda azaldı.
İlk işleme ve tekrar süreleri yaklaşık aynı; yükleme **7,95 → 9,06 saniye**.

345.127 kaydın bütün değerleri ve ID eşleşmeleri korundu. 2.084 metin,
67.594 aday isteğinde tam sonuç, adaylar/sıraları, bütün A3 puanları,
A2 kararları, ID'ler ve UTF-8 geri dönüşü sabit P21 ile birebir aynı.
Bu kazanım depolama/çalışma maliyetindedir; doğruluk veya görev F1 artışı değildir.

## Bellek nerede harcanıyordu?

P60 yüklendikten sonra nesne kimliğini bir kez sayan `sys.getsizeof`
gezinmesi yapıldı. Ortak nesneyi birkaç indekste görmek ayrı kopya
sayılmadı. Aşağıdaki artımsal atıf sıralamaya bağlıdır:

| Bileşen | Önceki gruplarla ortak nesneler tekrar sayılmadan |
|---|---:|
| Codec: kayıtlar, anahtar tablosu, yüzeyler, BPE | 318,56 MiB |
| Sözcük sözlüğü | 85,30 MiB |
| Diğer aday motoru tabloları/indeksleri | 25,85 MiB |
| A3 nesneleri/ağırlıkları | 4,02 MiB |
| A2 modeli ve sıklık verisi | 27,22 MiB |
| Boş aday cache'leri ve manifest saklaması | 0,008 MiB |
| Toplam izlenen Python nesnesi | 460,96 MiB |

Örneğin aday motoru tablolarından erişilen nesneler tek başına 94,43 MiB
görünüyor; yaklaşık 68,57 MiB'ı zaten sözlükle ortak. Bu kısmı tekrar
eklemek yanlış olurdu. Codec kayıtlarının alanlarında aynı metin değerinin
ayrı nesneleri yaklaşık **82,17 MiB** tutuyordu. Arama tablosu da kayıt
anahtarlarıyla eşit fakat ayrı metin nesneleri saklıyordu.

Bu nesne toplamı süreç RAM'i değildir. İlk tanı koşusunda grafik
gezinmesinden önce süreç çalışma kümesi 534,54 MiB idi. Modül/işlev
globalleri, bütün yerel ayırıcı alanları ve grafik denetleyicinin kendi
nesneleri bu toplamın kapsamı dışında. Aradaki fark tek bir bileşene
atanmadı. A3'ün modül düzeyindeki cache'leri yükleme sonrası veriyle
büyüyebilir; boş cache ölçümü uzun kullanım için RAM tavanı değildir.

## İki ayrı deneme ve karar

**İlk deneme — yüklemeden sonra ortaklaştırma.** `optimized_p61.py`,
kayıtlardaki ve arama tablosundaki eşit değişmez metinleri paylaştırdı.
Codec'in izlenen canlı boyutu yaklaşık **318,56 → 203,62 MiB** indi.
Ancak üç koşuda süreç RAM'i yalnız **20,77 MiB (%3,66)** azaldı; yükleme
%13,14, tepe çalışma kümesi %2,19 arttı. Önceden konulan en az %5 RAM
tasarrufu ölçütünü geçemedi. Sonuçlar saklandı; bu giriş seçilmedi.

Canlı nesnelerdeki azalışın süreç RAM'ine aynı ölçüde yansımaması,
ayırıcıda tutulan alan ve parçalanmayla uyumludur. Bu bir ölçümden yapılan
çıkarımdır; yalnız nesne boyutunu işletim sistemi tasarrufu gibi sunmadık.

**İkinci deneme — dosya okunurken ortaklaştırma.**
`optimized_p61_load.py`, aynı eşitlik paylaşımını codec JSON'u okunurken
ve arama anahtarı üretilirken uygular. Böylece büyük miktarda ayrı kopya
kalıcılaşmadan ortak değer kullanılır. Ölçüt değiştirilmeden, yeni
hipotez ve kaynak kaydıyla ayrı üç koşu yapıldı.

| İkinci deneme, üç koşunun medyanı | Yeni P60 kontrolü | Erken ortaklaştırma |
|---|---:|---:|
| Yükleme sonrası RAM | 534,80 MiB | 404,84 MiB |
| 14 metin + iki tekrar sonrası RAM | 566,73 MiB | 436,50 MiB |
| İş yükü boyunca tepe çalışma kümesi | 566,73 MiB | 436,50 MiB |
| Son özel ayrılmış bellek / private commit | 557,84 MiB | 426,75 MiB |
| Model yükleme | 7,9490 sn | 9,0593 sn |
| İlk 14 metin | 29,0571 sn | 29,1693 sn |
| Tekrar 28 çağrı | 1,6946 sn | 1,6913 sn |

| Koşu | P60 son RAM | Erken ortaklaştırma son RAM |
|---|---:|---:|
| 1 | 566,79 MiB | 436,50 MiB |
| 2 | 566,55 MiB | 436,60 MiB |
| 3 | 566,73 MiB | 436,22 MiB |

Erken ortaklaştırmanın codec grafiği yine yaklaşık 203,62 MiB. Farkı,
nesnelerin ne zaman üretildiği oluşturdu; bu kez süreç RAM'i de düştü.
Kabul kuralı iki denemede aynıydı: bütün eşitlik denetimleri geçsin;
son RAM medyanı en az %5 azalsın; ilk/tekrar süreleri %10'dan fazla,
yükleme %25'ten fazla kötüleşmesin. İkinci deneme geçti. Açılışın ek
bedeli **1,11 saniye (%13,97)**; ilk işleme farkı **+%0,39**.

Her kol/koşu yeni süreçte, gerçek kurulu motorla, seri çalıştırıldı.
Sıra P60–erken, erken–P60, P60–erken idi. Aynı 14 eski metin kullanıldı:
1, 2, 3, 4, 6, 7, 10, 11, 15, 19, 20, 24, 32, 41. Profiler, grafik
gezinmesi, tracemalloc ve karar izleme hız/RAM koşularında kapalıydı.
İki kola aynı noktalarda, süre ölçümünün dışında GC uygulandı; öncesi
ve sonrası sayaçlar ayrıca saklandı. Üst IPC süreci dahil değildir.
Bu küçük iş yükünden evrensel süre, p95/p99 veya toplam RAM sınırı çıkarılmaz.

## Nasıl korunuyor?

Özgün seçili sürüm ve 166 dosyanın doğrulaması korunur. Codec'in
kurucuları doğrulanmış kaynaklardan özel işlev kopyaları olarak yürütülür.
Bu kopyaların özel global alanında JSON okuyucusu ve anahtar işlevi
eşit `str` değerlerini paylaşır. Genel `json.loads`, özgün sınıflar ve
kaynak dosyalar yerinde değiştirilmez. Özgün kurucuların biçim, kaynak,
ID aralığı, BPE ve anahtar doğrulamaları çalışmaya devam eder.

Paylaşım tablosu kurulum sonunda bırakılır; süreç genelinde `intern`
tablosu yoktur. Yalnız değişmez metinler paylaşılır. Kayıtların `dict`,
kayıt/yüzey dizilerinin `list` ve arama tablosunun `dict` biçimi korunur;
değişebilir kayıtlar birbirine bağlanmaz. Veri silinmez, metadata tembel
yüklemeye taşınmaz, yeni ID veya normalizasyon üretilmez.

P59'un sınırlandırılmış cache'leri ve P60'ın aynı geçişleri daha ucuz
çağırması yeni girişte birlikte kullanılıyor. A1 kuralları/kapsamı,
arama sırası/bütçeleri, A3/A2, ham sınırlar ve BPE değişmedi.

## Doğrulama ve kapsam

- İlk yöntemde dört, erken yükleme yönteminde düzeltilmiş test
  koşusunda üç test geçti. Her iki yöntemde bütün **345.127 kayıt**,
  tüm arama anahtarı–ID eşleşmeleri ve sıraları, bütün yüzeyler ve
  geçerli ID aralığının byte geri dönüşü karşılaştırıldı.
- Büyük/küçük harf, farklı kesmeler, bileşikler, bağlam, Unicode,
  kod/URL, boş metin, sonuç nesnesi mutasyonu ve geçersiz ID'ler denetlendi.
  Genel JSON işlevinin ve özgün codec sınıfının değişmediği ayrıca doğrulandı.
- Erken yüklemenin ilk test koşusunda, denetleyici saklanan işlevi test
  örneği üzerinden okuyarak istemeden bağlı metoda çeviriyordu. Yalnız
  bu test referansı düzeltildi; motor kodu/hipotez/ölçüt değişmedi.
  İlk hata kaydı, düzeltme kaydı ve başarılı tekrar ayrı saklandı.
- Her iki yöntem de **84 P55 + 2.000 P56 = 2.084 metinde**, **67.594 aday
  isteğinde** P59'da taze P21 ile üretilmiş mühürlü referansla eşleşti.
  Tam sonuç, aday yapıları/sıraları, tüm A3 puanları ve A2 kararları
  `float.hex` ve tuple/list ayrımı korunarak karşılaştırıldı. Tolerans yok.
- Geniş regresyon dört parçada yürüdü; denetimli süreleri benchmark
  sonucu değildir. Bunlar önceden görülmüş regresyon metinleri;
  yeni bağımsız gold, eğitim veya kapalı TEST kullanımı yok.
- Yeni giriş çalışma alanından da yüklenip iki çağrıda saklı ID ve
  UTF-8 geri dönüşüyle doğrulandı. P21 ve P56–P60 kayıtları korundu.

## Kullanım ve sonraki adım

Mevcut projenin Python 3.11 ortamında:

```python
from optimized_p61_load import load

with load() as tokenizer:
    text = "Çocuklar evlerimizden çıktılar. https://example.com/a 😊"
    ids = tokenizer.encode(text)
    assert tokenizer.decode(ids) == text
    print(tokenizer.info()["runtime_contract_id"])
```

Sabit P59/P60 kaynakları ve P21 veri dosyaları gerekir. Farklı sürüm veya
özel motor alanlarını değiştirmek desteklenmez. Cache sınırları aynı:
4.096 kayıt; ham analiz için 16 MiB, tam aday için 32 MiB hesaplanan
saklama bütçesi. Bunlar bütün sürecin RAM sınırı değildir.

Çalışma sözleşmesi:
`c1fd4c5413fc415bfd267fc250b05234ce7531a37d59052c8eb0780e406a782e`.
Seçim kaydı: `results_architecture_p61/selection.json`.
İlk yöntemin `summary.json` kaydı haklı olarak `accepted_as_optin: false`;
seçilen yöntemin sonucu `early-loader/summary.json` altındadır.

`turktokenizer.load_selected`, P21 kilidi ve kurulu P54 beta paketi aynı.
Bu çalışma yeni dosyaları eski wheel/zip içine eklemedi. Sonraki somut
adım, ölçülmüş P59/P60/P61 çalışma yolunu ayrı bir paket adayına almak
ve temiz kurulumda doğrulamaktır. P58'deki tüketici faydası deneyleri ayrı
kalır; bu sonuç onları veya %90 morfolojik başarıyı kanıtlamaz.
