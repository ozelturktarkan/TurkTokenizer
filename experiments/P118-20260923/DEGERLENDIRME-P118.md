# P118 — Maliyetin yerini belirleme

Deney: `V:\TurkTokenizer\Deneyler\P118-20260923`.
Makbuz SHA256: `a9036c24028fd4c3e6085531f7497162a6ec414d9ca5ed812a53d85deeb4c0ce`.

## Sonuç ve sınırı

P118 bir tanı deneyidir. Üretim motoru için hız kazanımı sayılmaz. Aynı P117 motorunun araçsız ve örneklemeli sürümleri altı taze AB/BA çiftinde ölçüldü. İlk süre oranı 1,005409 (%95: 0,987989–1,019565), sıcak süre oranı 1,013827 (%95: 1,007665–1,020291). Önceden belirlenen iki üst sınır da 1,05'i aşmadı.

Seçilmiş kural uygulamalarının toplam süresinde, süreç başına sıcak geçişler birleştirildiğinde payların medyanı:

| Ölçülen bölüm | Pay |
|---|---:|
| Durum geçişi üretimi (TRANSITION) | %32,14 |
| Bağlam üretimi (CONTEXT) | %13,34 |
| Takip koşulu (NEXT_OK) | %4,78 |
| Ayrı aşamalara yazılmayan kalan süre | %26,52 |

TRANSITION altı süreçte de on ölçülen aşamanın en büyüğü. Bu, tüm programın %32'si veya maliyetin çoğunluğu demek değildir. Kalan süre yıkım, diğer iş ve ölçüm muhasebesi içerir. Küçük aşamaların saat yükü ayrıca sınırlanmış değildir; süreler tüm SEARCH ağacına eklenmedi.

## Doğrulama

2.084 ID/wire/UTF8/unfuse, 484 tam audit, 396 ham arama/bütçe ve önbellek kontrolleri geçti. Kural maskesi ve izinli liste oracle'ları, 48 suffix-oracle vakası, 48 örnekleyici vakası ve Rust birim testleri geçti. Kapalı TEST kullanılmadı.

Muhalif bağımsız olarak 153 deney dosyası ve 233 dış dosya hash'ini, olay/makbuz eşleşmesini, 28 örneklemenin seed/hash-xor/terminal/aşama denklemlerini, 8 tam profil ağacını, 24 cache/çıktı ve 4 çalışma sayacı eşitliğini doğruladı. Eşleştirilmiş 50.000 bootstrap sonucu da aynı çıktı.

## Yetkili sonraki adım

Kullanıcının son isteği maliyeti bulup kaliteyi koruyarak azaltmaktır. P119'da yalnız durum geçişlerindeki sabit özellik anahtarlarının gereksiz String kopyaları kaldırılacak. Yeni statik anahtarlar mevcut Cow yapısında ödünç tutulacak; değerler sahipli kalacak, mevcut anahtarın biçimi, ilk eşleşme, sıra ve yinelenen kayıtlar korunacak. Sonraki kopyalama ve yıkımlar da etkilenebileceğinden ana kanıt araçsız uçtan uca ilk/sıcak karşılaştırması olacak.

Muhalif bu dar müdahaleyi uygun buldu; TRANSITION payının tamamının kazanılacağını varsaymaya itiraz etti. MID ayrıştırma, erken prefix kontrolü veya başka optimizasyon bu adaya katılmayacak.

P21 kararlı varsayılan ve eski makbuzlar korunuyor. Genel BPE üstünlüğü doğrulanmadı. Otomatik döngü kapalı; P119 bu turdaki son kullanıcı talimatının sınırlı uygulamasıdır.
