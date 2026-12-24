# P68 — Özellik önbelleklerinin bellek ve hız deneyi

Seçilen ayrı deney kolu **P68 küçük**. Son RSS %24.92 azaldı; toplam encode süresi %+3.05 değişti. Önceden kaydedilmiş performans ölçütleri ve tam regresyon geçti.

Kararlı P21, A1, 345.127 ID, kök/ek temsili, sözlük, sınırlar, BPE ve A2/A3 model değerleri sabit. P66 çalışma kaynakları/derlenmiş motoru ve P67 paketi değişmedi. Aşağıda açıklanan üretilmiş C dosyası özgün kopyasına geri getirildi.

## Müdahale

P66'da modül düzeyinde paylaşılan `identity`, `descriptors` ve `hash_feature` önbellekleri P68'de her tokenizer örneğine ait. Özgün Python işlev gövdeleri özel isim alanlarıyla kullanılır. `Ranker.choose` içindeki tek `evidence` içe aktarımı eşdeğer özel işleve bağlanır; sınıflar ve modüller yerinde değiştirilmez. A2'ye ait özellik çağrıları da aynı özel kimlik önbelleğine bağlanır. `clear_caches()` ve `close()` bu kayıtları temizler.

| Kol | identity sınırı | descriptors sınırı | hash_feature sınırı |
|---|---:|---:|---:|
| P66 | 150.000 | 150.000 | 400.000 |
| P68 dengeli | 8.192 | 8.192 | 32.768 |
| P68 küçük | 2.048 | 2.048 | 0 |

Sıfır sınırı, aynı CRC32 işlevini her çağrıda hesaplar; hash türü veya değerleri değişmez. Sınırlar kayıt sayısıdır; toplam RAM ya da bayt tavanı değildir. Model ve A1 kimlikleri çalışma sözleşmesinde kayıtlıdır; eğitim/kalibrasyon yapılmadı.

## Ölçüm

Eski 14 P55 metni ve 2.000 eski yorumdan konuma göre eşit aralıkla seçilmiş 128 yorum: **142 metin × 3 geçiş**. Her kol üç taze süreçte çalıştı; sıra üç kollu döngüyle dengelendi. İşçiler seri çalıştı; tanı ve tam regresyon zamanlama bittikten sonra başladı. Hash tohumu 68, sayısal iş parçacığı sayısı 1. Test veya bağımsız değerlendirme verisi kullanılmadı.

| Kol | Son RSS MiB | Son özel bellek MiB | İlk encode s | Tekrar 2 geçiş s | Toplam encode s |
|---|---:|---:|---:|---:|---:|
| P66 referansı | 268.85 | 240.80 | 75.923 | 6.137 | 82.061 |
| P68 dengeli | 224.84 | 196.51 | 76.009 | 7.115 | 83.124 |
| P68 küçük | 201.85 | 172.91 | 77.956 | 6.769 | 84.561 |

Tabloda üç koşunun medyanı var. Süre ve RSS aralıkları:

- P66 referansı: toplam encode 79.791–86.232 s; son RSS 268.48–269.01 MiB.
- P68 dengeli: toplam encode 81.366–87.031 s; son RSS 224.64–224.95 MiB.
- P68 küçük: toplam encode 82.999–86.367 s; son RSS 201.73–202.46 MiB.

Seçim önceden sabitlendi: en az %10 son RSS düşüşü; toplam encode en fazla %10, ilk encode %15, tekrar encode %20 ve yükleme %20 artış. Uygun kollar arasında en düşük medyan son RSS seçildi. Sonuç görüldükten sonra eşik/bütçe değişmedi veya ek zamanlama turu eklenmedi. Bütün kolların ölçümleri JSON'da korunur.

## Önbellek tanısı

Aynı 142 metin ve üç geçişten sonra ayrı P66 sürecinde:

| Önbellek | Kayıt | Erişilebilir Python verisi MiB |
|---|---:|---:|
| `identity` | 8,373 | 7.07 |
| `descriptors` | 8,307 | 12.02 |
| `hash_feature` | 252,416 | 50.21 |

Bu sayılar CPython önbelleğinin anahtar, değer ve düğümlerinden erişilen Python nesneleridir. İşlev/modül/sınıf alanları dışarıda bırakıldı; önbellekler arası ortak nesneler tekrar sayılabilir. Toplanıp RSS dağılımı gibi yorumlanmaz. Süreç belleği nesne gezintisinden önce ölçüldü; asıl kazanç yukarıdaki taze süreç karşılaştırmasından gelir.

