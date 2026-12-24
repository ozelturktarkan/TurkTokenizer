# P111 — Daha az bellek, ölçülebilir açılış bedeli

23 Eylül 2026. Kullanıcının “devam edelim dostum” talimatıyla tek deney tamamlandı. Otomatik devam kapalı.

## Karar

**Bellek hipotezi desteklendi; sıcak hız kazancı gösterilmedi.** Yeni indeksin belleği dahil, üç eşleştirilmiş karşılaştırmanın tamamında toplam Rust çalışma kümesi ve lookup+indeks toplamı ön kayıtlı kazanç eşiğini geçti. Aday model açılışı altı karşılaştırmanın tamamında yavaşladı. P111 bütün alanlarda üstün veya BPE'yi geçmiş bir sürüm olarak kabul edilmedi.

P21 kararlı sürüm, P107 araştırma temeli korunuyor. P111 bellek tasarrufu sağlayan bir deney adayı olarak saklanıyor; varsayılan giriş değiştirilmedi.

## Ne değişti?

P108 üzerindeki yalnız codec anahtar→ID aramasına, önceden Rust ile üretilen salt okunur indeks eklendi. 342.815 anahtar,524.288 yuva,8bayt/yuva. Her yuvada32-bit fingerprint ve özgün dosyadaki32-bit kayıt offset'i var. Fingerprint eşitliği kimlik sayılmıyor: NUL dahil gerçek UTF8 anahtarı eski dosyadan doğrulanıyor, çakışmada arama sürüyor. Kaynak anahtarlar, değerler, bütün345.127 ID, adaylar, puanlar ve f32 işlemleri değişmedi.

İndeks4.194.368bayt (4MiB+64bayt). Üretim girişinde derlemeye sabitlenen SHA-256 ile doğrulanıyor; yükleme/doğrulama maliyeti ölçüme dahil. İndeksin çevrimdışı Rust üretimi0,115s, üreticinin peak working set'i56,36MiB; bunlar tokenizer'ın sürekli runtime tüketimi değil.

## Sonuçlar

| Ölçüm | Aynı koşudaki P108 referansı | P111 |
|---|---:|---:|
| 84metin tekrar sonrası native working set medyanı | 77,434MiB | 74,715MiB |
| Private commit medyanı | 18,313MiB | 18,102MiB |
| Eski lookup resident | 11,840MiB | 5,703MiB |
| Yeni indeks resident | 0 | 3,891MiB |
| Lookup+indeks resident toplamı | 11,840MiB | 9,594MiB |
| 84metin sıcak RPC süresi medyanı | 6,431775s | 6,433025s |
| Model init süresi medyanı | 0,667268s | 0,746573s |
| Süreç hazır+init+ilk84 medyanı | 8,048087s | 8,071847s |

Bellek için üç ayrı taze süreç/kol; hız için altı taze süreç/kol ve her süreçte ilk+üçtekrar. Sıra dengeli; bellek taramaları hız süreçlerinden ayrı. OS dosya önbelleği temizlenmedi. Native PID ölçümü dış Python sürücüsünü içermez. Working set resident sanal sayfa hesabıdır; benzersiz sistem fiziksel RAM/PSS ölçümü değildir. Private commit ayrı bir sayaçtır; sütunlar birbirinden çıkarılarak dosya payı hesaplanmadı.

Toplam RSS'nin ayrı medyanları arasında2,719MiB (%3,51) fark var. Eşleştirilmiş süreçlerde azalma2,820 /3,031 /2,410MiB. Lookup+indeks dosya toplamı üçünde de2,246MiB azaldı. Gözlenen muhasebe farkı/drift/sayfa payı düşüldükten sonra da1MiB eşiği geçildi. Özel tahsis/allocator farklarının tamamını indeksin sabit maliyetinden tasarruf diye etiketlemiyoruz.

Sıcak süre fast/baseline eşleştirilmiş oranları:0,996464 /1,036397 /1,021356 /1,005814 /0,954244 /0,988707. Geometrik ortalama1,000157; yerel eşleştirilmiş bootstrap%95 aralığı[0,978979;1,020250]. **Hız farkı belirsiz; hızlandı veya kesinlikle hiç yavaşlamaz denemez.** Altı süreçli bu aralık genel iş yükleri için bağımsız kanıt değildir.

Model init farkları:+79,12 /73,32 /80,73 /78,49 /81,84 /77,85ms. Altısında da yavaşlama; eşleştirilmiş medyan+78,805ms. Ek indeks açma/doğrulama yolunun toplam bedeli ölçüldü; tamamı yalnız SHA hesabına nedensel olarak atanmadı. Hazır+init+ilk84 toplamının aralığı[0,977032;1,007269] ve belirsiz olması, ayrı init bedelini ortadan kaldırmaz. Diskteki ek4MiB de korunur.

