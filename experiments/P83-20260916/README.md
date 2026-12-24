# P83 — Dinamik ek paketi araştırma prototipi

Tam sonuç: [REPORT.md](REPORT.md). Makine özeti: [summary.json](summary.json).

P83, P82'nin seçtiği fiziksel ek zincirini geri açılabilir bir dinamik kimliğe paketler. Kök ayrı kalır. Küçük model deneyinde ek paketi tek ana model konumuna dönüştürülür. Bu bir genel LLM tokenizer eklentisi değildir; yapılandırılmış girdiyi okuyacak model bileşeni gerekir.

## Rust kodlayıcıyı kullanma

PowerShell 7, proje dışına paket/model kopyalamadan:

~~~powershell
$taskExe = 'V:\TurkTokenizer\Deneyler\P83-20260916\bin\template.exe'
$taskData = 'V:\TurkTokenizer\Deneyler\P81-20260916\data'
$taskKinds = 'V:\TurkTokenizer\Deneyler\P83-20260916\data\kinds.bin'
'{"op":"encode","text":"evlerimizden"}' | & $taskExe $taskData $taskKinds | Out-String
~~~

Sonuçta positions=2 ve p82_positions=4 bulunur. wire, ikili P83 paketinin hex gösterimidir. Aynı sürümde bu örneği geri açma:

~~~powershell
'{"op":"decode","wire":"50383354504c31000200f1fa0c01081f696b5a1bbed902"}' | & $taskExe $taskData $taskKinds | Out-String
~~~

Yanıt: evlerimizden.

Uygulama standart girdiden her satırda bir JSON isteği alır ve her isteğe bir JSON yanıtı verir. Tek süreçte tekrar kullanım, aynı aday önbelleğini korur.

İşlemler:

- encode + text: P82 ile çözümle, dinamik paketi ve konum sayısını üret.
- decode + wire: Paketi eski ID'lere ve UTF-8 metne aç.
- pack + ids: Önceden üretilmiş P82 ID dizisini paketle.
- unpack + wire: P82 ID dizisini geri ver.
- analyze + text: Değişmeyen P82 tam analizini ve P83 paketini birlikte ver.

Rust kodlayıcı Python çağırmaz. Üç argüman dosya bağımlılığı: exe, P81 model dizini, P83 kinds.bin. P81/data dosyalarını silmeyin/değiştirmeyin. Sinir ağı sınıflandırıcısı ayrı bir NumPy deney aracıdır; bu exe sınıflandırıcıyı veya üretken dil modelini içermez.

## Kimlik ve kayıpsızlık sözleşmesi

T0=1, Tnext=(T<<19)|(atomID+1). AtomID, donmuş fiziksel AFFIX kimliğidir; bu kimlik kural kaydını, morfemi ve yüzey biçimini belirler. Kök×ek birleşim tablosu oluşturulmaz. Sayı değişken uzunluklu little-endian bayt dizisiyle taşınır; 64 bit sınırı dayatılmaz.

Paket sürüm başlığı P83TPL1 + NUL. Ardından ULEB128 blok sayısı gelir. Etiket 0 sıradan ID, etiket 1 ek zinciri baytlarını belirtir. Paket biçimi kanoniktir; gereksiz sıfırlar, bozuk uzunluklar, geçersiz etiketler ve türü yanlış atomlar reddedilir.

Paket, donmuş atom sözlüğüne bağlıdır; tek başına herhangi bir sözlük olmadan Türkçe metin üretme iddiası yok. Eski input_ids ile yeni wire/positions arayüzleri farklıdır. İkili dosya boyutu, ana model konum sayısı ve hex gösterim boyutu ayrı ölçülür.

data/semantic-registry.json ve semantic-u16.bin, fiziksel ek kimliklerini 752 adet (record_id,morpheme_id) atomuna bağlar. Küçük model fiziksel ve semantik ek vektörlerini sırayla işler. Aynı morfolojik yapının farklı yazılı biçimleri ortak semantik bilgi kullanabilir; fiziksel kimlikler kayıpsızlığı korur.

## Kod ve tekrar üretim

- src/packet.rs: kayıpsız Rust biçimi ve sınır testleri.
- src/main.rs: P82 Rust kitaplığıyla JSONL uygulaması.
- scripts/prepare.py: salt okunur kaynaklardan tür/semantik tabloları ve konum ölçümleri.
- scripts/neural.py: küçük model, gradyan kontrolleri.
- scripts/train.py ve run.py: sabit protokolle üç tohum/dört kol.
- scripts/validate.py, integration.py: kodlayıcı kontrolleri.
- scripts/benchmark.py, e2e.py: kodlayıcı ve toplam araştırma hattı ölçümleri.
- scripts/summarize.py, report.py: güven aralıkları, model yeniden yükleme ve rapor.
- models/: yaklaşık eşit matris bütçesinde son 12 model; sabit adım olasılıkları results/neural-*.json içinde.
- pre-training-freeze.json: eğitim öncesi kaynak/veri/protokol özetleri.
- release-receipt.json: kapanış dosya özetleri.

build.ps1, aynı derleyiciyle mevcut P82 rlib dosyasını kullanır ve bin/template-rebuilt.exe üretir. P82'yi veya teslim edilen template.exe dosyasını değiştirmez.

Ölçüm betikleri sonuç dosyalarını özel oluşturma moduyla açar; mühürlü deney klasöründe tekrar çalıştırmayın. Tam tekrar için aynı Deneyler üst dizininde yeni bir klasör, scripts/src/data/results/models/tmp/bin alt klasörleri ve aynı kaynak betikleri kullanın. Ortak P80/P81/P82 bağımlılıklarını kopyalamadan okuyun. Sıra: derleme (bin/template.exe), prepare.py, validate.py, run.py, summarize.py, benchmark.py, e2e.py, integration.py, diagnostics.py, routes.py, environment.py, report.py. Eski sonuçların üzerine yazmayın.

## Sonucun sınırı

2.084/2.084 kayıpsız geri dönüş geçti. Konum tasarrufu panelde %8,66; BPE'nin altında değil. Ek iç yapısını okuyan modelin yalnız paket kimliğine göre güvenilir başarı üstünlüğü gösterilmedi. Değerlendirme daha önce görülmüş geliştirme verisidir. Kapalı TEST kullanılmadı. Tam sözlük embedding/softmax, GPU belleği, üretken model ve KV önbelleği ölçülmedi.
