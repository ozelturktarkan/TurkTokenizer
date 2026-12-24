# P456 · Nesne görevi ve dış hâl koşusunun incelemesi

**Kaynak hedef–eylem çifti aynı 17 konumda 5’ten 12’ye, tek çift 4’ten 9’a çıktı.** Önceki beş çift korundu. Dört ertelemenin tamamı tek çiftle sonuçlandı. Beş konumda önerilen hedef yolu kaynakla uyuşmuyor.

[Koşu sonucu](SONUC.md) · 17 konum (yerel kayıt) · İzler (yerel kayıt) · [İnceleme verisi](kosu_incelemesi.json) · 62 dal (yerel kayıt) · [İnceleme makbuzu](kosu_inceleme_makbuzu.json)

## Kapsam ve ölçüm

P455’te ana sayım dışında kalan 13 öneri ve dört erteleme incelendi. 15 cümle kaydında 14 içerik imzası var. “Bilgisayarı kapatamaz” cümlesinin iki kaydı aynı. İçerik imzası ve başlangıç konumu birlikte sayıldığında 16 konum kalıyor.

| Koşul | Kaynak hedef | Kaynak eylem | Birlikte | Tek çift | Taslak bağ | Erteleme |
|---|---:|---:|---:|---:|---:|---:|
| P455 · 17 | 7 | 13 | 5 | 4 | 8 | 4 |
| Yalnız eylem ve baş güncel · 17 | 7 | 17 | 7 | 4 | 12 | 4 |
| P456 ortak · 17 | 12 | 17 | 12 | 9 | 17 | 0 |
| Önceki 13 öneri | 8 | 13 | 8 | 5 | 13 | 0 |
| Önceki dört erteleme | 4 | 4 | 4 | 4 | 4 | 0 |
| P455 tekrarsız · 16 | 6 | 13 | 5 | 4 | 8 | 4 |
| P456 tekrarsız · 16 | 11 | 16 | 11 | 9 | 16 | 0 |

Birlikte eşleşmede hedefin kaynak anahtarı ile beklenen adresteki eylemin tam kaynak anahtarı önerilerde yer alır. Tek çiftte iki tarafta da birer yol kalır. Taslak bağ, ajanın öngördüğü dış yapıyı, eylemi ve varsa eylem adının sağındaki başı ölçer. **17/17 taslak uyumu kök seçimini veya sol dayanağı doğrulamaz.** Aynı TRAIN belgesindeki geliştirme örnekleri yeniden kullanıldı. Bağımsız değerlendirme yapılmadı.

## Nesne ve ek

- **“Bir olay deseni aramak”** (2.1.5523/19) için P455 yalnız belirtme öneriyordu. P456’da nesne adayı olan öbeğin başı “desen + üçüncü tekil iyelik” olarak kaldı. K04.2 etkinleşti. Başta dış hâl eki yok.
- **“Bir veri kaynağını açın”** (2.1.2596/13 ve 2.1.5605/13) için aynı belirleyiciyle üçüncü tekil iyelikten sonra belirtme korundu. K04.1 ve K04.3 aynı fiziksel yolu destekledi. “Bir” tek başına iki okumayı ayıramıyor.

| Dal | Taslak kapsam | Kaynak hedef yolu | Taslak bağ |
|---|---:|---:|---:|
| K04.1 · Belirtili nesne | 16 | 11 | 16 |
| K04.2 · Yalın iyelikli baş | 1 | 1 | 1 |
| K04.3 · İyelikten sonra belirtme | 9 | 8 | 9 |

Dokuz K04.3 konumu K04.1 içinde. K04.2 için yalnız bir doğal karşı örnek var. Bu sayılar toplanmaz.

## Açılan dört erteleme

| Adres | Bağ | Dayanak |
|---|---|---|
| 2.1.393/6 | geçmişinizi → gösterir | Bütün fiziksel yollar ikinci çoğul iyelik ve belirtmeyle bitiyor. |
| 2.1.5522/11 | hizmetini → kullanarak | “Olay Günlüğü” iç tamlaması sol dayanak sağlıyor. |
| 2.1.5662/9 | temsilini → görmek | “Verilerinin” ile baş arasındaki “görsel bir” geçildi. |
| 2.1.5663/18 | bölümünü → görüntüleyebilirsiniz | “Dosyasının” ile baş arasındaki “yalnızca bir” geçildi. |

Yedi yeni eşleşmenin dördü bu ertelemelerden, biri “deseni”nden, ikisi aynı “bilgisayarı kapatamaz” cümlesinden geldi. Tekrarsız kazanım altı. İki “kapatamaz” kaydında kaynak “kapa- + ettirgen” ile “kapat-” birlikte kaldı. “Dosyalarını” (2.1.5619/5) için üç hedef yolu var. Bu üç konum kaynak çiftine dahil, tek çift sayısının dışında.