## Doğrulama

Seçilen kolda **2.084 metin / 67.594 aday çağrısı**: bütün aday yapıları/sırası, A3 puanları (`float.hex`), kararlar, tam sonuçlar, ID'ler ve UTF-8 geri dönüşü mühürlü P21 referansıyla birebir. Dört ayrı bölüm kullanıldı; bu bölüm sonuçları tek süreçte 2.084 metinlik bellek ölçümü değildir.

12 sınır/bağlam metninde özgün yol, ikişer kayıtlı yol ve sıfır önbellekli yol tam aday/puan/sonuç düzeyinde karşılaştırıldı. Önbellek atımı, açık temizleme, iki örneğin birbirinden bağımsızlığı, eşzamanlı çağrıların sıralanması, çıktı kopyalarının bağımsızlığı, mmap kapanışı, tekrar kapatma ve kapalı çağrı reddi geçti. Ölçüm öncesinde ve sonrasında eski kaynak/paket makbuzlarından 273 dosyanın özeti doğrulandı.

Ön kontrolde yalnız `models/native-p66/_p66_transitions.c` eski makbuzdan farklıydı; C yardımcı kodundan 673 satırlık bölüm eksikti. Farklı kopya P68 altında `preexisting-generated-c-mismatch.c` olarak özet doğrulamasıyla saklandı. P67 kurulumundaki özgün, makbuzla eşleşen C dosyası geri kondu. Değişikliğin nedeni bilinmiyor. Kaynak `.pyx`, kullanılan `.pyd`, manifest, P21 kilidi ve P67 paketi eşleşiyordu; derleme yapılmadı. Kurtarma makbuzu `generated-c-recovery.json` içinde; eski makbuzlar yeniden üretilmedi.

## Kullanım ve sınırlar

```python
from optimized_p68 import load, FeatureCacheLimits

with load(feature_limits=FeatureCacheLimits(
    identity=2048, descriptors=2048, hash_feature=0
)) as tokenizer:
    text = "Çocuklar evlerimizden çıktılar."
    assert tokenizer.decode(tokenizer.encode(text)) == text
```

Bu giriş çalışma alanındaki Python 3.11 / Windows x64 ve NumPy 1.26.4 bağımlılık düzenini kullanır. P68 wheel/ZIP'e alınmadı. Parametresiz P68 girişinin bütçesi `balanced` koludur; yukarıdaki açık parametreler seçilen kolu belirtir.

RAM ölçümü çalışan motor, aynı girdiler ve ölçüm yardımcısı içindir; IPC üst süreci veya tüketici dil modelinin embedding tablosu dahil değildir. P67'nin 2.084 metinlik üç tur RSS rakamlarıyla doğrudan kıyaslanmaz. Bu sonlu iş yükü sonucu genel RAM tavanı, bellek sızıntısı yokluğu veya BPE altı bellek iddiası değildir. Birden fazla P68 örneği kendi önbelleğini tutar; çok örnekli toplam bellek için yeni performans sonucu yoktur. Dilsel doğruluk değişikliği veya yeni bağımsız doğruluk iddiası yok.

Eski P67 sanal ortam başlatıcısı artık bulunmayan bir Python yoluna bağlıydı. Ölçüm mevcut `C:/Program Files/Python311/python.exe` (3.11.9) ile yapıldı. Yardımcı P67 site-packages yolunu da ekler; fakat motor kurucusu `.deps-s06` yolunu öne aldığı için gerçek NumPy 1.26.4 kaynağı `C:/TurkTokenizer\.deps-s06\numpy\__init__.py` oldu. Bu sıra tüm kollarda aynıdır. `runtime-environment.json` gerçek import kaydıdır; ilk `environment-note.json` içindeki P67'den okuma varsayımını düzeltir. Eski ortam değiştirilmedi. İlk kurucu kontrolünde tarihsel model dizini varsayımı düzeltildi; kimlikler yüklenmiş motorun gerçek model yollarından okunur. Kurucu düzeltmesi zamanlama protokolü sabitlenmeden önce yapıldı. Raporun ortam açıklaması ayrı `closeout_final.py` ile düzeltildi; önceden kayıtlı hesaplama/seçim kuralları ve `closeout.py` korundu.

Sonraki adım bu açık bütçenin P67 benzeri uzun tek-süreç akışta ölçülmesi ve gerekiyorsa ayrı paket adayıdır. P67'yi yeniden üretme; P68'i henüz P67 paketinde varmış gibi sunma.

Makbuz: `results_architecture_p68/release-receipt.json`.
