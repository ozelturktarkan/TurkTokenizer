# TürkTokenizer v0.2.0-rc.2

Windows x64 için taşınabilir Rust sürüm adayı. Metin işleme yerel çalışır. Kullanım için Python, pip, Rust derleyicisi veya ağ bağlantısı gerekmez.

## İlk kullanım

ZIP içeriğinin tamamını bir klasöre çıkarın. `bin`, `data` ve `models` aynı paket klasöründe kalmalıdır. `DEMO.cmd` dosyası paket doğrulamasını yapar ve bir örnek gösterir.

PowerShell’de paket klasöründe çalıştırın.

```powershell
$exe = ".\bin\turktokenizer.exe"
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)
& $exe --version
& $exe --verify

$metin = "Çocuklar sessizce geldiler."
$sonuc = & $exe encode $metin | ConvertFrom-Json
$sonuc.ids
$ids = ConvertTo-Json -InputObject @($sonuc.ids) -Compress
$geri = & $exe decode $ids | ConvertFrom-Json
$geri.text -ceq $metin

$analiz = & $exe analyze $metin | ConvertFrom-Json
$analiz.spans | Select-Object start,end,kind,route,chosen,ids
```

`--verify` dağıtımdaki 27 çalışma dosyasının SHA-256 değerini programdaki kayıtla karşılaştırır ve motoru açar. ZIP’i açmadan önce dışarıdaki `.sha256` dosyasıyla arşiv özetini karşılaştırabilirsiniz. Dosya adları ve sürüm bilgisi [paket listesinde](../../../PACKAGE-MANIFEST.json) ve sürüm kaydında (yerel kayıt) yer alır.

## Çıktıyı okuma

- `encode` sıralı `ids` dizisini, `decode` bir JSON tamsayı dizisinden `text` alanını döndürür. Dizinin sırasını ve bütün parçalarını koruyun. 345.127 kimlikli sözlükte 0–7 ayrılmıştır.
- `analyze` aynı son seçimden `input_ids` ve `spans` üretir. `start` dahil, `end` hariçtir. Konumlar Unicode kod noktası olarak ölçülür. Bir emoji veya birleşik harf birden çok kod noktasından oluşabilir.
- `MORPH` satırında `chosen` kabul edilen çözümlemenin JSON metnidir. `BPE` satırında bir öneri bulunabilir. Gerçek çıktı her zaman satırdaki `ids` dizisidir. BPE çıktılarını da geri çözüm için saklayın.
- `steps` ve `history` değişiklikleri, `applied` ve `veto` son kapı kararlarını gösterir. Kural seçiminin puanı boş olabilir.
- Hata durumunda tek komutlu kullanım sıfırdan farklı çıkış kodu üretir. `--help` komutları listeler.

## Aynı sürece çok sayıda istek

Her istek için programı baştan açmak yerine `bin\turktokenizer.exe serve` çalıştırın. Standart girdiye her satırda bir UTF-8 JSON nesnesi gönderin. Her yanıt tek satırdır. Satır sonlarını JSON içinde kaçışla gösterin. Girdiyi kapattığınızda süreç kapanır.

```jsonl
{"op":"version"}
{"op":"encode","text":"Türkçe bir örnek."}
{"op":"analyze","text":"Çocuklar sessizce geldiler.","audit":true}
{"op":"decode","ids":[]}
```

Başarılı yanıtta `ok` doğru ve çıktı `result` içindedir. Bir istek reddedilirse `ok` yanlış olur ve `error` açıklamayı taşır. `audit` seçeneği adayların fiziksel ID yollarını `paths` alanına ekler. Bu arayüz yerel standart girdi ve çıktıyı kullanır.

## Önceki araştırma arayüzü

`bin\turktokenizer.exe legacy` eski JSON satırı işlemlerini açar. `baseline` P119’un P21 uyumlu sonucudur. Bu kipte `analyze` eski aday izi ile P128 YÖNT çıktısını birlikte verir. `solve`, `decode` ve `bpe` korunmuştur. YÖNT, P601’in seçimini değiştirmez. Ayrı P84 karşılaştırma BPE’sinin kimliklerini TürkTokenizer dizileriyle karıştırmayın.

## Kaynaklar ve kapsam

Derlemek isteyenler x64 MSVC Rust ve Windows derleme araçları kurulu bir sistemde `native\build.cmd` kullanabilir. Çıktı `native\out\turktokenizer.exe` olur. Bu programı verileriyle kullanmak için ayrı bir paket kopyasının `bin` klasörüne yerleştirin. Yerel derlemenin özeti orijinal listeden farklı olabilir.

[Sürüm notları](RELEASE_NOTES.md) · [Yazarlar](../../../AUTHORS.md) · [Lisans](../../../LICENSE) · [Bildirim](../../../NOTICE) · [Üçüncü taraf bildirimleri](../../../THIRD_PARTY_NOTICES.md)
