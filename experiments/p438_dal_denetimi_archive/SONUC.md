# P438 · Ortak kuralların kanıt durumu

18 Aralık 2026 · [İnceleme](DALLAR.md) · [62 dalın gerekçeleri](DALLAR.md) · Tablo (yerel kayıt) · [Yöntem](YONTEM.md) · [Makbuz](receipt.json)

**62 dalın tamamı incelendi. Hiçbiri için uçtan uca otomatik çözüm doğrulanamadı.** Dört dalda kısmi kanıt var. Kalan 58 dalda doğrudan dal sınaması saptanmadı. Bu sonuç, mevcut sistemin bu örneklerde hiç doğru okuma yapmadığı anlamına gelmez.

| Karar | Dal | Kayıtların gösterdiği |
|---|---:|---|
| Doğrulanmış | 0 | Tüm koşulların otomatik çıkarıldığı, doğru okumanın veya ilişkinin korunduğu ve rakiplerin sınandığı gösterilemedi. |
| Kısmen çözülmüş | 4 | İki dalda doğal metin üzerinde koşullu karşılaştırma, iki dalda yalnız tasarlanmış örnekler var. |
| Çözülmemiş | 22 | Yedi dal bir, on beş dal iki sözdizimsel bağ bekliyor. |
| Anlam veya gönderge gerekiyor | 36 | Sahibin kimliği, eylemin gerçekleşmesi veya ortak anlam gibi bilgiler gerekiyor. Bunların 25’inde sözdizimi koşulu da var. |

Dört satır birbirini dışlıyor. **Tam olarak doğrulanmayı bekleyen 62 dal var.** P417’deki sıfır, daha önce ele alınan sözcüklerin inceleme kuyruğuna ait. P437’nin tamamladığı iş eğitim öncesi kayıt denetimiydi. Kural kapsamı ve yeni veride başarı ayrıca ölçülmeli.

## Kısmi kanıtın sınırı

