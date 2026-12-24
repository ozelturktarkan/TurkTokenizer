# P86 — Aynı morfoloji, daha hızlı dosya erişimi

Sonuçlar: [REPORT.md](REPORT.md), [summary.json](summary.json). Deney kararı: [protocol.json](protocol.json).

## Çalışan motor

`bin/fast.exe`, bağımsız Windows x64 Rust yürütücüsüdür. Python gerektirmez. P82 morfolojisini ve P85 kök + ek paketi gösterimini korur. Model, sözlük ve BPE dosyalarını önceki deneylerden salt okunur açar; tek dosyalık taşınabilir dağıtım değildir.

PowerShell örneği (bu klasörde):

```powershell
$OutputEncoding = [Text.UTF8Encoding]::new($false)
'{"op":"encode","text":"evlerimizden"}' | & .\bin\fast.exe ..\P81-20260916\data ..\P83-20260916\data\kinds.bin ..\P84-20260916\data\bpe.bin 4194304
```

JSONL arayüzü: `encode`, `decode`, `analyze`, `audit`, `raw_encode`, `pack`, `unpack`, `unfuse`, `bpe`, `bpe_decode`, `candidates`, `stats`, `init`, `clear_cache`, `reset_profile`. `decode` girdisi `wire` alanında encode çıktısındaki hex metindir. `raw_encode`, özgün P82 ID dizisini döndürür. `audit` tam aday/puan dökümüdür; hız ölçümü için kullanılmaz.

P85 wire biçimi değişmedi. Kök + sıralı ek atomları bir ana konumda taşınır. Bu konumlar hazır bir LLM'nin düz sözlük ID'leri değildir. `evlerimizden` içindeki `ev / ler / imiz / den` bilgisi korunur.

## Yürütücüler

- `baseline.exe`: P86 arayüzü + donmuş P82 rlib + özgün P84/P85 kodu.
- `mapped.exe`: P82 tablo/sözlük/yüzey okuyucuları bellek eşlemeli; P84 yüzey okuyucusu eski biçimde. Etkiyi ayıran ara kol.
- `fast.exe`: Aynı eşlemeli P82 + P84 yüzey okuyucusunda eşleme.
- `profile.exe`: Ayrıntılı sayaçlar eklenmiş P82 kopyası. Yalnız teşhis; son hız karşılaştırmasında kullanılmadı.

Aday önbelleği bütün morfoloji kollarında 4 MiB yük sınırı ve 1.024 kayıt sınırıyla aynı. P82 dosya okuyucusunun küçük sayfa önbelleği yerini Windows salt okunur dosya eşlemesine bırakır. Dosyalar yerel ve değişmez model verisi olarak kullanılır. Eşleme tutulurken yazma erişimi engellenir. Dosya sayfaları RAM'e geldikçe RSS büyüyebilir; özel ayrılmış bellek sayısı toplam fiziksel RAM değildir. Eski yol da Windows dosya önbelleğini RSS dışında kullanabilir; sistemin toplam RAM farkı burada ölçülmedi. Windows x64 üzerinde sınandı.

## Yeniden derleme ve ölçüm

`build.ps1`, mevcut sonuçları koruyarak `tmp/rebuild-<zaman>` altında yeni yürütücüler üretir ve okuyucu testlerini çalıştırır. `-IncludeProfile` teşhis yürütücüsünü de derler. Rust 1.95.0, x86_64-pc-windows-msvc, opt-level=3, tek codegen unit, panic=abort; yeni bağımlılık yok.

Deney betikleri `scripts/common.py` ile mevcut Python ortamını ve salt okunur yerel bağımlılıkları kullanır. TEMP/TMP/TMPDIR V üzerindeki `tmp` dizinidir; bytecode kapalıdır. Araştırma sınıflandırıcısı NumPy kullanır, Rust tokenizer'ın çalışma bağımlılığı değildir.

Kaydedilmiş sonuçlar üzerine yazılmaz. Tekrar ölçüm için yeni bir kardeş klasörde `src`, `scripts`, `bin` ve `build.ps1` kopyalarıyla, boş `results` ve `tmp` dizinleriyle çalışılabilir. `common.py` kökü kendi konumundan bulur. `bootstrap.py` ve `make_*.py`, bu deneyin ilk yapım kaydıdır; tekrar ölçüm için gerekmez. Mevcut yürütücülerle sıralama:

1. `freeze.py`: kaynak/veri ve önceki makbuz kontrolü.
2. `validate.py`: 2.084 belge; 484 tam aday/puan karşılaştırması; önbelleksiz ve sıcak ek kontroller.
3. `validate_models.py`: altı P85 modelinde 400 değerlendirme olasılığını yeniden üretme.
4. `benchmark.py`: 14 yorumda 15 bağımsız süreç, 60 ölçüm fazı.
5. `benchmark_panel.py`: 84 metinde altı süreç, 12 geçiş.
6. `summarize.py`: betiklerin ölçümlerinden sonuç özeti.

Hız ölçümlerini başka ağır deneyler çalışmıyorken seri çalıştır. İşletim sistemi dosya önbelleği temizlenmedi. İlk geçiş uygulama aday önbelleği boş anlamındadır; soğuk disk deneyi değildir. 84 metnin ikinci geçişinde de önbellek taşmaları vardır.

## Değişiklik sınırı

Optimize P82 kopyasında yalnız `paged_file.rs`, `codec.rs` ve okuyucunun dışa açıldığı `lib.rs` farklı. Diğer 35 Rust dosyası byte düzeyinde aynıdır. P84 yüzey okuyucusunun ayrı kopyası kullanılır; BPE ve P85 paket kaynakları doğrudan önceki klasörlerden alınır. Ağırlıklar f32; adaylar, puan hesabı, A2/A3, fiziksel ID'ler ve kararlı genel giriş aynı.

Teknik dayanak: Microsoft'un [CreateFileMappingW](https://learn.microsoft.com/en-us/windows/win32/api/memoryapi/nf-memoryapi-createfilemappingw) ve [MapViewOfFile](https://learn.microsoft.com/en-us/windows/win32/api/memoryapi/nf-memoryapi-mapviewoffile) belgeleri. `PAGE_READONLY`, `FILE_MAP_READ`; kapanışta görünüm ve handle temizliği. Eşlemeli I/O için işletim sistemi sayfa hatası davranışı geçerlidir; bu prototip ayrı bir in-page exception kurtarma katmanı eklemez.