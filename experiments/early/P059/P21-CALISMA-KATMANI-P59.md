# P59 — P21 çıktısını koruyan çalışma katmanı

P58'de önerilen manifest tekrarını azaltma ve tam aday önbelleği ayrı kollarda uygulandı. Bu çalışma dil kurallarını, aday kapsamını, A3/A2 modellerini, eşikleri veya 345.127 ID'yi değiştirmiyor. Seçili P21/P54 paket yerinde korunuyor; yeni katman açıkça çağrılan bir deney bileşenidir.

## Ölçülen süre ve bellek

Her koşu yeni süreç ve yeni motor örneğiyle başladı. Aynı 14 metinde ilk geçiş, sonra iki tekrar; üç koşu, sırayla değişen kollar. Profiler ve ayrıntılı denetim kapalı; ölçüm sırasında başka deney işçisi yok. İlk geçiş 14, tekrar toplamı 28 çağrıdır. Tabloda üç koşunun medyanı kullanılıyor; en iyi koşu seçilmedi.

| Kol | İlk geçiş / 14 metin | Tekrar / 28 çağrı | İlk hız oranı | Tekrar hız oranı | İşlem sonrası bellek |
|---|---:|---:|---:|---:|---:|
| P21 referans | 52.342 sn | 3.295 sn | 1.00× | 1.00× | 568.1 MiB |
| Yalnız manifest | 35.424 sn | 3.333 sn | 1.48× | 0.99× | 591.1 MiB |
| Yalnız aday önbelleği | 52.997 sn | 1.770 sn | 0.99× | 1.86× | 568.3 MiB |
| İkisi birlikte | 34.250 sn | 1.976 sn | 1.53× | 1.67× | 566.7 MiB |

Hız oranları bu P59 referansına göre. Kurulmuş paketin gerçek motoru bütün kollarda aynı Python yorumlayıcısında kullanıldı; dış API'nin IPC üst süreci ölçümde yok. RAM yalnız gerçek motor sürecinin çalışma kümesidir; P56'nın bütün süreç ağacı sayımıyla doğrudan eşitlenmez. P59 bütünüyle aynı kapsamda karşılaştırılan uygulama kollarıdır.

Üç ilk-geçiş ve iki tekrarlı geçiş toplamları (sn):

| Kol | İlk geçiş: koşu 0 / 1 / 2 | İki tekrar toplamı: koşu 0 / 1 / 2 |
|---|---|---|
| P21 referans | 52.183 / 53.437 / 52.342 | 3.369 / 3.295 / 3.288 |
| Yalnız manifest | 35.602 / 35.424 / 34.645 | 3.333 / 4.312 / 3.254 |
| Yalnız aday önbelleği | 52.075 / 52.997 / 53.685 | 1.770 / 1.770 / 1.788 |
| İkisi birlikte | 34.250 / 34.563 / 33.975 | 1.899 / 2.057 / 1.976 |

Yükleme süreleri, süreç tepe belleği, çağrı p50/p95 değerleri ve her metnin ham süreleri `results_architecture_p59/summary.json` / `benchmark/` altında. p50/p95 yalnız bu 14 metnin tekrarlarından gelir; genel üretim dağılımı veya bağımsız başarım ölçümü değildir. Üç koşuyla bir istatistiksel üstünlük iddiası kurulmadı.

P58'deki yaklaşık 1,20 kat manifest tavanı üç farklı metnin profiler açık tanısındaki paydan türetilmişti. Buradaki 14 metin ve profiler kapalı yürütmede aynı pay varsayılamaz; gerçek öncesi/sonrası sonuç yukarıdaki P59 ölçümüdür.

## Tam olarak ne değişti?

Manifest kolu, motor yüklenip kaynak/model kilitleri doğrulandıktan sonra sabit manifest sonucunu örnek içinde saklıyor. Her yeni sözcükte aynı kaynak özetleri yeniden hesaplanmıyor. Orijinal doğrulama yüklemede kalıyor; bütünlük kontrolü deney sonunda tekrar çalıştı. Arama bütçesi sonradan değiştirilirse yeni katman duruyor. İç model/sözlük nesnelerinin dışarıdan değiştirilmesi desteklenmiyor.

Aday kolu ham sözcüğün bütün doğrulanmış fiziksel/işlevsel adaylarını saklıyor. Büyük harf ve kesme işareti anahtarda korunuyor. Son seçimi veya A3 puanını saklamıyor: her sözcük oluşumunda gerçek bağlamla aynı A3 ve A2 yeniden çalışıyor. Eski ham analiz önbelleği de bu kolda sınırlı hale getirildi; dolayısıyla bu kol yalnız bir sözlük ekleme değil, tam aday yeniden kullanımı ile bellek sınırının birlikte uygulandığı bir çalışma politikasıdır.

Her önbellekte en çok 4.096 kayıt; ham analiz için 16 MiB, tam aday için 32 MiB hesaplanan saklama bütçesi var. Büyük tek kayıt saklanmadan normal çözümleme sonucu döndürülür. LRU dolduğunda eski kayıt çıkar, gerektiğinde aynı kurallarla yeniden hesaplanır. Bu değerler görülen değerlendirme puanına göre ayarlanmadı.

