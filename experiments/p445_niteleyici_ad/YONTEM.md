# P445 · K15.3 ve K16.2 için ortak niteleyici–ad deneyi

## Soru ve veri

Bir sözcüğün sağında ad öbeği bulunması, **-ca / -ce / -ça / -çe** biçimlerinde sıfatla zarfı, **-acak / -ecek** biçimlerinde sıfat-fiille yüklemi ayırmaya ne ölçüde yardım ediyor?

P435 kayıtlarındaki tam cümleler, ham sözcükler, konumlar ve aday sayıları eski arşivlerle eşlenir. P21’in kayıtlı yolları kullanılır. İlk geçiş girdilerden (yerel kayıt) bütün cümleyi tarar. Hedef konumu, doğru kabul edilen başı veya beklenen anahtarı aramaya vermez. Ana izler kapandıktan sonra beklentiler (yerel kayıt) ile karşılaştırılır. Adresler sıfırdan başlar.

| Arşiv | Konum | İncelenecek ilişki |
|---|---|---|
| [P348](../p348_dusmanca_alcakca_archive/SONUC.md) | N01–N03 | “düşmanca” için hareketi, tavır ve ifadeyle |
| P348 | N04 | “öyle alçakça cevap verdim ki” içinde tarz olasılığını koruma |
| [P361](../p361_olusacak_archive/SONUC.md) | N05–N08 | “oluşacak” için ciro, devalüasyon, bedeli ve buhar |
| [P362](../p362_artacak_archive/SONUC.md) | N09–N10 | “artacak mı” ile “GÜCÜMÜZ ARTACAK Honda…” içinde yüklem olasılığını koruma |

N05’te ilk eşgüdümlü ad olan “ciro” ölçülür. İkinci ada yayılım bu deneye dahil edilmez. N04’te “cevap vermek” bir bütün olarak okunabilir. N10’da “Honda” için P21 adayı yoktur. Burada bağlantı kurulmaması başlık sınırının tek başına işe yaradığını göstermez. Başlık kuralı, sağında ad adayı olan yapay bir dizide ayrıca sınanır.

Karşılaştırma için mevcut yazımlarla altı kısa örnek kuruldu. C01 “alçakça bir cevap verdim”, C03 “artacak fiyatlar” ve C06 “oluşacak bir ciro” için ad bağı beklenir. C02 “hareketi düşmanca tekrarladı”, C04 “fiyatlar artacak” ve C05 “ciro oluşacak mı” için ad bağı beklenmez. Bu altı örnek tasarım sırasında seçildi. Doğal örnekler de daha önce incelenmiş TRAIN kayıtlarıdır. Sonuçlar bağımsız değerlendirme sayılmaz.

## Aynı arama, iki dal

[Niteleyici araması](nitele.py) iki dala da `nitelik_ada_bagli` işaretini sağlar. Ad başında fiilimsi etiketi taşımayan bir NOUN veya PROPN yolu aranır. K15.3 için P417 yüzey koşulu ve uygun biçim adayı, K16.2 için gelecek sıfat-fiili kanıtı gerekir. P416’nın [ortak kuralları](../p416_ortak_morfolojik_kurallar_archive/ortak.py) her koşulda sözcüğün tam aday kümesini alır. Uyumlu anahtar bulunmazsa tüm yollar korunur.

| Koşul | Baş seçimi | Gelecek sıfat-fiili kanıtı |
|---|---|---|
| near | Yalnız hemen sağdaki ad | Aday yolu |
| phrase | Belirleyici, eşlenmiş parantez ve miktar öbeğini de incele | Aday yolu |
| strict | Öbek aramasına soru, başlık ve tarz sınamalarını ekle | P417’deki tüm adaylar koşulu |
| joint | strict ile aynı baş ve aynı sınırlar | Aday yolu |

Aday yolunda aynı kanonik anahtarda `PART_FUT` ve sonuç türü `ADJ` aranır, o yolda `TAM_FUT` bulunamaz. Adlaşmış bir biçimden sıfat türetilmez. P417’nin [ortak biçim koşulu](../p417_baglam_isaretleri_archive/gozlem.py) da geçerliliğini korur. **near → phrase** öbek aramasının, **phrase → joint** sınır denetimlerinin, **strict → joint** ise yalnız aday kanıtının katkısını ölçer.

- “yapılacak ( veya oluşacak ) bir devalüasyon” dizisinde iki sıfat-fiil olasılığı, bağlaç, eşlenmiş parantez ve belirleyicili ad birlikte aranır. Başka noktalama işaretleri serbestçe geçilmez.
- “oluşacak toplam 168 milyon dolarlık bir bedeli” dizisinde yalın ad adayı, bölünmemiş rakam dizisi, sayı sözcüğü, ölçü sıfatı ve belirleyici üzerinden baş aranır. Rakamlar için yeni P21 adayı üretilmez.
- Soru parçacığı ve soru işareti veya art arda iki büyük harfli sözcükten sonraki başlık geçişi bağı durdurur. Tarz adayı bulunan biçimden sonra yalın ad ve çekimli eylem gelirse bağ ertelenir. Yalın addan sonra `PART_AN` sıfat-fiili olasılığı varsa tarz yolu da tutulur.

## Sayım ve sınırlar

Yedi doğal ve üç tasarlanmış niteleme için hem beklenen baş konumuna bağlanmak hem de önerilen tam anahtarla uyum gerekir. Kalan üç doğal ve üç tasarlanmış karşı örnekte fazladan bağlar ve önerilen yolun kaybı sayılır. Bir dalın etkinleşmesi doğru bağ kurulduğunu göstermez. Bağ yokluğu zarf veya yüklem kararına çevrilmez. Hedefte aday eksikliği ile sağ komşudaki eksiklik ayrıca kaydedilir.

N04’te kaynak sıfat, önceki öneri zarftır. P361’in dört “oluşacak” kaydında kaynak çekimli fiil, önceki öneri sıfat-fiildir. Kaynak anahtarının korunması ayrı ölçülür. Önceki öneriler ajan taslağıdır. Süzgeç hiçbir etiketi, adayı veya üretim kararını değiştirmez.

[P444’ün kayıtlı incelemesinde](../p444_rakip_tamlayan/kosu_incelemesi.json) etkin kalan G07, T08 ve T33 için ikişer çift ayrı tutulur (yerel kayıt). “Senin suç duyurusu”, “Senin Zina’sı” ve “Senin Nadya’sı” metinlerinde iki uçtaki kanonik anahtarların son koşulda korunup korunmadığı izlenir. P444 yeniden çalıştırılmaz. Altı çift ana paydalara katılmaz ve P445’le çözülmüş sayılmaz. P417’nin üç yazım ve 52 eski aday eksikliği adresi de ana grubun dışındadır.
