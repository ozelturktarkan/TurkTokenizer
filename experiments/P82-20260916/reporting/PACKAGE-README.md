# TürkTokenizer P82 — Rust çalışma zamanı

P81'in aynı P21/P78 davranışını koruyan daha hızlı ve daha az bellek kullanan Rust sürümü. Tokenizer çalışırken Python yorumlayıcısı, Python DLL'si veya Python alt süreci yüklemez.

## Bu paketi çalıştırma

V diskinde az yer kaldığı için 94,35 MiB model dosyasını ikinci kez kopyalamadık. Bu paket mevcut **V:\TurkTokenizer\Deneyler\P81-20260916\data** klasörünü kullanır. Model dosyaları değişmez; açılışta 16 dosyanın SHA-256 değeri doğrulanır. P81 klasörünü silmeyin veya model dosyalarını değiştirmeyin.

Bu klasörde PowerShell açın:

~~~powershell
[Console]::OutputEncoding = [Text.UTF8Encoding]::new($false)
$OutputEncoding = [Console]::OutputEncoding
$modelData = 'V:\TurkTokenizer\Deneyler\P81-20260916\data'
& .\bin\turktokenizer.exe --data $modelData --encode 'Çocuklar sessizce geldiler.' | Out-String
& .\bin\turktokenizer.exe --data $modelData --text 'Çocuklar sessizce geldiler.' | Out-String
& .\bin\turktokenizer.exe --data $modelData --info | Out-String
~~~

--encode yalnız ID dizisini; --text açıklamalarla tam analizi döndürür. --file UTF-8 dosyadan tam analiz, --decode JSON biçimindeki ID dizisinden metin üretir. --help kısa yardım verir. --data ve --cache-bytes seçenekleri işlemin önünde olmalıdır.

Out-String adımını koruyun: PowerShell'in pencere açmayan exe'nin tamamlanmasını beklemesini ve çıktıyı yakalamasını sağlar.

## Çok sayıda metin

Her exe çağrısı modeli yeniden açar. Çok sayıda metin için --jsonl ile aynı süreci kullanın. Her satıra bir JSON isteği gönderilir; her yanıt tek satırlık JSON'dur.

~~~powershell
@(
  '{"op":"encode","text":"Çocuklar sessizce geldiler."}',
  '{"op":"analyze","text":"Ankara\u2019ya gidiyorum."}',
  '{"op":"info"}'
) | & .\bin\turktokenizer.exe --data $modelData --jsonl | Out-String -Stream
~~~

PowerShell tek tırnak içinde tipografik kesme işaretini de ayraç kabul eder; örnekte bu nedenle JSON Unicode kaçışı kullanıldı. Uygulamanızdan stdin/stdout üzerinden gerçek UTF-8 metin gönderebilirsiniz.

Başarılı yanıt {"ok":true,"result":...}; hatalı istek {"ok":false,"error":"..."}. Tam aday/puan/karar dökümü için analyze isteğine audit:true ekleyin. Hatalı istekten sonra oturum devam eder; bozuk model dosyası açılışta hata kodu 2 ile reddedilir.

| op | Alanlar | Sonuç |
|---|---|---|
| encode | text | Morfoloji/BPE kararından üretilen ID'ler |
| analyze | text, isteğe bağlı audit | Tam analiz ve istenirse ayrı audit izi |
| decode | ids | UTF-8 metin |
| candidates | text | Tek ham sözcüğün adayları |
| raw_analysis | text, isteğe bağlı limits:[20000,256,20] | Ham analiz; yanıtta stats da bulunur |
| encode_bytes | hex | Ham baytlar için sabit BPE ID'leri |
| decode_bytes | ids | Baytların hex gösterimi |
| clear_cache | — | Aday önbelleğini boşaltır |
| info | — | Kimlik, süre ve süreç belleği |

encode_bytes morfolojik çözümleme yapmaz; UTF-8 dışı baytları da kayıpsız taşıyan BPE işlemidir. Geçersiz ID veya UTF-8 metin reddedilir; ham baytlar için decode_bytes kullanılır.