## Aynı panelde BPE

Yerel Rust BPE uygulaması aynı84metin ve seriRPC düzeninde0,048758s sıcak süre ve6,563MiB nativeWS medyanı verdi. P111 sıcak süresi bu karşılaştırmada yaklaşık132kat uzun. Bu kolun ID'leri donmuş standart tokenizer ile doğrulandı; önceki Python/Hugging Face hız ölçümüyle aynı benchmark olarak sunulmadı. Ortak Rust host/kinds/surface-header başlangıcı var; BPEkolunda morfoloji motoru açılmıyor.

TürkTokenizer15.940 fusedword/template konumu ve77.913wirebayt; BPE18.310flatID ve73.240u32bayt üretiyor. Çıktı konumu türleri aynı düz LLMvokabülü/embedding maliyeti değildir. Bu deney yeni F1, morfolojik doğruluk veya LLM hız değerlendirmesi değildir. BPE genel üstünlük hedefi gerçekleşmedi.

## Eşitlik ve bütünlük

- 342.815 anahtarın tamamı,127.641 bulunmayan anahtar,60.000 ek zorlayıcı sorgu ve36sentetik kontrol geçti.
- 13gerçek kayıt fingerprint çakışması,8negatif fingerprint çakışması, zorlanmışhash0/wraparound/dolu zincir/bozuk header-offset ve yanlış indeks üretim girişinden reddi kontrol edildi.
- 2.084metinde ID/wire/UTF8geri çözme/unfuse eşitliği;484tam audit ve ekcache/smoke kontrolleri geçti. Audit akış özeti P108 ile aynı.
- 24hız önbelleği istatistik karşılaştırması eşit. 37ham snapshot yeniden toplandı; tüm bellek snapshotları güvenilir, en büyük resident muhasebe farkı32KiB.
- Ana asistan193deney dosyası/36dış girdi ve tamamlanma olayının makbuzSHA'sını doğruladı. Muhalif193dosya ve37ham snapshotı bağımsız kontrol etti.
- Kapalı TEST açılmadı; eski makbuzlar ve kararlı P21 değişmedi.

## Muhalif ve sonraki tartışma

Muhalif: “Bellekten gerçekten kazandınız; ama hızlandı diye kurdele kesmeyin. Üstelik açılış faturası biraz kabarmış.” Sonuçları geçersiz kılan hata bulmadı; P111'in bellek adayı olarak korunmasını, hız veya her açıdan üstün temel olarak sunulmamasını destekledi.

Muhalif'in kritik itirazı kabul edildi: yalnız eski lookup11,84→5,70MiB azalışını başarı diye sunmak yanıltıcı olurdu; yeni indeksin3,89MiB resident payı eklendiğinde net dosya kazancı2,25MiB. Ayrıca init yaklaşık79ms pahalılaştı. Bu, her açıdan iyileşme değildir.

Ayrı tanı derlemesinde ilk84geçiş78.266lookup çağrısının78.260'ı başarılı, yalnız6'sı başarısız. Ortalama1,409yuva incelendi, en uzun gözlem71. Bu panel için negatif üyelik/Bloom filtresi önceliği desteklenmiyor; bütün aramaların tek adım olduğu da söylenmiyor.

**Sonuç sonrası, yeni deney çalıştırmadan mevcut zaman kayıtlarından okunan tanı:** Runtime faz1 (`cached_prepared`/`candidates`; aday edinimi, arama, cache/JSON işleri dahil) analiz duvar süresinin medyanda P108'de%87,89'unu, P111'de%89,32'sini kapsıyor. Bu saf CPU veya yalnız arama yüzdesi değildir. Faz2codec hazırlama+sıralama ve faz4çıktı süreleri daha küçük görünüyor; alt faz medyanları ayrı hesaplandığından uçtan uca kazanç gibi toplanamaz ve ön kayıtlı birincil hız sonucunu değiştirmez.

Bu faz gözlemleri altı sürece ait on sekiz sıcak tekrardan gelir; on sekiz bağımsız deney değildir. Sonraki tartışma adayı: büyük faz1'in içinde aday arama, sözlük/projection erişimi ve cache/JSON işlerinin paylarını ayıran tek tanı deneyi. Profil aracının ek yükü de ölçülmeli. P111 indeksini bütün tablolara yaymanın hız kazandıracağı şimdiden varsayılmıyor. Yeni deney için kullanıcı yönlendirmesi bekleniyor.

## Kayıt

Deney: `V:\TurkTokenizer\Deneyler\P111-20260923`. Asıl kayıtlar `summary.json`, `REPORT.md`, `results`, `raw` ve `release-receipt.json`.

MakbuzSHA-256: `d8230843c29c99d6ef1f5b7ea47b68f310ef74d7f0f8ecb235bf9c59614b5f67`.
