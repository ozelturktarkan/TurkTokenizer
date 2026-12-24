# TürkTokenizer P85 — kök ve ek tek ana konumda

Deney sonuçları REPORT.md ve summary.json içinde. Bu prototip kararlı genel girişin yerini almaz.

## Rust kodlayıcı

`bin/word.exe` bağımsız Rust sürecidir; Python başlatmaz. Üç argüman:

1. `V:\TurkTokenizer\Deneyler\P81-20260916\data`
2. `V:\TurkTokenizer\Deneyler\P83-20260916\data\kinds.bin`
3. `V:\TurkTokenizer\Deneyler\P84-20260916\data\bpe.bin`

UTF-8 JSONL standart giriş/çıkış. İstek örneği:

```json
{"op":"encode","text":" evlerimizden"}
```

Yanıtta `wire` hex ikili veri, `positions`, `p84_positions`, `p82_positions`, `bytes` ve süreler bulunur. `decode` ve `unpack` istekleri `wire` alanını alır. `unfuse`, P84'ün ikili biçimini aynen geri verir. `bpe` standart BPE ID'lerini verir. `analyze` özgün P82 analizini ayrı `p82` alanıyla birlikte döndürür; bu alan donmuş motorun metadata bilgisidir, P85'in kararlı sürüm seçildiği anlamına gelmez.

P85, P84'teki tek ASCII boşluğu köke taşıma davranışını kullanır. Her bitişik kök + ek paketi tek blok olur; aralarında başka blok bulunan parçalar birleştirilmez. Boşluk bayrağı model tarafından da okunur. Bitişik kökü olmayan ek paketleri korunur.

## İkili biçim

8 bayt `P85WRD1` + NUL başlığı, ULEB128 blok sayısı. Her blok bir bayt tür etiketiyle başlar:

- 0: standart BPE ID (ULEB128).
- 1: fiziksel kök ID (ULEB128), bir bayt ASCII-boşluk bayrağı (0/1).
- 2: ek paketi bayt uzunluğu (ULEB128), dinamik paket baytları.
- 3: fiziksel kök ID, boşluk bayrağı, ek paketi uzunluğu ve paketi.

Ek paketi P83 ile aynı: T0=1; her fiziksel ek ID için Tnext=(T<<19)|(ID+1); kanonik little-endian değişken uzunluklu baytlar. Tür 3'ün kök ve ek parçaları ayrıldığında P84'ün bütün blok dizisi geri döner. Yeni düz bir LLM sözlük indeksi veya milyonlarca kelime birleşimi tablosu yoktur. Öğrenilen vektörler için geri çözülebilirlik iddiası yoktur; kayıpsızlık ikili veri biçiminin özelliğidir.

## İki araştırma modeli

Ek zinciri P83/P84'teki sıralı yerel kodlayıcıyla `h_suffix` vektörüne çevrilir. Her iki kolda tek ana konum kullanılır:

- `fused_sum`: `(Eroot + h_suffix) / sqrt(2)`; yeni öğrenilen parametre yok.
- `fused_proj`: `tanh(Eroot @ R + h_suffix @ T + f)`; 1.176 ek parametre, R/T başlangıcı I/sqrt(2), f sıfır. Önceden belirlenmiş birincil P85 kolu.

Ardından varsa ortak boşluk vektörü eklenir. Kökü olmayan ek paketleri eski biçimde işlenir. Bütün modeller küçük NumPy/CPU sınıflandırıcılarıdır; üretim LLM testi değildir. Python, deney aracı ve sınıflandırıcı içindir; Rust kodlayıcının çalışma bağımlılığı değildir.

## Yeniden üretme ve koruma

Derleme: `build.ps1`. Önceki Rust kaynakları ve P82 rlib yerinde salt okunur kullanılır; veri/model kopyası oluşturulmaz. Paylaşılan dosya bağımlılıkları makbuzda SHA-256 ile kayıtlıdır.

Aşamalar: `validate.py`, `neural.py` (türevler), `run.py` (ön kayıt, koruma, eğitim), `benchmark.py`, `summarize.py`, `diagnostics.py`, `report.py`, `seal.py`. Betikler `scripts` dizinindedir. `bootstrap.py` ve `build_study.py` kaynak oluşturma geçmişidir; dondurulmuş `common.py`, `neural.py` ve `train.py` asıl deney kaynaklarıdır.

Tamamlanan dizinde yeniden çalıştırarak makbuzlu sonuçların üzerine yazmayın; yeni deney dizini kullanın. Sonuç dosyaları exclusive oluşturulur. Varsayılan eğitim verisi P80'in 1.600/400 film ayrımlı yorumudur; kapalı TEST kullanılmaz. Altı yeni model P85/models içinde; BPE/P84 referansları önceki dizinlerden salt okunur açılır. Kaynak ve veri kilidi `pre-training-freeze.json`; tamamlanmış kayıt `release-receipt.json`.