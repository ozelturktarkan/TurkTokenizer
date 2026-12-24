# P21 — P67 kompakt paket ve uzun akış doğrulaması

P66 çalışma yolu ayrı **0.1.0b3** paket adayına alındı. Çevrimdışı temiz kurulum,
API, CLI, bütünlük ve tam regresyon geçti. Varsayılan giriş P21 referansıdır;
`load_selected(runtime="optimized")` P66'yı seçer. P54/P62 paketleri ve seçili
P21 modeli değişmedi. PyPI veya başka bir servise yayın yapılmadı.

## Teslim

- Arşiv: TurkTokenizer-P21-P67-Windows-Python311.zip (yerel kayıt)
- Boyut: **31.25 MiB** (32,770,962 bayt).
- SHA-256: `58d556d91ca3a3e33cf0e2472caedd5827702be42e55aafa57add81c632886f7`.
- Platform: **CPython 3.11 / Windows x64**, NumPy 1.26.4.
- Wheel etiketi `cp311-cp311-win_amd64`; derlenmiş modül nedeniyle saf Python wheel olarak işaretlenmedi.
- Kullanıcıda Cython veya derleyici gerekmez; Python 3.11 x64 ve `py` başlatıcısı gerekir.
- Ayrı klasöre çıkarıp `Kur.cmd`, ardından `Ornek.cmd` çalıştırın.

```python
from turktokenizer import load_selected

with load_selected(runtime="optimized") as tokenizer:
    text = "Çocuklar evlerimizden çıktılar. https://example.com/a 😊"
    ids = tokenizer.encode(text)
    assert tokenizer.decode(ids) == text
```

## Değişiklik ve güvence

P63–P66 kaynakları, kompakt görüntü, yüzey tablosu ve seçilen derlenmiş modül
aynen kopyalandı. Yükleyici ek dosya manifestini de sabit SHA-256 ile doğrular.
Eski sözlük API'sinin JSON yanıtı için tembel sözlük yalnız `codec.entries`
istendiğinde listeye çevrilir. Normal encode/decode bunu yapmaz. Bu açık tam
sözlük dışa aktarımı geçici bellek tüketir; sayı için `vocabulary_size` kullanılır.

Temiz doğrulama ortamı `V:\TurkTokenizer-P67-Dogrulama-20260911`. Kurulum arşivden, `--no-index` ile yapıldı.
API denetiminde çalışma sürecinin proje ağacına ve ağa erişimi engellendi.
15 sınır/bağlam metni, bütün 345.127 sözlük kaydı, 256 byte değeri, hatalı ID
reddi, çıktı kopyalarının bağımsızlığı, eşzamanlı çağrılar ve süreç kapanışı geçti.
CLI hem modül hem console girişinde denendi; BOM ve CRLF korundu. Manifest,
kilitli kaynak, ek Python dosyaları, görüntü, yüzey tablosu ve native binary
bozulmaları reddedildi; deneme kurulumundaki bütün dosyalar geri yüklendi.
Wheel RECORD kayıtları ve kurulu dosyalar arşivle birebir doğrulandı.
Kaynak wheel paketleyicisi de aynı 197 üyeyi üretti. İlk yeniden üretimde yalnız
RECORD satır sırası farklıydı; Windows dosya sıralamasıyla eşitlendi. İlk deneme
korundu; teslim edilen arşiv bu sırada değiştirilmedi.

## Kesintisiz akış

Aynı süreçte **2.084 metin × 3 tur = 6.252 çağrı** işlendi. Çıktılar saklanarak
biriktirilmedi. İlk turda **67.594 aday çağrısının bütün adayları, A3 puanları,
A2 kararları ve tam sonuçları** mühürlü P21 referansıyla birebirdir. İkinci ve
üçüncü turda tam sonuç özetleri, bütün ID'ler ve UTF-8 geri dönüşü de birebirdir.

| Panel | İlk tur metni |
|---|---:|
| code_url | 12 |
| technical | 12 |
| ordinary_tr | 12 |
| names_brands | 12 |
| chat | 12 |
| compounds | 12 |
| foreign_words | 12 |
| reviews | 2000 |

