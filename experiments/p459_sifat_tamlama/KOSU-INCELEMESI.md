# P459 · Sıfat nitelemesi ve belirtisiz ad tamlaması

**Ortak kural 19 konumda altı öneri verdi.** Altısında da sol tür ve sol çözümleme kaynakla uyuştu. İki sözcüğün kaynak çözümlemeleri dört öneride birlikte kaldı. Bunlardan ikisi tek çifte indi. Diğer 13 konumda karar ertelendi.

**Geniş kuralın dokuz ek önerisinin tamamı tek bir dayanağa duyarlı.** Geniş kuralın sonucunu ana sonuçtan ayrı tutuyorum. “Günlük olarak” cümlesini çıkarınca on öneri değişiyor. Aynı sözcüğün sıklık ve teknik kayıt anlamları arasında kanıt aktarımı ayrıca sınanmalı.

[Koşu sonucu](SONUC.md) · 19 konum (yerel kayıt) · İzler (yerel kayıt) · Karşılaştırma (yerel kayıt) · [İnceleme verisi](kosu_incelemesi.json) · 62 dal (yerel kayıt) · [İnceleme makbuzu](kosu_inceleme_makbuzu.json)

## Tür, çözümleme ve öbek ilişkisi

14 cümledeki 19 konumun 15’inde sol kaynak anahtarı sıfat, dördünde ad. Tür uyumu soldaki son türü ölçüyor. Çift uyumu için iki kaynak anahtarı da öneride bulunmalı. Tek çiftte iki tarafta da yalnız birer yol kalmalı. Sözcük etiketleri gerçek öbek ilişkisini bağımsız olarak doğrulamıyor.

| Koşul | Öneri | Erteleme | Sol tür uyumu | Tür farkı | Sağ yol uyumu | Çift uyumu | Tek çift |
|---|---:|---:|---:|---:|---:|---:|---:|
| Her konumda sıfat varsay | 19 | 0 | 15 | 4 | 17 | 15 | 2 |
| Her konumda ad varsay | 19 | 0 | 4 | 15 | 17 | 2 | 2 |
| Yerel derece | 1 | 18 | 1 | 0 | 1 | 1 | 1 |
| Ortak kural | 6 | 13 | 6 | 0 | 4 | 4 | 2 |
| Geniş karşılaştırma | 15 | 4 | 15 | 0 | 13 | 13 | 4 |

Yerelden ortak kurala geçince beş sol tür ve üç çift uyumu eklendi. Geniş koşul dokuz sol tür ve dokuz çift uyumu daha getirdi. İki geçişte de önceki tür ve çift uyumları korundu. Geniş koşulda tek çifte inen iki ek örnek “günlük dosyasının” ve “Birden çok günlük dosyasında”.

| Grup | Konum | Ortak öneri | Ortak çift | Ortak erteleme | Geniş öneri | Geniş çift | Geniş erteleme |
|---|---:|---:|---:|---:|---:|---:|---:|
| P458 ana ertelemeleri | 12 | 2 | 2 | 10 | 10 | 10 | 2 |
| Ek örnekler | 7 | 4 | 2 | 3 | 5 | 3 | 2 |

### Altı ortak karar

- **“En son sürümünde”** (2.1.6109/4) için “en” zarfı doğrudan sıfat okumasını destekledi. İki tarafta da tek kaynak yolu kaldı.
- **“Günlük dosyalarını veya günlük verilerini”** (2.1.5662/17 ve /20) için eşgüdüm ve “günlük olarak” kullanımı K01.1’i destekledi. İki başta da üçer sayı ve iyelik yolu kaldı. Sözcük türü seçimi sayı belirsizliğini çözmedi.
- **“Güvenlik günlüğünde”** (2.1.2003/9) iki ayrı belirtme örneğinden destek aldı. K03.3 tek kaynak çiftine indi. **İki “güvenlik günlüğünü”** (2.1.6636/1 ve 2.1.904/14) aynı bulunma örneğine dayandı. İkisinde de sol yalın ad ve başın üçüncü tekil iyeliği ile belirtme hâli kaynakla uyumlu. Başın tabanı farklı.

[Kaynak incelemesinde](../p316_gunluk_archive/SONUC.md) 2.1.6636/1 için “gün + lük”, 2.1.904/14 için sıfır ekle adlaşan “günlük” sıfatı korunmuştu. [P349](../p349_yonetici_gunluk_archive/SONUC.md) kayıt anlamında doğrudan “günlük” adını önerdi. Üç başta da ortak öneri P349 ile uyuştu. İki farklı kaynak yolu fiziksel adaylarda mevcut. P458’in doğrudan ad başı koşulu bu iki yolu dışarıda bırakıyor. İki farkı çift uyumu sayısına eklemedim. Yeni A1 eksikliği yok.

## Tek bir cümle çıkarılınca

Koşuda kayıtlı duyarlılık (yerel kayıt) aynı cümlenin farklı sözcük adreslerini birlikte ele alıyor. Aşağıda her dayanak cümlesi için değişen hedefler birer kez sayıldı.

| Çıkarılan dış cümle | Ortak | Geniş | Hangi kararı etkiliyor? |
|---|---:|---:|---|
| 2.1.393 · “günlük olarak” | 2 | 10 | Sıklık örneği ile teknik öbekler arasında taşınan sıfat kanıtı |
| 2.1.5662 · “günlük dosyalarını veya günlük verilerini” | 0 | 8 | Farklı bir başla kullanım |
| 2.1.2003 · “Güvenlik günlüğünde” | 2 | 2 | İki belirtme örneğinin farklı hâl dayanağı |
| 2.1.6109 · “en son sürümünde” | 0 | 1 | “eski sürümlerinde” için başka sıfatın derecelendirilmesi |