Saklanan kayıtlar yalnız güvenilir motorun ürettiği bellek içi pickle baytlarıdır; dışarıdan pickle dosyası okunmaz. Her okuma yeni nesneler oluşturur; çağıranın değiştirdiği bir sonuç sonraki isteği zehirlemez. Tuple/list yapısı ve kayan nokta değerleri korunur. Bütçe kayıt baytlarını ve muhafazakâr giriş payını kapsar; geçici açma/kopyalama belleğinin veya bütün sürecin RAM sınırı değildir. Orijinal A3 özellik önbellekleri korunur.

Birleşik kol, yalnız ilk ayrı koşularda manifest ilk geçişte ve aday önbelleği tekrar geçişinde referansı geçtiği için ölçüme alındı. Bu koşul `combination-decision.json` içinde kayıtlı; tek başına istatistiksel kanıt veya üretim seçimi değildir.

## Davranış ve regresyon doğrulaması

Önce 8 test geçti: boyut/kayıt sınırı, LRU ve büyük kayıt, dönen nesne mutasyonu, yazım/kesme farkı, eksik arama bilgisinin korunması, sabit manifest, değişen arama bütçesinin reddi, gerçek bağlam/boşaltma/yeniden yükleme.

Ek olarak, aşağıdaki çalışma alanı girişinin kurulu payload testinden bağımsız olarak yüklendiği ve aynı saklı ID'leri iki çağrıda ürettiği doğrulandı (`workspace-smoke.json`).

“Bu yazar…” ve “…mektup yazar.” için bağlamsal puan izleri farklı kalıyor. Aynı yüzeyin cache'e girmesi bağlamsal seçimi sabitlemiyor. Gerçek testlerde küçük 8 kayıt / 8 KiB bütçeyle çıkarma ve yeniden hesaplama da denetlendi.

84 P55 metni ve 2.000 eski P56 yorumu, artık geliştirme/regresyon girdisidir. Referans taze ve değişmeyen P21 ile yeniden hesaplandı. Saklı P56 ID'lerine eşitlik ve UTF-8 geri dönüşü her kolda kontrol edildi. Ayrıca yeni referansla tüm aday yapıları/sırası, bütün A3 aday puanları, karar içerikleri ve A2/emisyon sonucu karşılaştırıldı. Float değerleri hex gösterimiyle bit düzeyinde ve tuple/list ayrımı korunarak özetlendi; sayısal tolerans kullanılmadı.

- Yalnız manifest: 84 metin, 8426 morfoloji aday isteği; tam eşitlik.
- Yalnız aday önbelleği: 84 metin, 8426 morfoloji aday isteği; tam eşitlik.
- İkisi birlikte: 2084 metin, 67594 morfoloji aday isteği; tam eşitlik.

Regresyon işlerindeki paralel süreler hız karşılaştırmasına katılmadı. Hiçbir yeni morfoloji doğruluk yüzdesi veya görev F1 artışı iddia edilmiyor. Eski kapalı TEST açılmadı.

Uzun çalışma için birleşik kolun bir bölümünde 521 metin sonrasında sabit 64 metin üç kez daha işlendi. Önbellek boyutları, çıkarılan kayıtlar ve RAM ayrı kaydedildi. Bu bir sınırlı çalışma kümesi kontrolüdür; sınırsız farklı metinde sabit toplam RAM garantisi değildir. Ham örnekler `summary.json` içindeki `repeated_cache_samples` alanında.

Bu kontrolün üç geçişinde, denetim açıkken çalışma kümesi 730.21 / 730.48 / 730.49 MiB idi. Son durumda tam aday cache'i 4096 kayıt / 8.69 MiB; ham analiz cache'i 2163 kayıt / 15.99 MiB. Saklanan cache sınırları korundu; bu sayılar bütün motorun RAM sınırı değildir.

## Kullanım ve devam

Çalışma alanı ve mevcut bağımlılıklarla açık deney girişi:

```python
from optimized_p59 import load

with load() as tokenizer:
    text = "Çocuklar evlerimizden çıktılar. https://example.com/a 😊"
    ids = tokenizer.encode(text)
    assert tokenizer.decode(ids) == text
    print(tokenizer.info())
```

`load(reuse_manifest=True, cache_candidates=False)` ve `load(reuse_manifest=False, cache_candidates=True)` ayrı kolları açar. `CacheLimits` yükleme sırasında bütçeleri belirler. `clear_caches()` yalnız ham/tam aday önbelleklerini temizler; yeni yorumlayıcı açılmış gibi bir soğuk başlangıç iddiası taşımaz.

Kilitli P21 dosyaları, seçili sürüm, eski paket ve P56/P57/P58 kayıtları değişmedi. Bu yeni dosya eski beta wheel içine sessizce eklenmedi. Sonraki çalışma, elde edilen kazanç ve sınırlar ışığında paket entegrasyonu veya yeni sözcüklerin kalan arama maliyeti olabilir; A1 aday kapsamını yeniden genişletme ve %90 kabul kotası yok.
