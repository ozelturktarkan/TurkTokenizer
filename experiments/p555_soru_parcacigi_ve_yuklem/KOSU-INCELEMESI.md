# P555 incelemesi · Bir yeni yüklem bağlantısı, eksiltide korunan erteleme

**İki soru için de beklenen bağ kararı çıktı. P554’ün 17 kazanımı, 142 kontrol ve 489 panel eşleşmesi korundu.** “Değiştirebilir miyim?” bağlantısı yeni. “İsteyeceği için mi?” örneğinde ek bir yüklem seçilmedi.

Koşu raporu (yerel kayıt) · İki soru (yerel kayıt) · Kişi ve tür dağılımı (yerel kayıt) · [Özet](kosu_incelemesi.json) · [İnceleme makbuzu](kosu_inceleme_makbuzu.json)

## Bağlantı ve tür

| Bağlam | P554 | P555 | Hedef sözcüğün kaynak türü |
|---|---|---|---|
| Katılmayı seçmediğim takdirde … değiştirebilir miyim? | Dış yüklem ertelendi | “Değiştirebilir” ile “miyim” birlikte bağlandı | seçmediğim · sıfat-fiil |
| … olduğu takdirde … isteyeceği için mi? | Yerel “isteyeceği”, dış yüklem yok | Aynı erteleme korundu | olduğu · ad |

İlk soruda çekimli fiil 2.1.1243/6, soru parçacığı 2.1.1243/7 konumunda. İki tam aday yolu da kayıtlı kaynakla örtüşüyor. Yargının birinci tekil kişi bilgisi “miyim” üzerinden okundu. “Değiştirebilir”in üçüncü tekil etiketli aday yolu aynen kaldı.

Eksiltili soruda 1.15.227/17 konumunda hem “için” ilgeci hem de “iç-” fiilinin ikinci çoğul emir adayı görüldü. Algoritma bu rakiplerden yüklem üretmedi. “Mi” parçacığı 1.15.227/18 konumunda doğrulandı. Yerel “isteyeceği” bağı ve dış yüklemin ertelenmesi korundu.

Her iki tür başlangıcı da P554’le aynı kaldı. Doğru başlangıçta “seçmediğim” sıfat-fiil, “olduğu” ad olarak korundu. Ters başlangıçta ikisi de kaynak türüne dönmedi. P555 yalnızca bağlantıyı değiştirecek şekilde tasarlandı. Önceki 18 kayıptan geri kazanım 17/18’de kaldı. Eksiltili örnekte doğru erteleme, yanlış türün düzelmesi olarak sayılmadı.

## Adres bazında doğrulama

| Ölçüm | Sonuç |
|---|---|
| Önceki kazanımlar (yerel kayıt) | 17/17 korundu. İlk doğru seçimler 18/18. |
| Önceki koşul bağları (yerel kayıt) | Yerel eylem 21/21, açık dış yüklem bağlantısı 20/20. Eksiltili soru bu kümede. |
| Karşıtlar (yerel kayıt) | Dokuzunda da başlangıç türü korundu. Yalnız “seçmediğim” doğal TRAIN kaydı. Yeni yüklem bağlantısı bu kayıtta. |
| Kontroller (yerel kayıt) | 142/142 korundu. 146 seçimin tamamı aynı. “Anlattıkları”, “bulunduğu”, “geliştirdiği” ve “söylediği” açık kaldı. |
| DEV ve P225 web paneli (yerel kayıt) | 390/412 DEV ve 99/103 web. İki başlangıçta 489/489 korundu. 515 konumda da anahtar ve fiziksel diziler P554 ile aynı. |
| Sıfat-fiil alt kümesi (yerel kayıt) | “İstedikleri” dâhil 100 TRAIN, 8 DEV, 2 web eşleşmesi korundu. Bu 110 kayıt yukarıdaki kümelere dâhil. |

Panelde koşul dalı 0/515 konumda çalıştı. Bu karşılaştırma önceki kararların korunduğunu gösteriyor. Paneldeki açık 26 konumun 15’inde doğru aday bulunmuyor, 11’inde aday mevcut. Yeni soru kuralı yalnız iki seçilmiş geliştirme örneğinde sınandı. Bağ beklentileri ajan taslağıdır.

## Sonraki inceleme önerisi

Önceki 21 doğal koşul ile “seçmediğim” karşıtının 22 kaynak yolunda üçüncü tekil iyelikli 20 örnek ad, birinci tekil “seçmediğim” ve üçüncü çoğul “istedikleri” sıfat-fiil etiketli. Son iki kişi grubunda birer kayıt var. Ayrıca 18 kayıp zaten ad etiketli örnekler arasından gelmişti. Bu dağılım tek başına kişiyle tür seçimini desteklemiyor.

P556 için önerim, mevcut TRAIN’de “takdirde”, “hâlinde” ve “durumunda” öncesinde aynı kök ve çekimli ad ile sıfat-fiil adaylarını topluca incelemek. Kişi, öbek sınırı ve yüklem bağlantısını ayrı sütunlarda karşılaştır. Her iki başlangıcı ve aynı kişide karşıt türleri izle. Mevcut 22 konumu ayrı koruma grubunda tut. P556 hazırlanmadı.

Kullanıcının tamamladığı 20261223T170913994281Z koşusunun 75 sınama kaydı, 14 paket dosyası, 654 kaynak ve 16 çıktısı doğrulandı. Koşu yinelenmedi. P21 sabit, P185 deney tabanı, P543 A iç karşılaştırma. Eğitim, A2 kalibrasyonu, kapalı TEST, etiket ve üretim değişikliği yok.
