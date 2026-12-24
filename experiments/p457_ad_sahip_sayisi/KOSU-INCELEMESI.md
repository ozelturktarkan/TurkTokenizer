# P457 · Adın ve sahibin sayısı koşusunun incelemesi

**Altı doğal konumda da ortak kural üç yolu korudu. Hiçbirinde tek yol seçemedi.** Kaynak yolunun altı kümede de bulunması, doğru yolu ayırma başarısı olarak sayılmadı. Açık tamlayan kontrolünde “tarihin” sözcüğünün ilgi okuması üç yolu bire indirdi.

[Koşu sonucu](SONUC.md) · Konum tablosu (yerel kayıt) · İzler (yerel kayıt) · [İnceleme verisi](kosu_incelemesi.json) · 62 dal (yerel kayıt) · [İnceleme makbuzu](kosu_inceleme_makbuzu.json)

## Altı doğal konum

Beş “verilerini” ve bir “dosyalarını” beş cümle kaydından geliyor. Kaynak altısında da çoğul ad, üçüncü tekil iyelik ve belirtme içeriyor. Adın çoğulluğunu ya da sahibin sayısını doğrudan belirleyen bir işaret bu kuralla bulunmadı.

| Koşul | Kaynak yolu içeride | Tek kaynak yolu | Çoklu | Toplam yol |
|---|---:|---:|---:|---:|
| Biçim | 6 | 0 | 6 | 18 |
| Yalnız ad sayısı | 6 | 0 | 6 | 18 |
| Yalnız sahip sayısı | 6 | 0 | 6 | 18 |
| Ortak | 6 | 0 | 6 | 18 |
| Ayrı tamlama varsayımı | 6 | 3 | 3 | 12 |

**Üç seçimin dayanağı tek kayıt.** 2.1.5620/16, 2.1.5623/5 ve 2.1.5644/4 adreslerindeki “performans verilerini” için ayrı varsayım K05.1’i seçti. Üçünde de dayanak 2.1.5662/6 adresindeki “performans verilerinin” oldu. Bu kayıtta da üç sayı okuması P21 adayları arasında. Dış hâlin belirtmeden ilgiye değişmesi ad çiftinin tekrarını gösteriyor. Sahip sayısını ayrıca kanıtlamıyor. Bu üç sonuç ana ölçümden ayrı tutuldu.

| Kalan üç konum | Sol sözcüğün durumu |
|---|---|
| 2.1.5619/5 · günlük dosyalarını | Kaynak sıfat, önceki birincil öneri ad |
| 2.1.5619/9 · geçmiş verilerini | Kaynak sıfat, önceki birincil öneri ad |
| 2.1.5662/20 · günlük verilerini | Kaynak sıfat, önceki birincil öneri ad |

Üçünde de sıfat yolu P456’da alternatif olarak mevcut. P457, ad ve sıfat birlikte mümkünken tamlama tercihini kullanmadı. “Günlük dosyası” başka hâllerde de görülüyor. Tercihin uygulanmamasını tekrar yokluğu diye yorumlamamak gerekir.

## “Tarihin verilerini” kontrolü

2.1.2466/7 için donmuş adaylardan üç sayı yolu yeniden ayrıldı. Tamlayan kapalıyken üçü de kaldı. “Tarihin” sözcüğünde “tarih + ilgi” kabul edildiğinde tekil uyumla bağdaşan tek yol K05.1 oldu. Adın çoğulluğuna ilişkin ayrı bir işaret yok. Bu yüzden sonuç **koşullu tek seçim** olarak kaydedildi. “Tarihin” için ikinci tekil iyelik taşıyan iki başka okuma da fiziksel kümede duruyor.

## Yapay bağlamlar ve dal durumu

Aynı altı hedef kümesinin her birinde sol taraftaki iki işaret değiştirildi. Aşağıdaki denetimler tasarlanmış adaylarla yapıldı. Doğal ölçüme eklenmedi.

| Dal | Ad / iyelik | Sol işaretler | Yapay uyum | Doğal kaynak sayısı | Doğal çift kanıt |
|---|---|---|---:|---:|---:|
| K05.1 | Çoğul / tekil | onun + çeşitli | 6/6 | 6 | 0 |
| K05.2 | Çoğul / çoğul | onların + çeşitli | 6/6 | 0 | 0 |
| K05.3 | Tekil / çoğul | onların + tek | 6/6 | 0 | 0 |

“Onların” tek başına K05.2 ile K05.3’ü açık tuttu. “Çeşitli” tek başına K05.1 ile K05.2’yi açık tuttu. İkisi birlikte K05.2’ye indi. Bu sonuç, verilen işaretlerin ayrı işlendiğini gösteriyor. K05.2 ve K05.3 için doğal olumlu örnek yok.

[P438 ölçütlerine](../p438_dal_denetimi_archive/YONTEM.md) göre üç dal da başarılı yapay sınamalarla kısmi kanıt aldı. **62 dalın 22’si kısmen çözülmüş, 40’ı doğrudan sınama bekliyor.** Açık dalların 12’sinde yalnız sözdizimi, 20’sinde sözdizimi ile anlam veya gönderge birlikte, sekizinde yalnız anlam veya gönderge gerekiyor. Tam doğrulanmış dal sayısı sıfır.

## Koruma

- 1.220 sözcüğün fiziksel adayları [P456](../p456_nesne_hali/KOSU-INCELEMESI.md) ile aynı. Ana altı hedef ve ayrı kontrol dışında yeni bir üçlü yok. 53 ayrı kontrol adresinde beklenmeyen öneri çıkmadı.
- Önceki 12 kaynak çifti, dokuz tek çift ve dört açılmış erteleme kayıttan kontrol edildi. İki “belirtmedikçe” kaydı aynı cümlenin tekrarı. Sol komşunun zarf-fiil olduğu hâlde niteleyici sayılması açık kaldı.
- [Koşu makbuzu](runs/20261220T105547393363Z/receipt.json), 1.165 kaynak, 15 paket dosyası, altı çıktı ve 43 birim sınaması doğrulandı. 18 ayrı yapay bağlam da konum ve aday anahtarı düzeyinde kontrol edildi. Deney tekrarlanmadı.
- Aynı TRAIN belgesinden geliştirme kayıtları kullanıldı. Bağımsız değerlendirme yapılmadı. P21, kaynak etiketleri ve üretim korundu. Eğitim, kalibrasyon ve kapalı TEST yok.

## P458 önerisi

K03.3’te belirtisiz ad tamlamasını sınayalım. Mevcut 84 kayıtta ilgili dört sözcük çifti on cümlede 17 kez yan yana geliyor. Bunların 15’i ana karşılaştırmaya, P455’te ayrılmış ikisi kontrole uygun.

| Sözcük çifti | Ana | Ayrı kontrol |
|---|---:|---:|
| günlük + dosya | 10 | 0 |
| performans + veri | 3 | 1 |
| günlük + veri | 1 | 1 |
| geçmiş + veri | 1 | 0 |

2.1.5662/6 “performans verilerinin” ile 2.1.379/5 “günlük verileri kaynağına” ana sayım dışında kalsın. İlkinde tek dayanağın etkisini, ikincisinde başın nerede bittiğini kontrol edelim. Açık ilgi karşılaştırması için “tarihin verilerini” de ayrıca koruyalım. Birinci sözcüğün ad veya sıfat oluşu, sağdaki başın iyeliği ve sahibin sayısı ayrı ölçülsün. Bunlar önerilen inceleme adresleridir. P458 başlatılmadı.
