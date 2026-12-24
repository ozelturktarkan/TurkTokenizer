# P110 — P109 bellek tanısının düzeltilmiş tekrarı

23 Eylül 2026. Kullanıcının tek deney yetkisi kapsamında tamamlandı. Otomatik devam kapalı; yeni deney başlatılmadı.

## Sonuç

P108 Rust ikilisi değişmeden, üç ayrı süreçte model açılışından ilk 84 metnin sonuna kadar working set artışının **%83,87 / %84,07 / %83,92** bölümü P81 dosyalarının yerleşik eşleme sayfalarıyla açıklanıyor. Ön kayıtlı hata paylı karar üç süreçte de geçti.

Bu ölçüm yalnız Rust PID'sine aittir; dış Python sürücüsünün belleğini içermez. Python'u kaldırmanın kazancı ölçülmedi. Burada yeni bir bellek optimizasyonu uygulanmadı.

## Aşama medyanları (MiB)

| Aşama | Working set | Private commit | P81 dosyalarının resident sanal sayfaları |
|---|---:|---:|---:|
| Model açıldı | 10,945 | 7,613 | 0,059 |
| İlk 84 metin | 77,535 | 18,520 | 55,938 |
| 84 metin tekrar | 77,453 | 18,332 | 55,938 |
| Aday önbelleği temizlendi | 69,664 | 10,367 | 55,938 |
| 84 metin yeniden işlendi | 76,711 | 17,461 | 55,938 |

Private commit, resident working set ile aynı sayaç değildir. Bu sütunlar toplanmaz veya birbirinden çıkarılarak dosya payı bulunmaz. Her sütunun medyanı ayrı hesaplandı.

Tekrar84 aşamasındaki ayrık bölge türleri: MEM_PRIVATE resident 16,641 MiB; MEM_MAPPED resident 56,234 MiB; MEM_IMAGE resident 4,547 MiB. Toplam sayfa muhasebesi ile API working set sayacı arasında 32 KiB fark var. P81'in55,938 MiB'si mapped toplamının alt kümesidir. Shared=0 private working set ayrıca16,832 MiB; bölge türüyle paylaşım durumu karıştırılmadı.

Bu sayılar resident **sanal sayfa** hesabıdır; sistemdeki benzersiz fiziksel RAM/PSS ölçümü değildir. Adı çözülemeyen mapped bölüm224 KiB ve bütün aşamalarda sabit; P81 toplamına eklenmedi.

## En çok sayfa kullanan dosyalar

| Dosya | Tekrar84 resident MiB |
|---|---:|
| codec/lookup.bin | 11,840 |
| lex/name_readings.bin | 9,141 |
| lex/lexemes.bin | 8,293 |
| freq/words.bin | 6,133 |
| projection.bin | 5,176 |

`codec/surfaces.bin` iki görünümde toplam2,656 MiB: bir görünüm32 KiB, diğeri2,625 MiB. Üç süreçte de aynı. İki görünüm bulundu diye büyük fiziksel RAM tekrarı varsayımı desteklenmiyor; burası öncelikli büyük kazanç adayı değil.

Aday önbelleği temizlenince üç süreçte working set7,383 /7,434 /9,414 MiB azaldı; mapped dosya toplamı değişmedi. Mantıksal cache payload değeri4.137.293 bayttan sıfıra indi. Payload sınırı bütün allocator/process belleğinin sınırı değildir. Bu tek müdahale cache'in tüm canlı nesne maliyetini ölçmez; allocator sayfalarının bırakılması da etkileyebilir. Önbelleği sürekli temizlemek hız kazancı sayılmaz ve bu deneyde bir üretim ayarı olarak uygulanmadı.

## Doğrulama

