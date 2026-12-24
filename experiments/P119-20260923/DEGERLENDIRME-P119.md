# P119 — Kaliteyi koruyarak gereksiz anahtar kopyalarını kaldırma

**Sonuç: ilk geçiş süresi %4,30, tekrar süresi %4,32 azaldı. Önceden belirlenen iki kabul koşulu birlikte geçti.** Bu, aynı gelişim panelinde ölçülen yerel bir hız kazanımıdır.

Deney: `V:\TurkTokenizer\Deneyler\P119-20260923`.
Makbuz SHA256: `38baa7b4893a20bc797d2fe952edf6df737d2c958705521b5b7754ced2092447`.

## Maliyet nerede, ne değişti?

P118'de örneklenen kural uygulamalarının en büyük ayrı aşaması durum geçişi üretimiydi: medyan %32,14. Bu oran tüm programın süresine ait değildir; aynı örneklemde ayrı aşamalara yazılmayan süre de %26,52 idi.

P119, bu bölümdeki `Number`, `Person`, `Mood` gibi sabit özellik adlarının yeniden String olarak kopyalanmasını kaldırır. Yeni alan adları mevcut `Cow` yapısıyla sabit metni paylaşır. Değerler sahipli kalır. Var olan anahtarın sahipliği, ilk eşleşmenin güncellenmesi, yinelenen kayıtlar ve sıra korunur. Yeni sözlük veya cevap önbelleği eklenmez.

84 metnin bir sıcak geçişinde **1.148.595 doğrudan anahtar kopyalama işlemi** kaynak düzeyinde kaldırıldı. Sonraki nesne kopyalarının tasarrufu bu sayıya dahil değildir. Bu bir fiziksel malloc ölçümü veya RAM tasarrufu sayısı değildir.

## Aynı koşullarda sonuç

Altı taze süreç çifti, dönüşümlü AB/BA sırası; aynı 84 metin ilk geçiş ve üç tekrar. Önbellek iki kolda da 4 MiB / 1.024 kayıt. Ana süre ölçümlerinde profil, örnekleme, tanı sayaçları ve oracle kontrolleri kapalı. BPE aynı sürücüde üç taze süreçte ölçüldü.

| Ölçüm | Sürede azalma | %95 güven aralığı |
|---|---:|---:|
| İlk 84 metin | %4,30 | %1,99–6,32 |
| Tekrar geçişi | %4,32 | %2,95–5,56 |
| Süreç açılışı + kurulum + ilk geçiş | %3,74 | %1,77–5,54 |

Oranlar süreç çiftlerinden geometrik ortalamayla hesaplandı; 50.000 eşleştirilmiş bootstrap, seed 1192026. Hiçbir çift atılmadı. İlk geçişte bir çiftte küçük yavaşlama vardı ve hesapta korundu.

Aşağıdakiler ham süreç medyanlarıdır; medyanların oranı yukarıdaki eşleştirilmiş tahminle aynı hesap değildir:

| Kol | İlk geçiş | Tekrar | Son Rust çalışma kümesi | Son özel ayrılmış bellek |
|---|---:|---:|---:|---:|
| Önceki motor, yeniden ölçülen referans | 6,756 sn | 6,272 sn | 75,635 MiB | 18,986 MiB |
| P119 | 6,463 sn | 5,915 sn | 76,008 MiB | 19,225 MiB |
| BPE | 0,04877 sn | 0,04757 sn | 7,223 MiB | 4,430 MiB |

**RAM tasarrufu gösterilmedi.** Süreç çiftlerindeki son farkların medyanı çalışma kümesinde +0,316 MiB, özel ayrılmış bellekte +0,00586 MiB (6 KiB). Sütun medyanlarının farkı ile çift farklarının medyanı farklı istatistiklerdir. Mantıksal kopya baytlarını süreç belleğinden düşmek doğru olmaz. Python dış ölçüm sürücüsüdür; bellek yalnız Rust PID'sinden alınmıştır.

## Kalite ve iş miktarı

- 2.084 metinde fiziksel token ID'leri, paket baytları, UTF-8 geri dönüşü ve temsil açılımı birebir aynı.
- 484 tam audit, 396 ham arama/bütçe vakası, önbellek kenarları ve 48 suffix-oracle vakası geçti.
- Gerçek metinlerde 7.000.015 alan yazımı/başlangıcı eski yöntemle karşılaştırıldı; hepsi aynı.
- 24 ana geçişte önbellek/çıktı eşitliği, dört ayrı tanı geçişinde bütün eski çalışma sayaçları aynı. Daha az aday tarayarak kazanım üretilmedi.
- Birim testleri sahipli/ödünç anahtarları, yinelenen anahtarda ilk eşleşmeyi, bütün değer türlerini, Unicode'u, bayt serileştirmesini, eşitlik/hash ve iki yönlü `clone_from` davranışını kapsıyor.

Kaynak kapsamı üç dosyada dört geri alınabilir değişiklik ve bir yeni helper dosyasıdır; diğer 44 Rust dosyası P118 ile aynı. Adaylar, kurallar, sıralama, bütçe, skorlar, ID'ler, f32 ağırlıklar ve temsil korunuyor. Kapalı TEST kullanılmadı; yeni bağımsız morfoloji veya F1 başarısı iddiası yok.

## Karar ve devam sınırı

P119 yerel hız adayı olarak kabul edilebilir. P21 kararlı varsayılanı ve eski makbuzlar korunur. Bu panelde BPE tekrar süresinde yaklaşık 124 kat hızlıdır; genel BPE üstünlüğü hedefi gerçekleşmedi. TürkTokenizer'in birleşik konumları ve BPE'nin düz ID'leri eşit LLM işi sayılmaz.

Muhalif'in ön inceleme itirazı korundu: geçişlerin %32 payı olması, anahtar kopyalarının tamamını açıkladığı veya %32 hız kazanılacağı anlamına gelmez. Bu yüzden karar araçsız uçtan uca ölçüme dayanır.

Muhalif'in son bağımsız denetimi de geçti: 149 deney ve 285 dış dosyanın hash'leri, dondurma/olay makbuzu, ham çiftlerden bootstrap hesapları, 48 TürkTokenizer ve 12 BPE geçiş çıktısı, 24 önbellek/filtre eşitliği, dört çalışma sayacı karşılaştırması, sekiz profil ağacı ve alan yazımı oracle denklemleri doğrulandı. Kritik hata bulunmadı; P119 yerel hız adayı olarak kabul edildi. Özel ayrılmış belleğin +6 KiB eşleştirilmiş medyanı her sürecin aynı bellek kullandığı anlamına gelmez; çift farkları yaklaşık −0,207 ile +1,465 MiB arasında değişti.

Kullanıcının bu turdaki maliyeti bulup kaliteyi koruyarak azaltma isteği için P118 tanısı ve P119 optimizasyonu tamamlandı. Otomatik döngü kapalı; P120 başlatılmadı.
