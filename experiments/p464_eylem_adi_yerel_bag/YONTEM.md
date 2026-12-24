# P464 · “-ma / -me” sözcükleri hangi görevi üstleniyor?

[P463](../p463_yerel_bag/KOSU-INCELEMESI.md) olumsuz çekimi tanıyınca sekiz ek konumda ettirgen fiilden olumsuz emir yolu görünür oldu. Aynı kayıtlar eylem adı yolunu da içeriyor. Bu çalışma yazım ve kök eklemeden bağlamın hangi görevi desteklediğini inceler.

## Önceden belirlenen örnekler

| Konum | Öbek | Beklenen dayanak | Tam kaynak yolu |
|---|---|---|---|
| 2.1.2597/29 | bindirme özelliğinden | özelliğinden | Var |
| 2.1.5522/4 | her kapatma veya yeniden başlatmanın nedenini | nedenini | Yok |
| 2.1.5523/11 | yeniden başlatma ve kapatmaların nedenini | nedenini | Var |
| 2.1.5541/15 | yeniden başlatma gerektiğinde | gerektiğinde | Var |
| 2.1.5544/2 | başlatma ve kapatma desenlerini | desenlerini | Var |
| 2.1.5544/4 | başlatma ve kapatma desenlerini | desenlerini | Yok |
| 2.1.5605/0 | Karşılaştırma tabanı | tabanı | Var |
| 2.1.6007/2 | Klasör Yeniden Yönlendirme ilkesinin | ilkesinin | Var |

Sekiz konum yedi cümleye ve beş farklı yazıma aittir. “Başlatma” ile “kapatma”nın aynı “desenlerini” başına bağlanması tek bir öbekte ölçülür. Beklentiler (yerel kayıt) daha önce incelenmiş TRAIN bağlamlarından türetilen ajan taslağıdır. Örnekler ve kural tasarımı birbirinden bağımsız değildir.

## K08 ve K18.1

[Tarama](izler.py) P453’teki 84 cümle ve 1.220 sözcüğün adaylarını kullanır. [Karar işlevi](bag.py) örnek adreslerini, kaynak anahtarlarını veya beklenen etiketleri almaz. P416’nın üç yazım ve 52 aday eksikliği örneği ile önceki 54 kontrol karar dışında tutulur. Kural aynı adayda bulunan ekleri kullanır. P21’in fiziksel listesi korunur.

1. **Yerel öbek.** [P451’in K08 işlevleri](../p451_eylem_adi_emir/bag.py) işlem adının yanındaki iyelikli başı, emir için uyarıyı veya çoğul hitabı inceler. Belirsiz tekil biçim ve nokta tek başına yasak kanıtı sayılmaz.
2. **Eşgüdüm.** Bağlaçla bağlı iki eylem adından sonra üçüncü kişi iyelikli bir ad aranır. İkinci eylem adı ilgi veya çoğul ve ilgi taşıyabilir. Araya en çok bir yalın zarf girebilir. K08.2’nin ortak baş kanıtı her iki yalın işlem adına taşınır. Uyarı veya iki çoğul hitap varsa cümle sonundaki eşgüdümlü olumsuz emirler için K08.3 sınanır. Satır, grup ve aday sınırları korunur.
3. **Paralel işlem.** Zarf ve eylem adını “gerek-” fiilinin üçüncü tekil iyelikli, bulunma hâlindeki -DIK biçimi izliyorsa, aynı belgede aynı zarf ve eylem adı yolunu destekleyen başka bir iyelikli ad öbeği aranır. Ancak bu ek dayanakla K08.1 önerilir. Aynı cümlenin tekrarı veya başka belge kullanılamaz. Bu koşul “gerektiğinde” bağlamı için dar bir geliştirme varsayımıdır.

P463’ün bildirdiği altı yerel öneride K18.1’in iki işareti yeniden denetlenir. Beşi koruma grubudur. Ek “yeniden başlatma ve kapatma” önerisinde iki ögenin ortak ad başı, bağlaç ve yerel zarf adresi uyuşursa eylem adı yolları desteklenir. İki emir adayının kişi uyumu ile yetinilmez. Yeterli kanıt yoksa karar ertelenir. Bir işlem adı önerisi öbür tarafa tek başına aktarılmaz. Önceki adaylar yerinde kalır.

## Ölçüm ve kontroller

[Ölçüm](olcum.py) iki iz dosyası kapandıktan sonra [P463 incelemesindeki](../p463_yerel_bag/kosu_incelemesi.json) beklentileri açar. Görev ve baş puanı için ad okuması, emir yolunun öneride bulunmaması ve dayanak adresi aranır. Tam eşleşmede hem hedefin hem dayanağın kaynak anahtarı gerekir. Karşılaştırmada sekiz görev, altı tam kaynak ve iki eksik aday ayrı gösterilir. İki “kapatma” için kaynakta eksiz ad var. Her iki konumda bulunan “kapa + ettirgenlik + eylem adı” ve “kapat + eylem adı” anahtarları görev kanıtı olarak incelenir. Eksik anahtar seçici hatası sayılmaz.

[P451’in](../p451_eylem_adi_emir/KOSU-INCELEMESI.md) 59 kayıtlı metnindeki adaylar ayrı gruplarda işlenir. P451’in önceki açıklama ve paralel başlık bağlamı bu grupta korunur. 33 doğal konumda beklenen görev ve tercih edilen yol, 16 tasarımda beklenen görev veya erteleme kontrol edilir. Doğal grubun içindeki 26 olumsuz emir ayrıca gösterilir. Karar izinin tamamındaki değişiklikler kaydedilir. Ana örneklerle kontrol örnekleri birbirine dayanak olmaz.

P463’ün beş yerel bağında adres ve yollar, altı olumsuz fiilinde kaynak yolları, yedi ortak başta tüm ilişki kayıtları karşılaştırılır. İki P317 desteği, beş kaynak üçlüsü, ayrı eylem ve sayılan ad kontrolü korunur. [Denetim](kosu_denetimi.py) çalışma kayıtları ile makbuzları karşılaştırır. COMPLETE işlemin tamamlandığını gösterir. Eşleşme sayısı için zorunlu eşik yoktur.

Bu deney üretim, P21, sözlük, etiket veya aday değişikliği yapmaz. A1–A2–A3 eğitimi, kalibrasyon ve kapalı TEST kullanılmaz.
