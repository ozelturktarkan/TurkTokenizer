# P81 — Python gerektirmeyen tam Rust çalışma zamanı

## Sonuç

Metin -> sınırlar -> adaylar/projeksiyon -> A3 sıralama -> A2 kabulü -> morfoloji/BPE ID'leri -> geri çözümleme akışı tek Rust sürecine taşındı. P78/P21 davranışı referans alındı. Python yorumlayıcısı, Python DLL'si, PyO3 veya Python alt süreci yok. 345.127 ID, kurallar, modeller ve ham f32 ağırlıkları korundu.

Bağımsız paket: Kullanım belgesi (yerel kayıt). Kaynak/API: [runtime.rs](src/runtime.rs), [lib.rs](src/lib.rs). Kullanıcı yeni exe'yi veya Rust kütüphanesini çalıştırır; eski Python load_selected hâlâ eski kararlı giriştir.

## Aynı 14 metinle kaynak kullanımı

| Ölçüm | P78 hibrit, P80 ölçümü | P81 Rust, 8 MiB önbellek | P81 Rust, 2 MiB önbellek |
|---|---:|---:|---:|
| İlk 14 metin sonrası tüm uygulama RSS | 190,00 MiB | 17,71 MiB | 13,84 MiB |
| İlk 14 metni kodlama | 66,25 sn | 16,63 sn | 16,97 sn |
| Aynı metinlerin iki sıcak turu, toplam 28 kodlama | 10,15 sn | 3,19 sn | 33,63 sn |
| Model açılışı | 6,97 sn | 0,74 sn | 0,73 sn |
| Uygulama süreç sayısı | 3 | 1 | 1 |

Her sütunda üç ayrı sürecin ortancası. İki Rust profilinin altı koşusu sıralı ve karışık düzende yürütüldü. Ölçüm çalışma kümesi (RSS) anlık görüntüsüdür; tepe bellek değildir. Eski P78 sütunu makbuzlu P80 çalışmasından gelir; aynı oturumda yeniden çalıştırılmadı. Donanım/işletim sistemi koşulları nedeniyle bu oranlar yaklaşık yerel karşılaştırmalardır.

Varsayılan Rust uygulaması bu ölçümde RSS'yi yaklaşık **%90,7 azalttı**, ilk kodlamayı **3,98 kat**, sıcak kodlamayı **3,18 kat** hızlandırdı.

P80'de sözü edilen 173,70 MiB, üçüncü koşudaki Python sürecinin tüm çalışma kümesiydi; yalnız boş yorumlayıcının maliyeti değildi. Python + native + konsol süreçleri birlikte 190 MiB idi. P81 sütunları uygulamanın tamamını kapsar. Fixture doğrulaması yapan dış test aracının belleği uygulamaya dahil edilmez: uygulama bu araç olmadan da çalışır, model/karar hesaplamasını ona yaptırmaz.

İlk karşılaşma sürelerine kodlama isteği ve JSONL aktarımı dahil, ID/doğrulama/decode kontrolü hariçtir. Açılış ayrı ölçüldü; açılış 16 veri dosyasının SHA-256 doğrulamasını içerir. İşletim sisteminin dosya önbelleği temizlenmedi; “ilk” işletim sistemi disk önbelleğinin soğuk olduğu anlamına gelmez. Çalışma kümesi yapay olarak küçültülmedi.

8 MiB varsayılanı tekrar eden girdilerde avantaj sağladığı için seçildi. 2 MiB seçeneği daha az bellek kullanır fakat aynı girdileri daha sık yeniden hesaplar. Bu seçenekler toplam RAM kotası değildir. Min/max/ham örnekler [summary.json](summary.json) ve results/benchmark-v1-*.json dosyalarında kayıtlıdır.

## Uzun kullanım ve tepe bellek

- Paketlenmiş exe ile 2.084 metnin tamamı aynı süreçte encode/decode edildi. Son RSS: **22,36 MiB**; bu çalışmanın işletim sistemi tepe RSS değeri: **23,17 MiB**.
- Bütün adayları, puanları ve ayrıntılı analiz nesnelerini üreten ağır doğrulama koşusunda tepe RSS: **58,07 MiB**.
- 14 metinlik üç koşunun en yüksek tepe RSS'si: 8 MiB profilde **18,07 MiB**, 2 MiB profilde **15,54 MiB**.

Tam uygulamanın <10 MiB olduğu iddia edilmiyor. Uzun veya çok aday üreten metinler çalışma alanını, ayrıntılı analiz ise sonuç nesnelerini büyütebilir. Sınırlı aday önbelleği bu geçici alanların sınırı değildir. Model verileri diskte 94,35 MiB'dir; bütün dosyalar RAM'e yüklenmez.

