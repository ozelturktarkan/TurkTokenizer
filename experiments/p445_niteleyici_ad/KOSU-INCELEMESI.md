# P445 · Niteleyicinin bağlandığı ad ve açık kalan okumalar

18 Aralık 2026 · Koşu (yerel kayıt) · 64 karşılaştırma (yerel kayıt) · [İnceleme verisi](kosu_incelemesi.json) · 62 dal (yerel kayıt) · [İnceleme makbuzu](kosu_inceleme_makbuzu.json)

**Ortak arama, yedi doğal ve üç tasarlanmış niteleme örneğinin tamamında önceki önerideki adı buldu ve beklenen çözümleme yolunu korudu.** Diğer üç doğal ve üç tasarlanmış örnekte ad bağı kurmadı. Bu altı örneğin tamamında önerilen zarf ya da yüklem yolu kaldı. Hiçbirinde tek yola inilmedi.

Bu sayılar önceden seçilmiş TRAIN cümleleri ve altı tasarım içindir. Öneriler ajan taslağıdır. Bağımsız doğruluk veya üretime kabul ölçümü yapılmadı.

## Dört koşul neyi değiştirdi?

| Koşul | Doğal baş ve yol | Yanlış baş | Üç doğal karşı örnekte bağ | Tasarımda baş ve yol | Üç tasarım karşı örneğinde bağ |
|---|---:|---:|---:|---:|---:|
| Hemen sağdaki ad | 4/7 | 1 | 1 | 1/3 | 0 |
| Öbek | 7/7 | 0 | 1 | 3/3 | 0 |
| Bağlam ve tüm adaylarda ortak biçim | 3/7 | 0 | 0 | 1/3 | 0 |
| Bağlam ve adayın kendi yolu | 7/7 | 0 | 0 | 3/3 | 0 |

- **Öbek araması** N03’te “bir ifadeyle” ve N06’da parantezden sonraki “bir devalüasyon” başlarını buldu. N07’de “oluşacak toplam 168 milyon dolarlık bir bedeli” içinde baş “toplam”dan “bedeli”ne geçti.
- **Bağlam denetimi** N04’te “öyle alçakça cevap verdim ki” için “cevap” bağlantısını erteledi. Böylece zarf yolu korundu. C01’de “alçakça bir cevap verdim” için sıfat yolu tek kaldı.
- **Adayın kendi yolu** aynı baş aramasıyla, ortak biçim şartının kaçırdığı dört doğal ve iki tasarlanmış sıfat-fiil bağlantısını geri getirdi. Çekimli fiil olasılığının varlığı artık ayrı sıfat-fiil yolunu kendiliğinden engellemiyor.

## Baş ile tekil okuma arasındaki fark

**K15.3** doğal veride 3/3 ve tasarımlarda 1/1 ad bağı kurdu. “Düşmanca hareketi” ile “düşmanca bir ifadeyle” için iki sıfat yolu kaldı. Biri sıfat kökünden, diğeri ad kökünden geliyor. “Düşmanca tavır alan” için tarz zarfı da kalınca üç yol var. N04’te sıfat, zarf ve eşitlik hâli birlikte kaldı. K15.2’nin eylem bağlantısı henüz sınanmadı.

**K16.2** doğal veride 4/4 ve tasarımlarda 2/2 ad bağı kurdu. N05–N08’de “oluşacak” için [P361’in sıfat-fiil önerisi](../p361_olusacak_archive/SONUC.md) tek kaldı. Deneme süzgeci bu dört örnekte eski kaynakta seçilen çekimli fiili eledi. Toplamda on doğal hedefin altısında kaynak yolu korundu. Bu uyuşmazlıkların hiçbiri doğrulanmış etiket düzeltmesi olarak kaydedilmedi.

N09’daki soru ve N10’daki başlıkta “artacak” için üçer yol kaldı. “Honda”nın P21 adayı bulunmadığından N10 başlık sınırının doğal verideki katkısını tek başına ölçemiyor. Dört koşul da bu iki örnekte bağ kurmadı.

