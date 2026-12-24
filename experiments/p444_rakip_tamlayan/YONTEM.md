# P444 · Doğru kişi eki yanlış tamlayana bağlanabilir mi?

[P443 incelemesi](../p443_sen_se_uzak_bas/KOSU-INCELEMESI.md) · [Kalan dallar](KALAN.md) · Girdiler (yerel kayıt) · Beklentiler (yerel kayıt) · [Algoritma](bag.py)

P443’te dört örnekte zamirle uyumlu bir baş hiç yoktu. K2’de “senin ismini vermem için” bağlamındaki iki ayrı baş konumu yarıştı. P444’ün sorusu, kişi eki uyan ama başka bir tamlayana ait olan bir başı ayırırken doğru bağların korunup korunmadığıdır.

## Örnekler

P443’ün 17 penceresi ve adayları aynen kullanılır. P439’dan G34 “Onun evini gördüm” ve G39 “Senin için kitabı getirdim” eklenir. G33 “Senin evini gördüm” zaten P443 içindedir. Böylece 19 eski ve yedi yeni metinde 33 tamlayan sorusu izlenir. Aşağıdaki okumalar ajan taslağıdır.

| Kod | Metin | Beklenen ilişkiler |
|---|---|---|
| D1 | Senin değil onun evini gördüm. | İlk tamlayana bağ kurma. “Onun” ile “evini”ni eşleştir. |
| D2 | Senin arkadaşın onun evini gördü. | “Senin → arkadaşın” ile “onun → evini” ayrı kalsın. |
| D3 | Onun değil senin evini gördüm. | İlk tamlayana bağ kurma. İkinci tekil iyeliği koru. |
| D4 | Senin evini değil onun evini gördüm. | İki “evini” farklı konum ve kişide. İkisini de koru. |
| D5 | Senin arkadaşın Ali’nin evini gördü. | İkinci tamlayan özel ad olduğunda da ilk ilişkiyi koru. Girdide düz kesme kullanıldı. |
| D6 | Senin arkadaşının evini gördüm. | “Arkadaşının” birinci bağın başı, ikinci bağın tamlayanı. Aynı kanonik anahtar iki ilişkide de kullanılmalı. |
| D7 | Senin için rahat ama benim içim değil. | “İç” adının kişi uyumlu iki okumasını koru. G39’daki ilgeçle karşılaştır. |

## Beş koşul

[İlk geçiş](izler.py) bütün olası tamlayan konumlarını tarar. Karar işlevine yalnızca sıralı P21 aday anahtarları verilir. Tamlayan, baş, beklenen kök ve önceki kararlar girişte işaretlenmez. P443 pencerelerinin başlangıçları önceden seçilmiştir. Yeni tümcelerde sözcük sınırları P21 ile denetlenir. Önce eski adaylar ile TRAIN önbelleği kullanılır. Yalnız yeni tasarımlarda önbellekte bulunmayan bir yazım varsa kilitli P21’e sorulur.

1. **Kişi.** İlgi hâlini ve son ad katmanındaki iyeliği aynı aday yollarında karşılaştır. Olası bütün sağ konumları sakla. Kişi uyumu tek başına araya giren sözcükleri dikkate almaz.
2. **Rakip tamlayan.** Aradaki doğrudan ilgi çekimli kişi zamiri, özel ad veya bütün yolları ilgi çekimli olan sözcük, aynı sağ sözcükte kendi uyumlu bağını kurabiliyorsa önceki bağı beklet. İkinci tamlayanın kullanacağı sağ yol ilkinden farklı olabilir. İç içe tamlamada zamirle uyuşan ara anahtarın yerine başka bir anahtarı geçirme.
3. **Öbek.** P443’ün bitişik ad, niteleyici, pekiştirme ve nesne ile sıfat-fiil koşullarını uygula. Bu kol diğer tamlayanları ayrıca süzmez. P443’ün 17 önceki sorusunun zamir çiftlerini aynen vermesi denetlenir. “Değil” için sözcüğe özel karar yoktur. Mevcut bağlaç ve çekimli fiil okumaları sınır tanığıdır.
4. **Birlikte.** İkinci ve üçüncü koşulun kesişimini al. Öbek tek başına yeterli olduğunda rakip tamlayan koşuluna fazladan kazanım yazma.
5. **İlgeç denetimi.** Başın yalın ilgeç okuması da varsa hemen ardından belirtmeli ad, sonra çekimli eylem tanığı aranır. Bu dar durumda bağı ayrıca bekletmenin G39 ve D7 üzerindeki etkisini karşılaştır. Bir ilgeç olasılığı tek başına yeterli değildir.

## Sayım

[İkinci geçiş](olcum.py) izleri kapattıktan sonra beklentileri açar. Tamlayan konumunda açık kişi zamiri varsa öncelikle o okuma, yoksa ilgi çekimli ad veya özel ad değerlendirilir. Diğer sol yolların sayısı ayrıca gösterilir. Her yeni olumlu soruda hedef konum, kök, kişi ve dış hâl aynı baş yolunda aranır. Önceki 17 soruda P443 önerilerinin korunması karşılaştırılır. Bu bir gerileme denetimidir. N3’teki kaynak uyuşmazlığı ayrıca kayıtta kalır.

Birden çok yol aynı sözcüğe gidebilir. Beklenen konuma ulaşmayı, beklenen yolu korumayı ve fazladan baş önermeyi ayrı say. D6’da birbirini tutmayan iki ara anahtarın oluşturacağı birleşimleri ayrıca say. Aday veya hizalama eksikliği başarı sayılmaz.

N2, G07, T08 ve T33’teki sekiz eski “se” çifti ilk konum, sağ konum ve iki kanonik anahtarla izlenir. Her koşulda etkin kalanlar listelenir. Eski çiftin ertelenmesi, yeni doğru baş bulunmasından bağımsızdır. P443’te daha önce bekletilebilen dört çifti sekize ekleme. Bu sayım gerçek “se” adı kullanımlarının yanlışlıkla elenme oranını ölçmez.

Bu çalışma geliştirme verisi ve tasarımlarla sınırlıdır. Yeni eğitim, kalibrasyon, etiket düzeltmesi, üretim kararı veya kapalı TEST kullanımı yoktur.
