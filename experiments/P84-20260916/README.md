# TürkTokenizer P84 araştırma prototipi

Sonuçlar: [REPORT.md](REPORT.md), [summary.json](summary.json). Bu sürüm genel girişin yerini almaz.

## Çalıştırma

Derlenmiş dosya: bin/hybrid.exe. Bağımsız Rust sürecidir. Argümanlar sırasıyla:

1. V:\TurkTokenizer\Deneyler\P81-20260916\data
2. V:\TurkTokenizer\Deneyler\P83-20260916\data\kinds.bin
3. Bu dizindeki data/bpe.bin

Standart giriş/çıkış UTF-8 JSONL. Örnek istek:

```json
{"op":"encode","text":" evlerimizden","fold":true}
```

Yanıt `ok`, `result.wire` (hex), `positions`, `bytes`, `p82_positions` ve süre alanlarını içerir. Wire değeri `decode` veya `unpack` isteğine verilir. `fold:false` güçlü BPE koludur; `fold:true` tek ASCII boşluğu köke taşır. `bpe` saf standart BPE ID'lerini; `analyze` özgün P82 analizi ile yeni wire'ı verir. BPE ID'leri ROOT/AFFIX ID'leriyle aynı ad alanı değildir.

Binary: P84HYB1 + NUL, ULEB128 blok sayısı. Blok 0: BPE ID. Blok 1: fiziksel kök ID + bir bayt boşluk bayrağı. Blok 2: uzunluk + P83 dinamik ek paketi. Değişken uzunluklu ek kimliği T0=1, Tnext=(T<<19)|(physical_ID+1); kanonik little-endian baytlar. Hash yalnız deney sınıflandırıcısının embedding tablosundadır; wire kayıpsızdır.

## Yeniden üretme

build.ps1 derler; mevcut P82 rlib ve Rust MSVC 2021 sürüm zincirini kullanır. scripts/common.py Python istemcisi içerir. Python yalnız araştırma, veri hazırlama ve sınıflandırıcı içindir; tokenizer exe onu kullanmaz.

Aşamalar: prepare.py (donmuş BPE ve fixture dönüşümü), validate.py, neural.py (türev kontrolü), run.py (protokol/dondurma ve altı eğitim), benchmark.py, summarize.py, diagnostics.py, report.py, seal.py. Eğitim/değerlendirme çıktıları kasıtlı olarak özel oluşturma kipinde yazılır; tamamlanmış deney üzerinde tekrar çalıştırıp sonuçların üzerine yazmayın. Yeni yeniden üretim dizini kullanın ve yolları gözden geçirin. build_study.py geliştirme sırasında P83 araştırma modelinden P84 kaynaklarını üretmiştir; dondurulan neural.py/train.py asıl kaynaklardır.

P83 BPE ve structured modelleri dışarıdan salt okunur yeniden kullanılır. P81/P82/P83 verileri kopyalanmaz. Tam bağımlılık dosyaları ve SHA-256 değerleri release-receipt.json içindedir. Referans Python ortamı/kitaplık sürümleri results/environment.json'dadır. PyTorch/GPU veya model indirmesi gerekmedi.