| Dal | Ne gösterildi | Açık sorun |
|---|---|---|
| [K03.1 · İlgi ekli tamlayan](DALLAR.md#K03-1) | P418’deki beş koşullu örnek P419 RF’deki 22 örneğin içinde. | Hangi başın gerçekten bağlandığı kesinleşmedi. |
| [K03.2 · İyelikli tamlanan](DALLAR.md#K03-2) | Aynı 22 bağın diğer ucunda da önceki anahtar korundu. | İyelikli baş yanlış tamlayana bağlanabilir. |
| [K04.2 · Yalın iyelikli baş](DALLAR.md#K04-2) | P418 yapay sınaması geçti. P421’de A ve B için bağ varsayılınca beklenen yollar kaldı. | “Benim suç duyurum”da üçüncü kişi koşulu birinci tekil iyeliği eledi. |
| [K05.4 · Çoğul ad ve ilgi](DALLAR.md#K05-4) | P418’de çoğul ve ilgi zinciri yapay örnekte denetlendi. | P418 ve P419’un doğal hedeflerinde etkinleşmedi. |

[P419](../p419_bas_ve_fiilimsi/KOSU-INCELEMESI.md) RF seçeneğinde 101 hedefin 22’si koşullu, 35’i engelli, 44’ü bağsız kaldı. Destekli hedef sayısı sıfır. İki yönü, önceki beşi veya farklı seçeneklerdeki tekrarları toplayarak başarı sayısı üretmedik. [P421](../p421_yanlis_askiya_alma/KOSU-INCELEMESI.md) A’da bağlantının daha önce askıya alınması ile aday çiftinin koşullu karşılaştırmadan geçmesi farklı bulgular.

[P435](../p435_train_aday_denetimi/KOSU-INCELEMESI.md) kapsamındaki 332 karşılaştırılabilir bağın 40’ında iki öneri de kaynakla uyuştuğu hâlde öneri çifti tamlama koşulunu birlikte sağlamadı. Koşulu zorlamak en az bir ucu bozardı. [P436](../p436_gorulmeyen_bicimler/KOSU-INCELEMESI.md) dar kesitinde 223 konumun 18’inde öneri ve kaynak farklıydı. Bu ölçümler farklı sorulara ait. Dal doğruluğu hesabına katılmadı.

## Öncelik

**P439 için ilk öneri K04.2’de kişi uyumunu denetlemek.** “Benim suç duyurum” örneğinde doğru yolun hangi aşamada elendiğini ayır. Tamlayan kişisi belirliyken birinci ve ikinci kişiyi korumayı, üçüncü kişideki doğru örnekleri korumayı ve belirtme hâlli nesneleri yanlış bağlamamayı birlikte sına. Yanlış elenen doğru yolları, yanlış kabulü ve kararsız kalanları ayrı say. Doğru yol ilk aday kümesinde yoksa aday eksikliği olarak kaydet.

Ayrıca üç yazım önerisi ile 52 eski aday eksikliği ayrı kontroller olarak korundu. Eğitim, kalibrasyon ve üretim değişikliği yapılmadı. Bu arşivdeki kararlar geliştirme kayıtlarına dayanan ajan değerlendirmesidir.

## 19 aile

| Aile | Dal | Doğrulanmış | Kısmen | Çözülmemiş | Anlam gerekli |
|---|---:|---:|---:|---:|---:|
| [K01 · Sözcük türü ve derece](DALLAR.md#K01-1) | 3 | 0 | 0 | 1 | 2 |
| [K02 · Kişi ve kurum adları](DALLAR.md#K02-1) | 2 | 0 | 0 | 0 | 2 |
| [K03 · Tamlayan ve tamlanan](DALLAR.md#K03-1) | 3 | 0 | 2 | 0 | 1 |
| [K04 · İyelik ve belirtme hâli](DALLAR.md#K04-1) | 3 | 0 | 1 | 1 | 1 |
| [K05 · Adın sayısı ve iyelik kişisi](DALLAR.md#K05-1) | 5 | 0 | 1 | 0 | 4 |
| [K06 · Bütün ve parça](DALLAR.md#K06-1) | 2 | 0 | 0 | 1 | 1 |
| [K07 · Araç adı, düğme ve komut](DALLAR.md#K07-1) | 4 | 0 | 0 | 2 | 2 |
| [K08 · Eylem adı ve olumsuz emir](DALLAR.md#K08-1) | 4 | 0 | 0 | 3 | 1 |
| [K09 · Kip, kişi ve ad yüklemi](DALLAR.md#K09-1) | 5 | 0 | 0 | 2 | 3 |
| [K10 · Birleşik eylem ve zorunluluk](DALLAR.md#K10-1) | 2 | 0 | 0 | 0 | 2 |
| [K11 · Geniş zaman ikilemesi](DALLAR.md#K11-1) | 2 | 0 | 0 | 2 | 0 |
| [K12 · -ken ve geniş zaman](DALLAR.md#K12-1) | 2 | 0 | 0 | 1 | 1 |
| [K13 · Zaman sınırı, ayrılma ve olumsuz zarf-fiil](DALLAR.md#K13-1) | 6 | 0 | 0 | 1 | 5 |
| [K14 · -ıp / -ip ve eş biçimli ad](DALLAR.md#K14-1) | 2 | 0 | 0 | 1 | 1 |
| [K15 · Yoksunluk ve -CA](DALLAR.md#K15-1) | 4 | 0 | 0 | 2 | 2 |
| [K16 · Gelecek zaman ve sıfat-fiil](DALLAR.md#K16-1) | 4 | 0 | 0 | 2 | 2 |
| [K17 · Çatı ve eyleyen](DALLAR.md#K17-1) | 3 | 0 | 0 | 0 | 3 |
| [K18 · Kapsam, eşgüdüm ve eksilti](DALLAR.md#K18-1) | 3 | 0 | 0 | 3 | 0 |
| [K19 · Kök ve üretken türetim](DALLAR.md#K19-1) | 3 | 0 | 0 | 0 | 3 |
| **Toplam** | **62** | **0** | **4** | **22** | **36** |

## Henüz doğrudan sınanmamış, tek sözdizimi koşullu dallar

Biçim koşulları sağlanabilirse aşağıdaki yedi dal için beş farklı bağ gerekiyor. Aynı bağın iki dalı desteklemesi iki ayrı doğrulama sayılmaz.

| Bağ | Dallar | Aranacak kanıt |
|---|---|---|
| İşlem adı bağı | K08.4 | Paralel işlem adlarıyla adlaşmış fiilin nesnesini ve başlık yerini karşılaştır. |
| Ortak zaman sınırı | K11.1, K11.2 | Çiftin bağlı olduğu ana olay ile zaman ilişkisini ve tümce ayrımını belirle. |
| Eylemler arası bağ | K13.6 | Zarf-fiilin bağlanabileceği yakın ve uzak yüklemleri öbek sınırlarıyla karşılaştır. |
| Eylemin tarzı | K15.2 | Tarz sözünün bağlı olduğu yerel fiili ve nitelenebilecek adları karşılaştır. |
| Nitelik bir ada bağlı | K15.3, K16.2 | Niteleyici ile ad başı arasında kapsam ve bağ uyumu ara. |
