# TürkTokenizer P81 — bağımsız Rust

P21/P78 davranışını koruyan Windows x64 uygulaması. Metin planlama, sözcük sınırları, morfolojik aday üretimi, fiziksel parçalar, A3 sıralama, A2 kabulü, morfoloji/BPE kodlama ve geri çözümleme tek Rust sürecindedir. Python kurulumu veya Python DLL'si gerekmez.

## Hızlı kullanım

PowerShell'de bu klasörü açın:

~~~powershell
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)
$OutputEncoding = [Console]::OutputEncoding
& .\bin\turktokenizer.exe --encode 'Çocuklar sessizce geldiler.' | Out-String
& .\bin\turktokenizer.exe --text 'Çocuklar sessizce geldiler.' | Out-String
& .\bin\turktokenizer.exe --info | Out-String
~~~

- --encode: yalnız ID dizisi.
- --text: açıklamalar ve parçalarla tam P21 analiz nesnesi.
- --file: UTF-8 dosyadan tam analiz.
- --decode: JSON biçimindeki ID dizisini metne çevirir.
- --info: uygulama kimliği, önbellek, yükleme süresi ve gerçek süreç belleği.
- --help: kısa yardım.

Her ayrı uygulama çağrısı modeli yeniden açar. Çok sayıda metin için uygulamayı --jsonl ile açık tutun; her satıra bir JSON isteği gönderin. Her yanıt tek satırlık JSON'dur.

~~~powershell
@(
  '{"op":"encode","text":"Çocuklar sessizce geldiler."}',
  '{"op":"analyze","text":"Ankara\u2019ya gidiyorum."}',
  '{"op":"info"}'
) | & .\bin\turktokenizer.exe --jsonl | Out-String -Stream
~~~

PowerShell örneklerindeki Out-String adımını koruyun: pencere açmayan exe'nin bitmesini bekler ve çıktıyı yakalar. Programınızdan çağırırken stdin/stdout borularını açık tutup her isteğin yanıtını okuyun.

Başarılı yanıt: {"ok":true,"result":...}. Hatalı istek: {"ok":false,"error":"..."}. İstek hatasından sonra JSONL oturumu kullanılabilir; model dosyası bozuksa başlangıç hata kodu 2 ile sonlanır.

## Bellek seçenekleri

Varsayılan aday önbelleği 8 MiB, en fazla 1.024 girdidir. Daha az bellek için:

~~~powershell
'{"op":"info"}' | & .\bin\turktokenizer.exe --cache-bytes 2097152 --jsonl | Out-String -Stream
~~~

Önbelleği kapatmak için 0 kullanın. Küçük önbellek tekrar eden metinlerde yeniden hesaplama yapabilir. Bu sayı tüm uygulamanın RAM sınırı değildir: ağırlıklar, çalışma alanı, tabloların küçük arama önbellekleri ve istenen sonuç nesneleri ayrıca yer kaplar. Çok uzun metinler ve ayrıntılı analiz çıktıları daha fazla bellek kullanabilir.

Veri klasörü exe'nin yanındaki veya üst iki klasöründeki data dizininden bulunur. Klasör düzenini koruyarak paketi başka yere kopyalayabilirsiniz. Özel konum:

~~~powershell
& .\bin\turktokenizer.exe --data 'V:\TurkTokenizer\Deneyler\P81-20260916\data' --encode 'Merhaba dünya.' | Out-String
~~~

--data ve --cache-bytes seçenekleri işlemin önünde olmalıdır.

## JSONL işlemleri

| op | İstek alanları | Sonuç |
|---|---|---|
| encode | text | ID dizisi |
| analyze | text, isteğe bağlı audit: true | Tam analiz; audit istenirse yanıtta aday/puan/karar izi |
| decode | ids | UTF-8 metin; geçersiz ID/UTF-8 reddedilir |
| encode_bytes | hex | Ham baytlar için sabit BPE ID'leri |
| decode_bytes | ids | Baytların hex gösterimi |
| candidates | text | Tek ham sözcüğün kanonik adayları |
| raw_analysis | text, isteğe bağlı limits: [20000,256,20] | Ham arama sonucu; yanıtta stats da bulunur |
| clear_cache | — | Aday önbelleğini boşaltır, bilgi döndürür |
| info | — | Uygulama ve bellek bilgisi |

encode_bytes metnin morfolojik çözümlemesini yapmaz; UTF-8 olmayan baytlar dahil kayıpsız BPE taşıması içindir. encode işlemi morfoloji/BPE kararını uygular.

## Korunan sözleşme

345.127 ID, sözlük ve ek kuralları, ham metin sınırları, A2/A3 modelleri ve f32 ağırlıkları değişmedi. Ağırlıklar 4.194.304 baytlık özgün f32 dosyasıdır; kuantizasyon veya bit paketleme yoktur. Açılışta 16 veri dosyasının SHA-256 değeri 64 KiB tamponla doğrulanır.

Model verileri diskte yaklaşık 94,35 MiB'dir; hepsi RAM'e yüklenmez. Disk boyutu ile süreç belleği ayrı ölçülerdir. Sistem DLL'leri kullanan Windows x64 derlemesidir; başka işletim sistemlerinde bu exe çalışmaz.

Tam analizdeki eski tokenizer_version ve production_selected alanları P21 uyumluluğu için korunmuştur. Gerçek uygulama kimliği --info içindeki P81-STANDALONE-RUST-v1 değeridir. Eski Python load_selected girişi bu exe'ye yönlendirilmedi.

## Rust kütüphanesi ve kaynak

Kaynak çalışma alanı: V:\TurkTokenizer\Deneyler\P81-20260916

Cargo.toml dış crate bağımlılığı içermez. Cargo/Rust ve MSVC araçları kurulu geliştirme ortamında build.ps1 çevrimdışı derler; Cargo önbelleği ve hedef çıktılar aynı V klasöründe kalır. Derlenmiş uygulamayı kullanmak için Cargo gerekmez.

~~~rust
use std::{io, path::Path};
use turktokenizer_p81::Tokenizer;

fn main() -> io::Result<()> {
    let mut model = Tokenizer::open(Path::new("data"), 8 * 1024 * 1024)?;
    let text = "Çocuklar sessizce geldiler.";
    let ids = model.encode(text)?;
    assert_eq!(model.decode(&ids)?, text);
    let (analysis, _) = model.analyze(text, false)?;
    println!("{}", analysis.dump());
    Ok(())
}
~~~

Cargo ile oluşturulan build/target/release/turktokenizer.exe için --data yolunu açıkça verin. Aynı Tokenizer nesnesini yeniden kullanmak önbelleği korur; ayrı örnekler ağırlık/bellek ayırır.

Python betikleri kaynak çalışma alanında eski motorla karşılaştırma, veri dışa aktarma ve deney kaydı içindir. Bu taşınabilir pakette Python betiği bulunmaz. Eğitim/etiketleme araçları eski projede korunmuştur.

Paketin manifest.json dosyası içerik SHA-256 değerlerini, provenance.json ise kaynak protokolünü ve veri kimliklerini kaydeder. Bu kayıtlar yeni bir lisans izni oluşturmaz; mevcut kaynak atıfları eski projede korunur.
