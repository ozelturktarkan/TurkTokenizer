## TürkTokenizer artık Windows x64 üzerinde tek bir Rust uygulamasıyla çalışıyor

**[Windows x64 Rust paketini indir](https://github.com/ozelturktarkan/TurkTokenizer/releases/download/v0.2.0-rc.2/TurkTokenizer-v0.2.0-rc.2-windows-x64-rust.zip)** · [SHA-256 dosyası](https://github.com/ozelturktarkan/TurkTokenizer/releases/download/v0.2.0-rc.2/TurkTokenizer-v0.2.0-rc.2-windows-x64-rust.zip.sha256)

Bu ön sürüm Türkçe metni token kimliklerine dönüştürür, sözcüklerin morfolojik çözümlemelerini gösterir ve kimliklerden metni geri oluşturur. Uygulama çevrimdışı çalışır. Kullanım için Python, pip veya Rust derleyicisi gerekmez.

### RC1’den geçiş

- [RC1](https://github.com/ozelturktarkan/TurkTokenizer/releases/tag/v0.2.0-rc.1) bir Python paketi olarak dağıtılmıştı. RC2’de `bin\turktokenizer.exe` üzerinden komut satırını veya JSON satırlarıyla çalışan `serve` kipini kullanın. Python ile entegrasyonda eski `import` çağrıları yerine uygulamayı alt süreç olarak başlatabilirsiniz.
- Motor, üç bağlamsal seçiciyi (P185, P561-A ve P561-B) her birine ait kabul kararıyla birlikte değerlendirir. Ardından 21 adımda iyelik ve belirtme, sözcük türü, sıfat-fiil ve yan cümle gibi ilişkileri inceler. `encode` ve `analyze` aynı son kararı kullanır.
- P21 aday motoru, 345.127 kimlikli sözlük ve BPE korunur. Bağlam kararı değişen sözcüklerde üretilen dizi değişebilir. Karşılaştırılabilir bir veri kümesi için kullandığınız sürümü kaydedin.
- Önceki P119/P128 araştırma arayüzü `legacy` kipinde kullanılabilir. Ayrı P84 karşılaştırma BPE’sinin kimliklerini TürkTokenizer dizileriyle karıştırmayın.

### Paketi doğrulama ve ilk kullanım

1. **Assets** bölümündeki `TurkTokenizer-v0.2.0-rc.2-windows-x64-rust.zip` ile aynı adlı `.sha256` dosyasını aynı klasöre indirin.
2. PowerShell’de indirme klasörüne geçip aşağıdaki denetimi çalıştırın. Özet eşleşirse arşiv yeni bir klasöre açılır.

```powershell
$zip = "TurkTokenizer-v0.2.0-rc.2-windows-x64-rust.zip"
$expected = ((Get-Content -LiteralPath "$zip.sha256" -Raw).Trim() -split '\s+')[0]
if ((Get-FileHash -LiteralPath $zip -Algorithm SHA256).Hash -ne $expected) {
    throw "ZIP için SHA-256 eşleşmedi."
}
Expand-Archive -LiteralPath $zip -DestinationPath .\TurkTokenizer-RC2
```

3. Açılan klasörün içinde `DEMO.cmd` dosyasını bulun. Çift tıklayınca program 27 çalışma dosyasını doğrular ve bir örnek metni kodlar. `bin`, `data` ve `models` klasörlerini birlikte tutun.
4. Kendi metninizi denemek için `DEMO.cmd` dosyasının bulunduğu dizinde PowerShell açın.

```powershell
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)
$exe = ".\bin\turktokenizer.exe"
& $exe --version
& $exe --verify
$metin = "Çocuklar sessizce geldiler."
$kod = & $exe encode $metin | ConvertFrom-Json
$kod.ids
$ids = ConvertTo-Json -InputObject @($kod.ids) -Compress
$geri = & $exe decode $ids | ConvertFrom-Json
$geri.text -ceq $metin
$analiz = & $exe analyze $metin | ConvertFrom-Json
$analiz.spans | Select-Object start,end,kind,route,chosen,ids
```

Karşılaştırma satırında `True` görmelisiniz. `start` ve `end` Unicode kod noktalarıyla ölçülür. Başlangıç dahildir, bitiş hariçtir. `route` alanı `BPE` olduğunda da geri çözüm için `ids` dizisinin tamamını saklayın.

### Birden fazla metni işleme

`bin\turktokenizer.exe serve` komutuyla motoru bir kez açın. Standart girdiye her satırda bir UTF-8 JSON isteği gönderin. Program her istek için tek satır yanıt döndürür.

```jsonl
{"op":"encode","text":"Türkçe bir örnek."}
{"op":"analyze","text":"Çocuklar sessizce geldiler.","audit":true}
```

Başarılı yanıtın `result` alanı çıktıyı, başarısız yanıtın `error` alanı açıklamayı içerir. `audit` ile adayların hangi kimlik dizileriyle kodlanabildiğini inceleyebilirsiniz.

### Temiz kurulum ve sonuçlar

P607’de arşiv aynı Windows x64 bilgisayarda proje dışındaki yeni bir dizine açıldı. Sınırlı ortamda çalışan paket, P606 Rust referansıyla **2.497 cümlenin tamamında, 28.450 kararda ve 99.675 token kimliğinin sıralamasında birebir eşleşti**. Karşılaştırılan puanlarda fark bulunmadı. Ayrıca 16 ek örnek geri çözüldü. Program eksik modeli ve dört geçersiz isteği reddetti.

| Aynı DEV ve P225 panelinde | RC1 (P571) | RC2 (P601-Rust) |
|---|---:|---:|
| Referansla eşleşen morfolojik kabul | 22.021 | 22.259 |
| Referansla uyuşmayan kabul | 388 | 150 |
| Doğru tekil token dizisi | 21.458 | 21.680 |

Önceki doğru kabuller korundu. **238 ek eşleşmenin** 222’sinde token dizisi de düzeldi, 12’sinde dizi aynı kalırken morfolojik çözümleme düzeldi. Dört konumda birden fazla geçerli dizi vardı. RC2’de tek bir referans dizisiyle ölçülebilen 21.781 konumun 21.680’i eşleşti.

Kalan 150 uyuşmazlığın 98’inde referans çözümleme adaylarda yok. 41’inde kaynak etiketi incelemeye açık, altısında bağlam belirsiz ve beşinde birden fazla yol var. Olası etiket sorunları yanlış kabul sayısında tutuldu. Ayrıca 1.297 kabulün referans etiketi belirsiz, 4.634 konum BPE’ye yönlendirildi ve 110 konum bölünerek işlendi.

**Ölçüm kapsamı**  
DEV ve P225 geliştirme sırasında tekrar kullanıldı. Bu karşılaştırma aynı verideki değişimi ve paket tutarlılığını ölçer. Yeni metinlerde bağımsız doğruluk veya başka bilgisayarlarda uyumluluk ölçülmedi. Kapalı TEST kullanılmadı.

### Kaynak kodu ve paket bütünlüğü

RC2’ye ait Rust kaynakları, `native/build.cmd`, modeller, kullanım kılavuzu ve lisans bildirimleri **yukarıdaki Windows x64 Rust ZIP’inde** bulunur. GitHub’ın otomatik oluşturduğu **Source code** arşivleri [temel depo kaydını](https://github.com/ozelturktarkan/TurkTokenizer/commit/8e5ffc8affffe284e6a4f23a4d64ad797692b304) içerir. RC2’ye özgü kaynaklar ve derleme için ekli Rust ZIP’ini kullanın.

Paket içindeki `VERSION.json` sürüm bilgilerini, `PACKAGE-MANIFEST.json` dosya özetlerini içerir. Atıflar ve lisanslar için `LICENSE`, `NOTICE`, `THIRD_PARTY_NOTICES.md` ve `licenses` dizinine bakın.

**ZIP SHA-256**  
`515e53c8cfda2e364a444ef3fdb5e38390c1360802be6e5c36401d1dbd63d103`
