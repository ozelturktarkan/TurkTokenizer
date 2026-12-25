# TürkTokenizer

**Türkçe için morfolojik çözümleme ve kayıpsız tokenleştirme.** TürkTokenizer metni kök ve ek adaylarına ayırır, bağlamdan bir çözümleme seçer ve güvenle kabul edemediği bölümlerde BPE kullanır. Kimlik dizisinin tamamından boşlukları ve noktalama işaretleriyle birlikte özgün metni geri oluşturabilirsiniz.

**[Windows x64 için Rust RC2’yi indir](https://github.com/ozelturktarkan/TurkTokenizer/releases/download/v0.2.0-rc.2/TurkTokenizer-v0.2.0-rc.2-windows-x64-rust.zip)** · [SHA-256](https://github.com/ozelturktarkan/TurkTokenizer/releases/download/v0.2.0-rc.2/TurkTokenizer-v0.2.0-rc.2-windows-x64-rust.zip.sha256) · [Sürüm notları](https://github.com/ozelturktarkan/TurkTokenizer/releases/tag/v0.2.0-rc.2) · [P1–P609 deney dizini](experiments/README.md)

## İlk kullanım

**v0.2.0-rc.2** Windows x64 için taşınabilir bir ön sürümdür. Program çevrimdışı çalışır. Python veya Rust derleyicisi kurmanız gerekmez.

1. Yukarıdaki Rust ZIP’ini ve SHA-256 dosyasını aynı klasöre indirin. PowerShell’de `Get-FileHash .\TurkTokenizer-v0.2.0-rc.2-windows-x64-rust.zip -Algorithm SHA256` ile hesapladığınız özeti karşılaştırın.
2. ZIP’in tamamını çıkarın. `bin`, `data` ve `models` klasörlerini birlikte tutun. **DEMO.cmd** dosyasına çift tıklayarak kurulumu doğrulayın ve ilk örneği çalıştırın.
3. Kendi metninizi incelemek için `DEMO.cmd` dosyasının bulunduğu klasörde PowerShell açın.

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

Geri çözüm karşılaştırması `True` döndürmelidir. `route` alanında `MORPH` kabul edilen morfolojik yolu, `BPE` ise bayt tabanlı kodlamayı gösterir. BPE satırında da bir çözümleme önerisi bulunabilir. Geri çözmek için tüm `ids` değerlerini sırayla saklayın.

Toplu işlemlerde `bin\turktokenizer.exe serve` aynı sürece satır başına bir JSON isteği alır. [Komutlar, JSON örnekleri ve derleme](experiments/p607_bagimsiz_rust_rc2/rc2/README.md) · [RC2 Rust kaynakları](experiments/p607_bagimsiz_rust_rc2/rc2/native/src/engine/)

## Bağlam neden önemli?

“Evin o **bölümü**” ifadesinde son ek iyeliği gösterir. “Bu **bölümü** seçin” cümlesinde aynı yazılış belirtili nesne görevindedir. [P370](experiments/p370_evin_o_bolumu_archive/SONUC.md) ve [P398](experiments/p398_bolumu_kismi_sentez_archive/SONUC.md) bu ayrım için tamlayan, niteleyici ve yüklem bağlantılarını inceler.

| Katman | Görevi |
|---|---|
| A1 · Aday üretimi | Olası kökleri, ek sıralarını ve bunlara karşılık gelen kimlik dizilerini üretir. |
| A3 · Bağlamsal seçim | Mevcut adayları bağlam içinde puanlar. |
| A2 · Kabul | Seçilen yolun yeterince güvenilir olup olmadığını değerlendirir. |
| BPE · Geri dönüş | Morfolojik yolla kabul edilmeyen aralıkları geri çözülebilir biçimde kodlar. |

RC2, üç seçici ve bunlara ait kabul kararlarını 21 bağlam adımıyla birleştirir. P21’den gelen **345.127 kimlik** korunur. Bağlam kararı değiştiğinde aynı metnin token dizisi de değişebilir. Verinizi üretirken sürüm bilgisini kaydedin.

## RC1’den RC2’ye ne değişti?

Aynı 1.985 DEV cümlesi ve 512 P225 web cümlesinde **238 ek kabul referansla eşleşti**. Önceki 22.021 doğru kabul korundu. Yanlış kabul sayısı 388’den 150’ye indi.

| 28.450 konum | Doğru kabul | Yanlış kabul | Etiketi belirsiz kabul | BPE | Bölünmüş |
|---|---:|---:|---:|---:|---:|
| [P185](experiments/p571_ortak_motor/SONUC.md) | 21.975 | 415 | 1.297 | 4.653 | 110 |
| [RC1 · P571](experiments/p571_ortak_motor/SONUC.md) | 22.021 | 388 | 1.297 | 4.634 | 110 |
| [RC2 · P607](experiments/p607_bagimsiz_rust_rc2/SONUC.md) | **22.259** | **150** | 1.297 | 4.634 | 110 |

- **Kabul edilen ve etiketi belirli konumlarda** 22.259 / 22.409 çözümleme referansla eşleşti (%99,33). BPE’ye dönen 4.634 konum bu oranın dışında kalır.
- **Tek bir referans dizisiyle ölçülebilen konumlarda** 21.680 / 21.781 token dizisi eşleşti (%99,54). Morfolojik kararın düzelmesi her zaman kimlik dizisini değiştirmez.
- **Temiz kurulumda** aynı Windows makinesinde yeni bir dizine çıkarılan paket, P606 Rust motoruyla 2.497 cümlenin tamamında aynı kararları ve aynı sırada 99.675 kimliği üretti.

DEV ve P225 geliştirme sırasında tekrar kullanıldı. Bu tablo aynı verideki değişimi ve paket tutarlılığını ölçer. [Kalan 150 uyuşmazlık](experiments/p600_genel_kapanis/SONUC.md) · [Ham metin denetimi](experiments/p601_canli_genis/SONUC.md)

## BPE ile karşılaştırmalar

**P609** · RC2, 512 haberin devamını tahmin ederken üç eğitim tohumunda da düz BPE’den daha düşük kayıp verdi. Dağılım dışı sorularda ise sade Qwen BPE kullanan model üç tohumda da daha yüksek doğruluğa ulaştı.

| Ölçüm | RC2 ile | BPE ile | RC2’nin farkı |
|---|---:|---:|---:|
| Haber devamı · bit/bayt ↓ | **3,7918** | 3,8219 | %0,7875 daha düşük kayıp |
| Haber başlangıçları · token sayısı ↓ | **10.463** | 11.527 | %9,2305 daha az token |
| Qwen3 · soru doğruluğu ↑ | %98,8889 | **%99,5926** | −0,7037 yüzde puan |

**Haberlerde** aynı metin başlangıçlarını RC2 ve düz BPE ile ayrı ayrı kodladık. Tahmin kaybındaki fark −0,0301 bit/bayt oldu. %95 belge aralığı −0,0378 ile −0,0227 arasında kaldı. RC2’nin 1.064 daha az token kullanması giriş uzunluğundaki değişimi gösterir. Token sayısından tek başına çalışma hızı çıkarılamaz.

**Sorularda** iki kol da aynı Qwen BPE kimliklerini kullandı. Bir kola RC2’nin seçtiği morfolojik özellikler ve sabit ilişkiler eklendi. 3.600 sentetik soruyu üç tohumda karşılaştırdık. 10.800 kararın 38’inde yalnızca RC2 destekli kol, 114’ünde yalnızca sade kol doğru yanıt verdi.

Her iki veri kümesi de önceki deneylerde kullanıldı. Sonuçlar bu iki görevle sınırlıdır.

[**P609 koşu raporu**](experiments/p609_rust_bpe/SONUC.md) · [Göreve göre hata dağılımı ve yöntem](experiments/p609_rust_bpe/README.md) · [Ölçümler (JSON)](experiments/p609_rust_bpe/olcumler.json)

### Önceki ölçümlerle karşılaştırma

| Deney | Ölçüm | TürkTokenizer katkılı kol | Sade BPE | Fark |
|---|---|---:|---:|---:|
| [P200](experiments/p200_fresh_docs/SONUC.md) | P185, 512 haberde bit/bayt | 3,7931 | 3,8219 | %0,7525 daha düşük kayıp |
| [P129](experiments/P129-20260924/SONUC_OZETI.md) | Qwen3, dağılım dışı soru doğruluğu | %98,9074 | %99,5926 | −0,6852 yüzde puan |

Haberlerde BPE’ye göre kazanç P185’ten RC2’ye **0,0350 yüzde puan** arttı. RC2 ile P185 arasındaki bit/bayt farkının %95 aralığı [−0,0027, +0,0001] sıfırı içeriyor. İki sürüm arasındaki küçük farkın tekrarlanacağı henüz belirsiz. [P129 değerlendirmesi](docs/DEGERLENDIRME-P129.md)

## Deney arşivi

[**P1–P609 dizini**](experiments/README.md) her aşamanın raporuna, koduna ve mevcut ölçüm kayıtlarına bağlantı verir. [Makine tarafından okunabilir dizin](experiments/index.json) dosya yollarını aşamaya göre listeler. P numaraları arasında tasarım kararları, incelemeler ve durdurulan denemeler de bulunur.

| Araştırma konusu | Başlangıç noktası |
|---|---|
| Aday motoru ve sabit sözlük | [P1–P23](experiments/README.md#p1) |
| İlk Rust çekirdeği ve YÖNT | [P69–P119](experiments/README.md#p69) · [P128 uygulama notu](docs/YONT-P128-UYGULAMA-NOTU.md) |
| Morfolojik desenler | [P416 · 1.315 kart ve 62 dal](experiments/p416_ortak_morfolojik_kurallar_archive/KURALLAR.md) · [P417 · bağlam işaretleri](experiments/p417_baglam_isaretleri_archive/ISARETLER.md) |
| Model eğitimi ve güven kapısı | [P561 · A3](experiments/p561_iki_a3_9_3/SONUC.md) · [P562 · A2](experiments/p562_iki_a2_kalibrasyon/SONUC.md) |
| RC2’ye geçiş | [P574–P609](experiments/README.md#p574) · [P608 yayını](experiments/p608_github_rust_rc2/SONUC.md) |

Özgün koşuların veri dosyaları, model ağırlıkları ve yerel ortamları arşivin parçası değildir. Uygulamayı çalıştırmak için sürüm sayfasındaki **Windows x64 Rust ZIP** dosyasını kullanın. Depo kökündeki [native](native/) ve [Python sarmalayıcısı](src/turktokenizer_native/) tarihsel araştırma sürümüne aittir. [P129 kullanım kılavuzu](docs/P129-KULLANIM.md) · [Eski araştırma dalları](ARSIV.md)

## Projenin kökeni ve katkı

TürkTokenizer’in çıkış noktası Tarkan Özel’in 2015 tarihli [Bilim Dili Türkçe](docs/Bilim-Dili-Turkce-Tarkan-Ozel.pdf) çalışmasıdır. Projenin amacı, Türkçenin kök ve ek yapısını dil modellerinde nasıl kullanabileceğimizi açık deneylerle araştırmaktır.

[Gelişim öyküsü](docs/GELISIM.md) · [Ek sözlüğü](eksozlugu.md) · [Formüller ve araştırma soruları](docs/MATEMATIK_FORMULLERI_VE_ARASTIRMA_SORULARI.md) · [Önceki proje yazısı](https://github.com/ozelturktarkan/TurkTokenizer/blob/8e5ffc8affffe284e6a4f23a4d64ad797692b304/README.md)

Bir hata bildirirken örnek cümleyi, beklediğiniz çözümlemeyi, programın çıktısını ve sürüm bilgisini paylaşın. Lütfen örneklerden kişisel bilgileri çıkarın. [Katkı kılavuzu](CONTRIBUTING.md)

**Kurucu ve mimar · Tarkan Özel**

[İletişim](mailto:turktokenizer@cizgiturk.com) · [CizgiTürk](https://www.cizgiturk.com)

Özgün kod ve sarmalayıcı [Apache-2.0](LICENSE) ile paylaşılır. Üçüncü taraf veri ve model varlıkları kendi koşullarına tabidir. Kaynak geçmişinde CC BY-SA ve CC BY-NC-SA kapsamında materyaller de bulunur. [Yazarlar](AUTHORS.md) · [Bildirimler](NOTICE) · [Üçüncü taraf kaynakları](THIRD_PARTY_NOTICES.md)

Bu proje yapay zekâ destekli yazılım ve deney tasarımıyla geliştirilmiştir.