| Tur | Metin | Son RSS (MiB) | Son özel bellek (MiB) | Aday önbelleği toplam atımı |
|---|---:|---:|---:|---:|
| 1 | 2,084 | 467.33 | 435.93 | 21,968 |
| 2 | 2,084 | 474.97 | 442.19 | 47,675 |
| 3 | 2,084 | 476.30 | 444.18 | 73,382 |

Gözlenen tepe RSS **505.27 MiB**. Son tur özel bellek artışı **1.988 MiB**.
Son iki turun özel bellek farkı, önceden belirlenen 8 MiB gözlem sınırının altında kaldı.

Bu değerler kurulu çalışma motoruyla birlikte doğrulama betiğinin bellekte
tuttuğu girdi/referansları ve yardımcılarını kapsar; IPC üst süreci dahil değildir.
Önceki 14 metinlik yaklaşık 200 MiB ölçümüne doğrudan kıyaslanmaz. İlk turda
aday izleme, üç turda erişim denetimi vardı; süreler hız kıyaslaması değildir.
Bu sonlu akış sonucu her türlü girdide RAM tavanı veya sızıntısızlık kanıtı değildir.

Sağlayıcı önbellekleri bütün örneklemelerde kendi kayıt/bayt bütçelerinde kaldı;
son aday önbelleği 4,096 kayıt ve
8.03 MiB ücretlendirilen veri içeriyor.
Kompakt arama önbelleği sınırı da korundu. P21'den gelen modül düzeyindeki
önbellekler ayrıca izlendi; bu aşamada boyutları veya davranışları değiştirilmedi:

| Önbellek | Son kayıt sayısı | Kayıt sınırı |
|---|---:|---:|
| `context_evidence_p18.identity` | 55,233 | 150000 |
| `path_ranker_p21.descriptors` | 54,922 | 150000 |
| `path_ranker_p21.hash_feature` | 400,000 | 400000 |

### Denetim betiğinin kapanış kaydı

İlk betik bütün turları ve bütünlük kontrolünü bitirdikten sonra, başarıyla
kapatılmış görüntünün sıfırlanan `image.map` alanında `.closed` aradığı için
`AttributeError` verdi. Kaynak ve hata günlüğü korundu. Üç turun her denetimden
sonra diske yazılıp boşaltılmış 34 kontrol kaydı doğrulandı; 2.084 tam aday izi
yeniden mühürlü referansla karşılaştırıldı. Ayrı temiz süreçte mmap ve dosya
tutamakları kapatılmadan önce saklanarak kapanış, tekrar kapanış, kapalı çağrı
reddi ve kurulum bütünlüğü doğrulandı. Sürekli akış yeniden başlatılmadı; bellek
sayıları ilk akışın kayıtlarıdır. Kaybolan toplam süre/yükleme öncesi ölçümler
uydurulmadı, JSON'da `null` bırakıldı. Bu hata model veya paket kaynaklarını
değiştirmeyi gerektirmedi.

## Karar

P67, açıkça seçilen optimize çalışma biçimiyle kullanılabilir paket adayıdır.
Dilsel başarım değişmedi; bu veri daha önce kullanılmış geliştirme/regresyon
verisidir. Yeni bağımsız doğruluk sonucu, yüzde 90 kotası veya BPE'den düşük
RAM iddiası yoktur. P64–P66 hız sonuçları önceki raporda kalır; paketleme testi
onlara yeni bir hız yüzdesi eklemiyor.

Sonraki anlamlı iş, paketi gerçek uygulamaya bağlayarak uygulamanın metin
dağılımında süre/bellek gözlemidir. Belleği daha da azaltmak istenirse sonraki
ayrı deney ortak LRU önbelleklerinin bellek maliyetini ölçüp daha küçük bütçelerin
hız etkisini karşılaştırmalıdır. Bu kayıtlardan tek başına her önbelleğin RAM
payı çıkarılamaz. A1 genişletme, eşik ayarı ve yeni model eğitimi bu aşamanın
parçası değildir.

Makbuz: `results_architecture_p67/release-receipt.json`.
