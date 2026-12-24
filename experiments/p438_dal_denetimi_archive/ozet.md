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