## Kaynakla ayrışan beş hedef

1. **İki “olayları”** (2.1.2842/8 ve 2.1.6060/9) için “görüntüleme” eylem adı ve “biçimini” başı bulundu. Eski olumsuz emir önerisi kalktı. Hedefte kuralın çoğul ve belirtme önerisi [P400 incelemesiyle](../p400_olaylari_desen_kontrolu_archive/SONUC.md) uyumlu. Kaynak çoğul ve üçüncü tekil iyelik gösteriyor.
2. **“Bilgileri” ve “nedenleri”** (2.1.5514/7 ve /10) sırasıyla “kaydederken” ve “kullanın” ile eşleşti. İki ayrı yargıda kural belirtmeyi, kaynak üçüncü tekil iyeliği gösteriyor. İki yol da aday kümesinde tutuldu.
3. **“Güvenlik günlüğünü”** (2.1.904/14) için iki okumada da üçüncü tekil iyelik ve belirtme var. Kural doğrudan ad tabanını önerdi. Kaynak sıfattan adlaşma içeriyor. [P349 incelemesi](../p349_yonetici_gunluk_archive/SONUC.md) doğrudan ad tabanını destekliyor.

Önceki incelemelerde ayrıca işaretlenen dört hedef yolu da öneriler arasında. Bunlar iki “olayları”, “günlüğünü” ve [P383](../p383_yalnizca_bir_bolumunu_archive/SONUC.md) ile [P391](../p391_bolumu_bolumunu_sentez_archive/SONUC.md) kayıtlarındaki “bölümünü”. Kaynak etiketlerine değişiklik uygulanmadı.

## Sol dayanak ve koruma

Önceden sol dayanak beklenen 11 ana konumdan 10’unda tam anahtar uydu. “Günlük dosyalarını” için kaynak sıfat, birincil öneri ad. P455’teki “geçmiş verilerini” ve “günlük verilerini” ile birlikte bu üç örnekte kaynak sıfat yalnız alternatif olarak mevcut.

**Ek denetim** sırasında 17 hedef ve P455’in on nesne kontrolündeki tüm sol dayanaklara da bakıldı. 23 önerinin 18’inde kaynak yolu birincil kümede. Yukarıdaki üç farkın yanı sıra 2.1.5531/8 ve 2.1.5537/8 için “belirtmedikçe” sözcüğü “bilgisayarı”nın niteleyicisi kabul edilmiş. Kaynakta bu sözcük zarf-fiil (CONV_DIKCA). Bu iki kayıtta sol dayanak beklenmediği için sorun 10/11 ölçüsünde görünmüyor. Tekrarlanan bu cümlede hedef ve eylem yolları korunsa da bağın gerekçesi açık.

- [P455’teki](../p455_iyelik_belirtme/KOSU-INCELEMESI.md) on nesne bağlantısı ve beş tek hedef korundu. İki ayrı kontrolde başlar uydu ve nesne önerilmedi.
- P454’ün 36 eşleşmesi, 27 tek önerisi ve bir ertelemesi kayıttan denetlendi. 49 kontrol ve iki ek konumda nesne önerisi yok. K19.1 yeniden çalıştırılmadı.
- 1.220 sözcük izinde fiziksel adaylar değişmedi. Ana 17 hedef ve eski on bağlantı dışında yeni nesne önerisi çıkmadı.
- [P438 ölçütleriyle](../p438_dal_denetimi_archive/YONTEM.md) üç K04 dalı zaten kısmi kanıt taşıyordu. 62 dalın 19’u kısmen çözülmüş, 43’ü doğrudan sınama bekliyor. Tam doğrulanmış dal sayısı sıfır.

## P457 önerisi

P455 ve P456’da **beş “verilerini” ve bir “dosyalarını”** için aynı üç yol kaldı. K05.1, K05.2 ve K05.3 ile adın tekilliğini veya çoğulluğunu sahibin sayısından ayrı sınayalım. “Tarihin verilerini” açık tamlayan kontrolü olsun. Altı kaynak anahtarı da çoğul ad ve üçüncü tekil iyelik içeriyor. Diğer iki okuma için tasarlanmış karşı örnekleri doğal kayıtlardan ayrı sayalım. Kanıt eksikse üç aday arasından seçim zorlanmasın. “Belirtmedikçe” yan cümle sınırı ve üç ad–sıfat farkı ayrı izlenmeli.

[Koşu makbuzu](runs/20261218T222331570743Z/receipt.json), 1.138 kaynak, 15 paket dosyası, altı çıktı ve 51 yapay sınama kaydı doğrulandı. Koşu tekrarlanmadı. P457 başlatılmadı. P21 ve üretim korundu. Eğitim, kalibrasyon ve kapalı TEST kullanılmadı.