## Puanlama dışındaki beş konum

Tam cümle izleri (yerel kayıt) hedefler dışında beş konum daha içeriyor. Son koşul bunların hiçbirinde ad bağlantısı kurmadı. İki olası eksik bağı sonraki sıfat-fiil denetimi için ayrı tutuyoruz.

| Konum | Kayıt ve yorum |
|---|---|
| N05 · 3.268.56/14 | “Önünü açacak uzlaşmacı tavrı” içinde “açacak → tavrı” olası bir bağ. Aradaki “uzlaşmacı”nın iki P21 yolu da adla bitiyor. Kaynak “açacak” için çekimli fiil seçmiş. |
| N06 · 3.317.20/12 | “Yapılacak (veya oluşacak) bir devalüasyon” içinde ikinci sıfat-fiil başa bağlandı. Kaynağın sıfat-fiil seçtiği “yapılacak” aynı başa bağlanmadı. |
| N06 · 9 ve N08 · 0, 6 | “yeterince”, “Böylece” ve “sağlayacaktır” için ek ad bağı çıkmadı. Bunlar puanlanmış karşı örnekler arasında yok. |

İki olası eksik bağ, baştan belirlenen yedi hedefin paydasına sonradan eklenmedi. Yedi hedefteki uyum cümledeki bütün bağların bulunduğu anlamına gelmiyor.

## Ayrı kontroller ve kalan iş

G07, T08, T33 (yerel kayıt) içinde iki uçtaki aday anahtarları **6/6** çiftte korundu. Üç metinde de P445’in aradığı biçim işareti oluşmadı. Altı eski “se” rakibi açık kalıyor. P444’ün tamlayan algoritması yeniden çalıştırılmadı. Üç yazım önerisi ile 52 eski aday eksikliği de ayrı kalıyor.

[P444 sayımına](../p444_rakip_tamlayan/KALAN.md) ve [P438 ölçütüne](../p438_dal_denetimi_archive/YONTEM.md) göre K15.3 ile K16.2 ilk doğrudan kanıtlarını aldı. Birden çok yol, kaynak uyuşmazlıkları ve sınırlı karşı örnekler nedeniyle ikisini de kısmi olarak sınıflandırdım.

| Kanıt durumu | Önce | P445 sonu |
|---|---:|---:|
| Doğrudan sınama bekliyor | 58 | 56 |
| Kısmi kanıt var | 4 | 6 |
| Tam doğrulandı | 0 | 0 |

Bekleyen 56 dalın 20’si yalnız sözdizimi, 25’i hem sözdizimi hem anlam, 11’i yalnız anlam veya gönderge gerektiriyor. Kısmi altı dal da açık. Bu sayılar sözcük sayısını veya gerekli koşu sayısını göstermiyor.

## P446 önerisi

**K15.2’nin tarz zarfı ile K15.3’ün ad nitelemesini aynı 36 konumda karşılaştıralım.** [P345](../p345_sessizce_archive/SONUC.md), [P346](../p346_sizca_archive/SONUC.md), [P347](../p347_ca_roles_archive/SONUC.md) ve [P348](../p348_dusmanca_alcakca_archive/SONUC.md) birlikte 31 zarf, dört sıfat ve bir eşitlik hâli önerisi içeriyor. [P354’te](../p354_attachment_archive/SONUC.md) yeniden incelenen üç konumu birer kez sayalım. İki “hesapsızca” önceki cümleye bağlanıyor. Bunları cümle içi başlardan ayıralım. “Babaca şefkat”te eşitlik yolunu koruyup korumadığımızı da izleyelim.

[Koşu makbuzu](runs/20261218T175505612691Z/receipt.json) doğrulandı. 772 kaynak, 16 paket dosyası, altı çıktı, 24 yapısal sınama ve 64 karşılaştırma satırı denetlendi. P21 kilidi ve eski kayıtlar değişmedi. Deney tekrarlanmadı. Eğitim, kalibrasyon ve kapalı TEST kullanılmadı.
