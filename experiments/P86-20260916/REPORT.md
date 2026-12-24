# P86 — Aynı sonuçla daha hızlı Rust çözümleme

P86, P85 kök:ek paketini ve P82 morfolojik kararlarını koruyarak küçük dosya okumalarını salt okunur Windows bellek eşlemeyle değiştirdi. Ölçülen hız kazancı var; süreç RSS’si arttı. BPE karşısında toplam verimlilik üstünlüğü henüz gösterilmedi.

## 14 yorum: aynı anda yeniden ölçülen karşılaştırma

Her kol için üç yeni süreç; her süreçte bir ilk ve üç sıcak geçiş. Aşağıda dokuz sıcak örneğin ortancası; açılış için üç örneğin ortancası. Basit P85 birleşim modeli aynen tekrar kullanıldı. Önceki P85 raporunun tarihsel süreleri bu tabloya taşınmadı.

| Ölçüm | Eski P82/P85 yolu | P86 | Standart BPE |
|---|---:|---:|---:|
| Sıcak uçtan uca (ms) | 326,51 | 175,84 | 8,38 |
| Sıcak tokenizer/RPC (ms) | 315,16 | 164,35 | 2,37 |
| Yalnız sınıflandırıcı (ms) | 4,87 | 4,78 | 4,28 |
| Model/tokenizer açılışı + ilk 14 (sn) | 4,186 | 3,867 | 0,149 |
| Ana konum sayısı | 755 | 755 | 798 |

P86 sıcak uçtan uca **1,86 kat hızlı**, süre **%46,15 kısa**. Açılış + ilk kullanım kazancı yalnız **%7,61**. P86 sıcak toplamı hâlâ BPE süresinin **20,99 katı**.

Sıcak toplam süre aralıkları: eski motor 322,46–367,02 ms; P86 174,05–182,57 ms. Bunlar yerel tekrarlı ölçümler, istatistiksel hız güven aralığı değil.

BPE referansı mevcut Hugging Face tokenizer + aynı NumPy model altyapısıdır. Ek Rust BPE/JSONL kontrol kolunun sıcak toplamı 10,29 ms. Morfoloji kolları Rust alt süreç/JSONL kullanır; Python/NumPy her kolun araştırma sınıflandırıcısındadır. Ortak Python ve NumPy başlangıcı süre dışında. İşletim sistemi dosya önbelleği temizlenmedi; ilk geçiş soğuk disk anlamına gelmez.

## 84 metin: önbelleğe sığmayan akış

| Ölçüm | Eski yol | P86 | Hız oranı |
|---|---:|---:|---:|
| İlk geçiş (sn) | 58,249 | 52,286 | 1,11× |
| İkinci geçiş (sn) | 57,588 | 51,577 | 1,12× |

Her motorda üç ayrı süreç; bütün 84 metin sırası aynı. İkinci geçişte 3150 aday önbelleği isabeti ve 5276 kaçırma var. Bu nedenle 14 yorumun tamamen sıcak sonucunu geniş akışa genellemek doğru değil. Sayılar ve önbellek isabet/kaçırma dizileri iki motorda aynı.

## RAM maliyeti

| Yalnız Rust süreci | Eski yol | P86 |
|---|---:|---:|
| 14 yorum sıcak RSS / MiB | 14,51 | 40,68 |
| 14 yorum özel commit / MiB | 10,97 | 10,55 |
| 84 metin ikinci geçiş RSS / MiB | 21,90 | 78,19 |
| 84 metin özel commit / MiB | 18,27 | 17,76 |

RSS, süreç çalışma kümesinde RAM’de duran sayfaları içerir. Özel commit, sürece özel ayrılmış bellektir; toplam RAM değildir. Eşlenmiş dosya sayfalarını özel commit sayısına bakarak görünmez saymıyoruz. Daha geniş metinler ve denetim çıktıları daha fazla RAM kullanabilir; genel bir üst sınır iddiası yok. Eşleme birden fazla görünümde ortak sayfaları da sayabilir. Eski okuyucu da Windows dosya önbelleğini süreç RSS’si dışında kullanabilir. Bu ölçüm sistemin toplam fiziksel RAM farkını belirlemez.

14 yorumda araştırma Python/NumPy süreci + Rust RSS toplamı: eski 48,65 MiB, P86 74,66 MiB; HF BPE + NumPy tek süreci 40,66 MiB. Süreç toplamları ortak sayfaları iki kez sayabilir. Rust tokenizer tek başına Python çalıştırmıyor.

