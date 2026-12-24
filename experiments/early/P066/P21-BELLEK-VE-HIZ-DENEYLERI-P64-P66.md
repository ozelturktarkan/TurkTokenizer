# P64–P66: P63 sonrası bellek ve hız deneyleri

Seçilen ayrı deney girişi: **`optimized_p66.load()`**. Kararlı P21 ve P62 paketi değişmedi.
Bu bir doğruluk artırma/eğitim deneyi değildir; mevcut çıktıyı daha az kaynakla üretme deneyidir.

## Sıralı sonuçlar

| Deney | Karşılaştırma | Sonuç | Ölçülen değişim |
|---|---|---|---|
| P64 düz yüzey tablosu | P63 | Kabul (dengeli doğrulama) | Decode %-73.89; RAM %+3.73 |
| P65 değişmez sözlük alanlarını paylaşma | P64 | Kabul | RAM %-15.23; yükleme %+8.32 |
| P66 derlenmiş geçiş işlevleri | P65 | Kabul | İlk encode %-10.19; RAM %-0.07 |

P64 doğrulaması dört dengeli taze süreç çifti; P65/P66 ayrı ayrı üçer taze süreç.
Her hız deneyi seri çalıştı. Regresyon ve derleme işleri zamanlama tamamlandıktan sonra çalıştı.
Aynı eski 14 metin, ilk geçiş ve iki tekrar kullanıldı. Her satır kendi deneyinin
eşzamanlı olmayan, aynı ölçüm betiğiyle alınmış bazına göredir. Farklı deneylerin
yüzdeleri tek bir doğrudan P63/P66 karşılaştırması gibi çarpılmadı.

## P64 tanısı

Yükleme sonrasında Python nesnelerine erişim üzerinden ölçülen büyüklükler:
sözlük yaklaşık 85,3 MiB; sözlükle paylaşılmayan ek aday tabloları 25,9 MiB;
A2 kapısı 27,2 MiB; A3 yaklaşık 4,0 MiB; kompakt codec Python nesneleri 0,6 MiB.
14 metin sonrasında aday cache'leri yaklaşık 8,7 MiB erişilebilir Python verisi tutuyordu.
Bunlar RSS dağılımını tam olarak açıklamaz: ortak nesneler bir kez sayılmıştır;
yerel tahsisler, mmap sayfaları, ayırıcı boşlukları ve fonksiyon içi LRU verileri hariçtir.
Nesne gezintisinden önce alınan süreç sayaçları ayrıca kaydedildi; tanı belleği
normal çalışma belleği diye raporlanmadı.

Üç metinlik P63 profilinde temel `_transition` 1.257.496 kez çağrıldı.
Profil süresi performans karşılaştırması değildir; müdahale hedefini seçmek içindir.

## P64: doğrudan yüzey tablosu

345.127 ID için 8 byte başlangıç/uzunluk kaydı; 2,63 MiB ek dosya.
Yüzey byte'ları P63 havuzunda kalır. Her yüklemede tüm konumlar P63 görüntüsüyle
doğrulanır. Decode birkaç dolaylı erişim yerine doğrudan byte aralığını okur.
Normal mmap dilimi ara `bytes` oluşturur; sıfır kopya iddiası yoktur.

28 decode: **20.56 → 5.35 ms**.
Son RSS: **226.59 → 235.03 MiB**.
Yükleme: **4.959 → 5.372 s**.
Ek RAM yalnız tablo dosyası değildir; bütün konumları doğrulamak ek mmap
sayfalarını da yerleşik hale getirir. Bu hız/bellek ödünleşimi gizlenmedi.

İlk üçlü zamanlama setinde P63'ün kendi ilk encode süreleri 29,92–39,34 s,
tekrar süreleri 1,78–2,71 s arasında değişti. İlk set genel hız eşiklerini
geçmedi (`results_architecture_p64/summary.json`, kabul False). Bu kontrol kolu
dalgalanması nedeniyle kodu, veriyi veya eşikleri değiştirmeden tek bir ek
dengeli doğrulama önceden tanımlandı. Dört çift sonunda tüm ölçütler geçti.
İlk dosyalar korunur; P64 için sonraki karar `confirmation/summary.json` kapsamındadır.