Geniş koşulda 2.1.5662’ye duyarlı sekiz konumun tümü 2.1.393’e de duyarlı. Satırlar toplanamaz. Benzersiz duyarlı konum sayısı ortakta **4/6**, genişte **13/15**. Her iki koşulda da tek tek dış cümle çıkarmalarından etkilenmeyen iki karar “Güvenlik günlüğünde” ve “en son sürümünde”. Bu kontrol, bütün dayanakları birden çıkarma veya bağımsız belge sınaması yapmıyor.

Ortak kuralın 13 ertelemesinden sekiz “günlük + dosya” ve bir “eski + sürüm” geniş koşulda öneriye dönüştü. [P458’deki](../p458_belirtisiz_tamlama/KOSU-INCELEMESI.md) tekrar varsayımı da dokuz öneri getirmişti. Adreslerin sekizi ortak. P458’deki dokuz “günlük + dosya” ad önerisinin dokuzu da P459’un geniş karşılaştırmasında kaynak sıfatla uyuşuyor. Bunların biri P459 ortak kuralında zaten seçildi.

### Geniş koşulda da ertelenen dört konum

| Baş adresi | Öbek | Açık kalan soru |
|---|---|---|
| 2.1.395/11 | en çok bir yıllık geçmişini | Ölçü öbeğinin kapsamı ne? Kaynak “yıllık” için yalın ad seçmiş. |
| 2.1.5663/3 | Tek bir günlük dosyasında | “Tek bir” dosyanın sayısını mı, “bir günlük” süreyi mi belirliyor? |
| 2.1.5604/5 | tek başına modda | Kalıp ifadenin sınırı “modda” ile nasıl birleşiyor? |
| 2.1.5619/9 | geçmiş verilerini | Doğrudan sıfat, sıfat-fiil ve ad arasında hangi bağlam ayrım sağlıyor? |

İlk iki kayıtta “bir” için belirleyici (DET) ve sayı (NUM) adayları var. Kaynak ikisinde de DET seçmiş. Koşu, sayı adayının bulunmasıyla her iki öbeği de ölçü olasılığı nedeniyle erteledi. “Tek bir günlük dosyasında” ile “Birden çok günlük dosyasında” karşılaştırması dosya sayısını destekliyor. “En çok bir yıllık geçmişini” için süre okuması ayrıca değerlendirilmeli. Bunlar inceleme önerisidir.

## Koruma ve dal durumu

- P458’in üç “performans verilerini” eşleşmesi, 22 ek önerisi ve hedef dışındaki bütün kararları korundu. İki dış başın kapsamı ve kaynak yolu uydu. “Tarihin verilerini” açık ilgi olarak ayrı kaldı.
- Altı eski sayı üçlüsünün tamamı fiziksel adaylarda duruyor. Dördü ortak öneride üç yolu birlikte korudu. 2.1.5619/5 ve /9 ertelendi. Sıfat adayı olmayan altı rakip, iki “belirtmedikçe” sınır kaydı ve 51 eski kontrol ana gruba alınmadı. P416’nın üç yazım ve 52 eski aday eksikliği de ayrı.
- [P438 ölçütlerine](../p438_dal_denetimi_archive/YONTEM.md) göre K01.1 üç doğal ortak öneride iki kaynak yolunu da korudu ve **kısmen çözülmüş** düzeyine geçti. K03.3 kısmi düzeyini korudu. “En” işaretinin kullanılması K01.2’nin baştan sona sınandığı anlamına gelmiyor.
- **62 dalın 24’ü kısmi kanıt aldı, 38’i doğrudan sınama bekliyor.** Bekleyen 11 dal yalnız sözdizimi, 19 dal sözdizimiyle anlam veya gönderge, sekiz dal yalnız anlam veya gönderge gerektiriyor. Tam doğrulanmış dal sayısı sıfır.

## P460 önerisi

Aynı 19 konumu koruyarak yedi cümledeki **10 “günlük + dosya” ve bir “günlük + veri”** öbeğini birlikte inceleyelim. Diğer sekiz konumu karşılaştırma grubu olarak izleyelim. “Günlük olarak” sıklık bildiriyor. “Günlükleri veya bir veri kaynağını açın” ve “günlüklerden veya veri kaynağından” kullanımlarında teknik kayıt adı var (2.1.2596 ve 2.1.5605). Bu iki çok benzer cümleyi ayrı ayrı ve birlikte dışarıda tutarak dayanakların etkisini ölçelim. Zaman bildiren bir kullanımın teknik bağlama taşınmasını, adın baş olduğu örneklerden soldaki türün otomatik atanmasını ve “bir” sözcüğünün kapsamını birlikte sınayalım. Altı ortak önerinin korunmasını ve geniş koşuldaki dokuz ek önerinin dayanaklarını ayrı izleyelim.

[Koşu makbuzu](runs/20261220T114001970992Z/receipt.json), 1.222 kaynak, 15 paket dosyası, altı çıktı, 45 yapay sınama kaydı ve 1.220 sözcük izi doğrulandı. Bu inceleme aynı TRAIN belgesindeki geliştirme kayıtlarına dayanıyor. Kayıtlara yeni etiket uygulanmadı. P459 tekrarlanmadı, P460 başlatılmadı. P21 ve üretim korundu. Eğitim, kalibrasyon ve kapalı TEST yok.