## Profil ne söyledi?

Donmuş motorun ilk 14 yorumunda aday aşaması yaklaşık 2,73 sn ile baskındı. Sıcak geçişte yaklaşık 109 ms adayların kodlanabilirliğini denetleme/hazırlama, 81 ms sıralama ve kanıt hesabı, 17 ms son geri çözüm kontrolü ölçüldü. Ayrıntılı zamanlayıcı yalnız teşhis kopyasında; son hız ölçümleri bu ek zamanlayıcıları içermiyor.

| Sıcak 14 yorum aşaması (ms) | Eski yol | P86 |
|---|---:|---:|
| Ham metin/sınır | 1,33 | 1,26 |
| Adayları alma | 22,14 | 21,94 |
| Kodlanabilirlik + sıralama | 197,61 | 114,90 |
| Kabul kapısı | 34,18 | 10,91 |
| Fiziksel kodlama | 23,31 | 3,29 |
| P85 paketini oluşturma | 8,56 | 2,14 |

Yalnız P82 dosya erişimini değiştiren ara kolun sıcak toplamı 182,28 ms. P84 yüzey okuyucusunu da eşlemekle 175,84 ms elde edildi. Bu, kazancın büyük bölümünün morfoloji tarafında olduğunu gösteriyor. Aşama sayaçları nesne bırakma, son decode ve RPC dahil bütün süreyi kapsamaz.

## Sonuçlar korundu mu?

- 2.084 metinde özgün fiziksel ID dizisi, P85 wire baytları, P84 bloklarına geri açma ve tam UTF-8 geri dönüş aynı.
- 84 panel + 400 değerlendirme yorumunda bütün aday/puan/karar denetim çıktısı eski motorla tam eşit.
- Önbellek kapalı/açık ve ilk/tekrar geçişlerde 48 tam smoke analizi ve 56 ek tam aday/puan denetimi geçti.
- 12.000 rastgele dosya okuma karşılaştırması; sayfa sınırı, EOF, boş/kayıp dosya, taşan seek, dosya yazma kilidi ve Send/Sync kontrolleri geçti.
- Altı donmuş P85 modelinin 400 yorumdaki bütün olasılıkları birebir yeniden üretildi; azami fark sıfır. Yeniden eğitim yok.
- Optimize P82 kopyasında 35 kaynak dosya byte düzeyinde aynı. Yalnız okuyucu, codec okuyucu türü ve lib dışa açımı değişti; f32 ağırlıklar aynı.

P85 basit birleşiminin eski üç tohum ortalaması macro-F1 %78,75; öğrenilen birleşim %77,08. BPE’nin tarihsel aynı geliştirme karşılaştırması %78,33 idi. Bu deney yeni kalite kazancı sağlamadı; önceki sonuçları korudu. Bunlar tekrar kullanılmış geliştirme verileri; bağımsız morfolojik doğruluk veya LLM ölçümü değil. Kapalı TEST kullanılmadı.

Ana konumlar da aynı: 84 metinde 15.940 / BPE 18.310; 400 yorumda 15.576 / BPE 16.957. Daha az ana konumun mevcut kazanımı korunuyor. P85 wire toplam baytları BPE u32 dizisinden daha büyük kalıyor; bütün ölçütlerde üstünlük yok.

## Karar

P86, dosya sayfalarını süreç adres alanına eşleyerek aynı kararı daha hızlı üreten çalışan bir deney. 10 MiB sınırı gözetilmedi. P21 kararlı seçim ve eski makbuzlar korundu; P86 otomatik genel sürüm yapılmadı.

Sonraki yararlı çalışma, aday ve puanları sabit tutarak ilk kullanımda aday üretimindeki tekrarları ve sıcak kullanımda her aday için yinelenen bağlam özelliklerini azaltmak. Profil bu yönü destekliyor; kazanç henüz ölçülmüş değil. Yeni kural veya aday genişletme gerekmiyor.

## Kayıtlar

`protocol.json`, `pre-validation-freeze.json`, `measurement-scripts-freeze.json`, `results/source-changes.diff`, `results/behavior-validation.json`, `results/classifier-reuse.json`, `results/benchmark-*.json`, `results/panel-*.json`, `summary.json`, `release-receipt.json`. Kullanım ve API belgeleri: [README.md](README.md).