## P65: sözlük ortaklaştırma

Önce en büyük bileşendeki aynı `str` ve `frozenset` değerleri yükleme sırasında
paylaşıldı. Orijinal `Lexeme` sınıfı ve bütün alanları korunur. Sözlük/analiz
kurucularının doğrulanmış kopyaları özel isim alanlarında çalışır. Hiçbir kaynak
modül veya sınıf değiştirilmez; ortaklaştırma tabloları yükleme sonunda atılır.
Yeni Trie, yeni kök/ek, ID sıralaması veya float hassasiyeti değişimi yoktur.

Son RSS: **236.05 → 200.11 MiB**.
118.647 sözlük kaydı, bütün kök/seed indeksleri ve tekrar-analiz eşlemeleri birebir.

## P66: aynı geçişlerin derlenmesi

Donmuş sekiz geçiş işlevinin AST'sinden Cython 3.1.2 ile C uzantısı üretildi.
Yalnız özel işlev adları, global isim alanları ve sabit ebeveyn çağrıları
uyarlandı. Şartlar, sıralar, Python değer türleri ve aday bütçeleri korunur.
MSVC `/O2 /fp:precise`; yeni sayı türü, fast-math veya yeniden eğitim yoktur.
Üretilen kaynak, `.pyd`, kaynak bağımlılıkları ve manifest hash'leri kayıtlıdır.
Çalıştırma Cython kurulumu gerektirmez. Bu uzantı Windows x64 CPython 3.11 içindir.
Geçersiz iç geçiş kombinasyonlarında Cython'ın farklı hata metni ürettiği görüldü.
Bu salt okunur geçişlerde belirli istisnalar oluşursa özgün Python geçişi
aynı hata ayrıntısını üretir; normal sonuçlar derlenmiş yoldan gelir.
Önceki derleme denemeleri ve test kaydı korunmuştur. Ek workspace denetiminde
42,960 geçiş kombinasyonunun sonuçları ile hata türü ve metni eşleşti.

İlk 14 encode: **30.232 → 27.152 s**.
Tekrar 28 encode: **1.748 → 1.727 s**.
Son RSS: **200.21 → 200.07 MiB**.

## Değişmezlik, seçim ve sınırlar

Her üç aday 2.084 eski regresyon metninde 67.594 aday çağrısıyla test edildi:
tam sonuçlar, aday yapıları/sıraları, tüm A3 puanları (`float.hex`), A2 kararları,
ID'ler ve UTF-8 geri dönüşü P21 referansıyla birebir. Kapalı TEST açılmadı.
Bütün 345.119 geçerli byte ID'si, 256 byte, geçersiz ID hataları, iterator davranışı,
çıktı izolasyonu ve kapatma denetlendi. Son aday ayrıca doğrudan workspace'ten çalıştırıldı.

MPH bu tur uygulanmadı: değiştireceği indeks 8 MiB ve P63 profilinde lookup'ın
kümülatif maliyeti yaklaşık 0,05 / 36,49 saniye idi. Bu yüzden hız önceliği olmadı.
Bu, MPH'nin faydasız olduğunun kanıtı veya ölçülmüş bir MPH sonucu değildir.

Toplam bellek hâlâ standart BPE düzeyine inmedi. Önceki P63 deneyindeki BPE
26,83 MiB tarihsel karşılaştırmadır; bu seride BPE yeniden ölçülmedi.
Tüketici dil modelinin embedding tablosu ve 345.127 ID değişmedi.
Kısa iş yükü sınırsız akıştaki RAM tavanını veya yeni doğruluğu kanıtlamaz.

Proje kökünde, mevcut Python 3.11 bağımlılıklarıyla:

```python
from optimized_p66 import load
with load() as tokenizer:
    text = "Çocuklar evlerimizden çıktılar."
    assert tokenizer.decode(tokenizer.encode(text)) == text
```

Sonraki ürün adımı kabul edilen deney girişini ayrı paket adayına almak ve
uzun/çeşitli akışlarda kaynak kullanımını ayrıca ölçmektir. P21 dilsel kapsamını
artırma döngüsü yeniden açılmadı. Wheel/ZIP veya genel `load_selected` değiştirilmedi.
