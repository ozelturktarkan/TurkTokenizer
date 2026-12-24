# P469 · “-madan / -meden” ve yüklem bağı

P465 sırasındaki dördüncü paket. Yalnız daha önce görülen TRAIN kayıtları ve ajan taslakları kullanılır. Metinler P341, P352, P356, P413 ve P435 kayıtlarından alınır. P413’ün on kaydı ve P352’nin iki kaydı önceki incelemelerle bir daha sayılmaz. P416’nın üç yazım ve 52 aday eksikliği adresi dışarıdadır.

| Dal | Adet | Önerilen dayanak |
|---|---:|---|
| K13.1 | 10 | “Önce” ve aynı kapsamda eylem. “Önce veya sonra” ortak dayanağı ayrıca işaretlenir. |
| K13.2 | 2 | “Özelleştirmeden gelecek gelire” ve “gelişme ve değişmeden kaynaklandığını” içindeki kaynak ilişkisi |
| K13.3 | 8 | Yedi “düşünmeden” ve “komut uygulamadan menüyü kapatır” |
| K13.4 | 2 | “367 oy bulunmadan … alınamaz” ve “buraya gelmeden … yapamam” |
| K13.5 kontrol | 2 | “Düşünmeden edemiyor” ve “düşünmeden durabilmek de olanaksızdı” |

İlk iki dal VN_MA + CASE_ABL, son üç dal CONV_MADAN yollarını sınar. Sadece bu yolların varlığı görev kararı vermez. Kaynak tercihi ve ajan beklentisi farklı olabilir. P435’teki “gelmeden” için kaynak eylem adı, ajan tercihi aynı kökten zarf-fiildir. Kaynak etiketleri değişmez.

## Bağlantı

Tarayıcı yalnız girdiler.json ve mevcut adayları kullanır. P416 sinyalleri sabit dallara gider. Hedef listesi, kaynak yolu ve beklenen bağlar izler kapandıktan sonra ölçüme girer. Konum adresleri kayıt ve kontrol dışlaması içindir. Eski P453 aday okuma yordamı önbelleğe, gerekirse donmuş P21’e başvurur.

K13.1 için “önce” adayı, araya sınır girmemesi ve sağda eylem dayanağı gerekir. Diğer dallarda yakın bağ ile eylem aynıdır. Kaynakta birden fazla dayanak varsa öngörülen tek eylemin kayıtlı kümede olması yeterlidir. Bu nedenle tam eşleşme tüm sıralı yüklemlerin çözüldüğü anlamına gelmez. Zaman sınırı eylemin gerçekleştiğini göstermez.

K13.2 için kaynak bildiren fiilimsi veya eşgüdümlü eylem adı ve ayrılma isteyen eylem aranır. K13.5’te edememe ile durabilme ve olanaksızlık kalıpları önceliklidir. K13.4 yakın olumsuz yeterliği koşul işareti kabul eder. Diğer olumlu çekimlerde zaman, emir ve olumsuzluk engeli bulunmazsa K13.3 varsayılır. Bu sınırlı ipuçları bütün anlamları kanıtlamaz. Hedef dışı öneriler ayrı kalır.

Görev, yakın adres, eylem, desteklenen fiziksel yol, tercih ve tek yol ayrı sayılır. Eksik aday başarı paydasına sessizce eklenmez. Ana 22 kayıt, iki kontrol ve önceki denetim birbirine katılmaz.

## P468 denetimi

P468’in kayıtlı 2.768 biriminde aynı sağ yüklem araması kullanılır. Önceki puanlar tarayıcıya verilmez. K12.1 için sol çerçeve korunur. Yalnız istek ya da ek-fiil okumalı bir başın sağında daha güçlü çekim aranır. Mevcut güçlü baş korunur. Önceki ertelemelerde çokluk emirleri de değerlendirilebilir. Başka kayda geçilmez.

73 eski uyum, 37 uyuşmazlık, 42 erteleme, “kayıptır” ve tüm ek değişiklikler ayrı bildirilir. Kayıtlı adaylar silinmez. Gerilemeler deneyin sonucu olarak yazılır. Kural geliştirmede aynı konumlar görüldüğü için bağımsız başarı iddiası yoktur.
