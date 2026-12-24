# P548 · -DIK ad ve sıfat-fiil karşılaştırması

[Başlatıcı](BASLAT.cmd) · [Plan](plan.json) · [Durum](status.json) · [P547 incelemesi](../p547_uc_desen_train/KOSU-INCELEMESI.md)

Bu klasördeki **BASLAT.cmd** dosyasını çalıştır. Yerel Python ortamını ve CPU’yu kullanır. Günlük, runs altındaki koşu dizininde run.log dosyasına yazılır. Durum iki dizinde de status.json içindedir. Tamamlandığında SONUC.md ve ETIKETLER.md oluşur. Hazırlık değişmediyse kapanmış öneriler makbuzlarından doğrulanarak yeniden kullanılabilir.

## Adayları ilk tercihten bağımsız bulma

P543 A’nın P544’te saklanmış puanları okunur. Ağırlıklar yüklenmez, model eğitilmez ve yeniden puanlama yapılmaz. P543 kararları ve P544’teki adaylar birebir karşılaştırılır. Birincil rol assessment (7.053 konum), yardımcı roller fit (6.754) ve threshold (7.120). Bu üç rol önceki deneylerde görüldü.

1. İlk seçim hangi türde olursa olsun her havuzda -DIK içeren ad ve sıfat-fiil adayları aranır. İki türün aynı havuzda bulunması ile tam eşleşen çiftler ayrı sayılır.
2. Tam çiftte fiil kökü, türetme ve çatı sırası ile son iyelik aynı kalır. Yalnız -DIK geçişi ve son tür değişir. Dış hâl, farklı kişi ve sıfır türetim ayrı tutulur. Aday puanlarının farkı sıfat-fiil eksi ad yönünde verilir.
3. İlk seçim çiftteyse iki yön de sınanır. Birden fazla çift aynı adresin sonucunu çoğaltmaz. İlk seçim ve referansın çift dışında kaldığı durumlar ayrıca sayılır. Kaynak karşı aday ise o yönde kazanım mümkündür. Doğru başlangıcın değiştirilmesi kayıptır.
4. Sağ komşular P21 sınırları içindeki mevcut adaylardan okunur. Çekimli bir birleşik yüklem, ad okuması lehine kanıt olabilir. Açık çekim veya çoğul taşıyan ad başı, sıfat-fiil lehine kanıt olabilir. Zaman, koşul, ilgeç, eksik arama ve yetersiz kanıtta başlangıç korunur. Bu işaretler küçük dilsel listeler içerir. Bir adayın varlığı o okumanın kesin olduğunu göstermez.
5. Öneriler ayrı dosyada kapatılır. P543, P435 ve panel referansları karar işlevine verilmez. Kaynak etiketi, belge adresi veya puan farkı üzerinden eşik seçilmez.

## 403 eski kayıp

P547’nin etiket içermeyen TRAIN izlerinden değişen ad yolları alınır. P185’in başlangıç adayı ve eski sıfat-fiil alternatifi aynı yöntemle karşılaştırılır. P15 kaynak etiketleri, P435 kanonik yolları ve P547 kayıtları denetlenir. İlk etiketi, sağ komşunun kaynak türünü, aynı ikilinin karşıt etiketlerini ve aynı kök ile iyelikteki karşı örnekleri ayrı gör. İlk inceleme nedeni tek bir sütunda, diğer işaretler ayrı sütunlardadır.

Öncelikli liste, aynı yazımda karşıt tür bulunan, olası niteleme taşıyan veya eski kaybı tekrarlayan kayıtları içerir. Yorumlar ajan taslağıdır. Farklı cümlelerde aynı ikili farklı görev üstlenebilir. Kaynak etiketi değiştirilmez. 403 kaybın P543 A içindeki kesişimi raporlanır. Bu kümeler toplanmaz.

## 515 konum ve 489 koruma

Birinci kol bütün P547 kararlarını aynı bağlam denetiminden geçirir. İkinci kol P185’in -DIK kararlarına döner, P547’nin diğer iki desenini korur ve aynı öneriyi yeniden çıkarır. Böylece önceki üç sıfat-fiil kazanımının korunması ile yeniden bulunması ayrılır. Tekil olmayan fiziksel kodlamada mevcut dizi korunur.

DEV’de kanonik anahtar, P225 web panelinde hem anahtar hem fiziksel dizi aranır. 390 DEV ve 99 web eşleşmesinde tam koruma aynı anahtar ve diziyi gerektirir. 25 kontrol ilk 484 kazanımın içindedir. Üç sıfat-fiil beş ek kazanımın içindedir. Olumsuz sonuçlar da raporlanır.

## Dosyalar

- iki_yon.tsv iki türün bulunduğu konumları, aday_ciftleri.tsv tüm tam çiftleri ve kayıtlı A puanlarını, degisimler.tsv iki yöndeki değişiklikleri içerir.
- kayip_403.tsv tüm eski kayıpları, etiket_inceleme.tsv öncelikli kayıtları ve ETIKETLER.md inceleme gerekçelerini içerir.
- panel_515.tsv iki başlangıcın yan yana önerilerini, sonuclar.json rol ve yön sayılarını içerir.
- oneriler.json, oneri_makbuzu.json, kontroller.json ve receipt.json denetim kayıtlarıdır.

Deney çevrimdışıdır. P185 üretime taşınmaz. A2, BPE, P21 kilidi, kaynak etiketleri ve kapalı TEST değişmez. Bağımsız genelleme veya dil modeli başarımı ölçülmez.