- Önce P109, sentetik ölçer fikstüründe Windows venv launcher PID'si ile gerçek yorumlayıcı PID'sini aynı sanan assert nedeniyle başarısız oldu. Rust ölçümü başlamamıştı. Başarısız dosyalar ve olay korundu; kazanım sayılmadı.
- P110 aynı hipotez/eşik/ikiliyle tekrarlandı. Fikstür gerçek PID ve üst süreç PID'sini bildiriyor; gözlemci ilişkiyi kontrol edip tahsisin bulunduğu gerçek süreci ölçüyor. Rust PID ölçümü değiştirilmedi.
- Sentetik özel tahsis, aynı dosyanın iki görünümü ve dokunulmamış eşleme kontrolleri geçti.
- 18 gerçek snapshot güvenilirlik koşulunu geçti; tarama öncesi/sonrası working set farkı sıfır, en büyük muhasebe ve EX2 private working set farkı32 KiB.
- Fikstür dahil19 ham sayfa dosyasından region/type/view/file/model/Shared=0 toplamları tekrar hesaplandı.
- 9 panel geçişinde eski wire SHA-256 aynı; ayrı süreçte84 metin kayıpsız geri çözüldü. Ölçüm süreçlerinde decode çalıştırılıp ek sayfa yüklenmedi.
- Makbuzdaki66 deney dosyası,42 dış girdi ve tamamlanma olayının makbuz SHA-256 değeri ana asistan tarafından ayrıca doğrulandı.
- Muhalif18 gerçek snapshotı ham sayfa bayraklarından bağımsız yeniden toplayıp toplamları doğruladı;84% sonucu,32 KiB küçük görünüm ve224 KiB sabit bilinmeyen eşleme bulgularıyla uyuştu.

Bu, bağımsız insan incelemesi veya yeni morfolojik doğruluk değerlendirmesi değildir. BPE kolu çalıştırılmadı; genel BPE üstünlüğü/hız kazancı iddiası yok. Kapalı TEST açılmadı; P21 ve P107 araştırma temeli/P108 aday durumu korunuyor.

## Sonraki hipotez için yön

Ölçüm, büyük kaynak olarak sözlük dosyalarına erişimi işaret ediyor. `tables.rs` ikili aramada offset ve değişken uzunluklu anahtarı okuyor. `codec/lookup.bin`11,84 MiB ile tek dosya olarak en büyük paya sahip. Daha kompakt bir arama indeksiyle dokunulan sayfa sayısını azaltma fikri araştırılabilir; bu kod yolunun gereksiz erişim yaptığı veya böyle bir indeksin net hız/bellek kazandıracağı henüz kanıtlanmadı. İndeksin kendi belleği, başlatma maliyeti ve birebir ID/değer eşitliği hesaba katılmalı.

Muhalif'in son değerlendirmesi: “Tamam ortaklar, bu kez tahminin altını ölçümle doldurmuşsunuz. Ama dosyaların yerini bulduk diye belleği azaltmış sayılmayın!” Büyük resident alan verimsizlik kanıtı değildir; yeni indeks toplam RAM/disk ve süre hesabına dahil edilmeli. Eşleştirilmiş cache temizleme farklarının medyanı7,434 MiB; ayrı aşama medyanlarının farkıyla karıştırılmamalı. İki görüş de bu sınırlarla aynı sonraki dar hipotezi destekliyor.

Yeni deney için kullanıcı yönlendirmesi bekleniyor.

## Kayıtlar

- Deney: `V:\TurkTokenizer\Deneyler\P110-20260923`
- Ana sonuçlar: `summary.json`, `REPORT.md`, `results/run-0.json`–`run-2.json`
- Ham sayfalar: `raw/*.json.gz`
- Makbuz SHA-256: `a33837b55095fb9f45e2bacb51794049a8757a51cf2d16ec7bafb0fb6f32772c`
- Windows sayaç tanımları: https://learn.microsoft.com/en-us/windows/win32/api/psapi/ns-psapi-process_memory_counters_ex2
- Bölge türü/COW ayrımı: https://learn.microsoft.com/en-us/windows/win32/api/memoryapi/nf-memoryapi-virtualqueryex
- Sayfa paylaşım bayrakları: https://learn.microsoft.com/en-us/windows/win32/api/psapi/ns-psapi-psapi_working_set_ex_block