## Bellek düzeni

Varsayılan aday önbelleği **4 MiB**, en fazla **1.024 girdi**. Metinler Box<str> olarak tam uzunluklarıyla tutulur; kullanılmayan String kapasitesi saklanmaz. Sıkıştırma, kuantizasyon veya f32 paketleme uygulanmaz.

Disk tablosu okumaları dosya başına en fazla sekiz adet 4 KiB sayfayla önbelleğe alınır. Bu okuyucuyu kullanan 13 dosyanın toplam sayfa verisi sınırı 416 KiB; yönetim bilgileri ayrıca yer kaplar. Dosya arama anahtarlarının P81'deki küçük önbelleği korunur. Bütün sözlük RAM'e yüklenmez.

Farklı aday önbelleği büyüklüğü için --cache-bytes kullanın; 0 aday önbelleğini kapatır. clear_cache sayfa tamponlarını değil aday önbelleğini boşaltır. Önbellek sayısı toplam RAM kotası değildir: ağırlıklar, geçici çalışma alanı, istenen sonuçlar ve bellek ayırıcının tuttuğu alan ayrıca yer kaplar.

## Kaynak ve Rust kütüphanesi

Kaynak kökü: V:\TurkTokenizer\Deneyler\P82-20260916

Cargo.toml dış crate bağımlılığı içermez. src/lib.rs Tokenizer tipini, examples/roundtrip.rs kullanımını gösterir. Modeli bir kez açıp aynı nesneyi tekrar kullanın:

~~~rust
use std::{io, path::Path};
use turktokenizer_p82::Tokenizer;
fn main() -> io::Result<()> {
    let data = Path::new("V:/TurkTokenizer/Deneyler/P81-20260916/data");
    let mut tokenizer = Tokenizer::open(data, 4 * 1024 * 1024)?;
    let text = "Çocuklar sessizce geldiler.";
    let ids = tokenizer.encode(text)?;
    assert_eq!(tokenizer.decode(&ids)?, text);
    Ok(())
}
~~~

Rust/MSVC araçları bulunan geliştirme ortamında build-p82.ps1 doğrudan rustc ile exe ve Rust kütüphanesini derler; geçici/derleme dizinleri kaynak klasöründedir. Rustc PATH içinde değilse -Rustc ile rustc.exe konumunu verin. Cargo.toml ayrıca çevrimdışı Cargo kullanımına uygundur. P82 doğrulamasında kütüphane ve örnek de doğrudan rustc ile derlendi. Hazır exe'yi çalıştırmak için Rust veya Python kurulumu gerekmez; Windows x64 sistem DLL'lerini kullanır.

Başka konuma taşırken --data ile model konumunu açıkça verin. Bağımsız taşıma için aynı 16 model dosyasını exe'nin yanındaki veya üst iki klasöründeki data klasörüne koyabilirsiniz; bu deney mevcut diskte o kopyayı oluşturmadı.

## Davranış ve kayıtlar

345.127 ID, aday kuralları, kök/ek temsili, A2/A3 modelleri, sınırlar ve ham f32 ağırlıkları P81/P78/P21 ile aynı. Tam analizde eski P21 sürüm/selection alanları çıktı uyumluluğu için korunur; gerçek uygulama kimliği --info içinde P82-STANDALONE-RUST-v1 değeridir.

Eski Python load_selected girişi bu exe'ye yönlendirilmedi. Python eğitim/etiketleme/veri dışa aktarma ve karşılaştırma betikleri tarihsel projede kalır; bu çalışma zamanı onları çağırmaz.

manifest.json paket dosyalarını, provenance.json ise paylaşılan model dosyalarını ve kaynak protokolünü kaydeder. Mevcut kaynak atıfları korunmuştur; yeni bir lisans izni iddia edilmez. Ölçüm ve doğrulama ayrıntıları kaynak kökündeki REPORT.md içindedir.