## Davranış doğrulaması

**2.084/2.084 belge ve 67594 sözcük karşılaşması geçti.** Orijinal P59 izleri/P56 ID'leriyle tam sonuç nesnesi, adaylar, bütün model puanları, kararlar, seçilen ID'ler ve UTF-8 geri dönüş eşit. Kanonik nesne özeti kayan noktalı değerlerin bitlerini de kapsar. Ham JSON nesne anahtar sırası için byte eşitliği iddia edilmez.

Her belgede hızlı encode API'si tam analiz ID'leriyle ayrıca eşleştirildi. Paketlenmiş exe aynı 2.084 belgeyi temiz PATH/PYTHONHOME ortamında yeniden geçti. Öncesinde ve sonrasında Windows süreç/modül envanteri yalnız bir Rust süreci, sıfır Python DLL'si ve sıfır uygulama alt süreci gösterdi. İkinci geçiş hız karşılaştırması değildir.

Ek kontroller:
- 12 küçük tam sonuç ve 32 uç durum tam sonucu.
- 86 ham analiz, 86 aday kümesi, 288 arama bütçesi durumu.
- 14 ham bayt geri dönüşü, 15 geçersiz ID ve 14 JSON sınır kontrolü.
- Bozuk model dosyasının açılışta reddedilmesi, önbellek temizleme, doğrudan Unicode CLI.
- Dış crate bağımlılığı olmadan çevrimdışı Cargo derlemesi; Rust kütüphanesinde encode/decode/analyze eşitliği.

Bunlar yeniden kullanılan geliştirme/regresyon verileridir. Kapalı TEST açılmadı, yeni bağımsız doğruluk iddiası veya eğitim yapılmadı. P80 duygu sınıflandırması sonuçları tarihsel olarak geçerlidir; bu aşamada sınıflandırıcılar tekrar eğitilmedi. Girdilerin ID'leri değişmediği için taşıma yeni bir dilsel doğruluk artışı iddiası taşımaz.

## Ne değişti?

P79'un doğruluğu daha önce doğrulanmış arama/replay kaynakları devralındı; başarısız performans varsayımı devralınmadı. Kaynak farkı kaydı source-audit.json (yerel kayıt) içinde. P79'dan gelen 27 Rust dosyası byte eşit; main.rs yeni uygulama girişi, search.rs yalnız görünürlük değişimi, tables.rs küçük üst düğüm arama önbelleği içeriyor. Yeni Rust katmanları JSON sınırı, projeksiyon/kanonik adaylar, tüm çalışma akışı, bütünlük kontrolü ve kütüphane API'sini tamamlıyor.

Tablolar diskten okunur; her tablo en fazla 127 üst arama düğümünü ve küçük bir okuma tamponunu tutar. Aday önbelleği tam ham sözcük anahtarıyla, en fazla 1.024 girdilik LRU düzenindedir. Yalnız ID isteyen çağrılar bütün cümlenin açıklama nesnelerini biriktirmez.

f32 dosyası değişmedi: f8a433ac25c766b86690d36a244e44518cb71cb2cefed9ad70726be88ece8a5e. Bit paketleme, kuantizasyon veya yeniden eğitim yok.

## Teslim ve kayıtlar

- Taşınabilir paket (yerel kayıt): Windows x64 exe + data; Python betiği içermez.
- [Rust kütüphane örneği](examples/roundtrip.rs), [Cargo.toml](Cargo.toml), [derleme betiği](build.ps1).
- [Donmuş protokol](protocol-v1.json), tam regresyon özeti (yerel kayıt), paket doğrulaması (yerel kayıt).
- [Nihai makbuz](release-receipt.json): yeni sonuçlar ve önceki sürümlerin korunma kontrolü.

Windows x64 derlemesi bu makinede doğrulandı; başka işletim sistemleri için hazır ikili sunulmuyor. Model ve API uyumluluğu incelenen sözleşmeyle sınırlıdır; bu çalışma evrensel girdiler üzerinde matematiksel eşdeğerlik ispatı değildir.

Bütün yeni kaynak, model kopyası, derleme, geçici ve sonuç dosyaları V diskindedir. C diskinde yalnız yeni DEVAM-NOKTASI-P81.md devam kaydı vardır. Eğitim/etiketleme ve eski doğrulama araçları tarihsel Python kaynaklarında korunur; teslim edilen çıkarım uygulaması bunları çağırmaz.
