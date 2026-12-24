# P424 · Ana TRAIN koşu incelemesi

18 Aralık 2026 · Koşu raporu (yerel kayıt) · [Sayımlar](runs/20261217T231946693232Z/result.json) · Kök dağılımları (yerel kayıt) · [Denetim kaydı](kosu_incelemesi.json)

**Ortak algoritma 3.532 bağı incelemeye açık bıraktı. P423’ün ek kişi işareti hiçbir bağın kararını değiştirmedi.** Ayrı özne yorumunu zayıflatan tek örnek, daha önce incelenmiş “Dizin hizmeti erişimini veya nesne erişimini denetlemek isterseniz” cümlesiydi. Bağlaç nedeniyle bu bağ P423’e gelmeden engellenmişti.

## Kapsam

27.512 cümle kaydında 364.498 kaynak konumu ve 271 belge var. 464 farklı içerik birden çok kez geçiyor. 555 tekrar kaydı ayrılınca 26.957 farklı cümle içeriği kalıyor. 295.907 konumda hizalama ve adaylar kullanılabilir durumdaydı. 60.996 konum morfoloji dışında, 5.249 konumda aday kümesi boş, 2.291 konum tam eşleşmiyor. Üç yazım ve 52 aday eksikliği kontrolünün tamamı ayrı tutuldu.

| Aşama | Bağ | Tekrarsız bağ | Farklı içerik | Belge |
|---|---:|---:|---:|---:|
| P418 olası çiftler | 18.376 | 18.191 | 8.963 | 271 |
| P419 kapsamından geçen | 3.638 | 3.594 | 3.396 | 261 |
| P420 açık | 3.509 | 3.468 | 3.290 | 260 |
| P422 ve P423 açık | 3.532 | 3.491 | 3.311 | 260 |

P418’deki aday bağların %19,22’si son aşamada açık. Bunların 3.526’sı varsayım, altısı kuralın doğrudan desteklediği bağ. Sonuçlar kaynak etiketleriyle doğruluk karşılaştırması içermiyor.

**Kaç farklı kök?** Başlangıçtaki iki uçta toplam 3.982 farklı aday kök yazımı bulunuyor. Son açık bağlarda 1.387 tamlayan ve 1.333 baş kökü var. İki listede de bulunan 531 yazımı bir kez sayınca toplam **2.189** kalıyor. Türleri farklı olsa da yazımı aynı olan kökler birleşir. Bir uçta birden çok aday bulunabildiğinden bu sayı seçilen doğru kök sayısını vermez.

## P423 neden karar değiştirmedi?

Yalın ad ile ilgi eki 887 sol konumda yarıştı. Hemen yanında uygun üçüncü kişi iyelikli bir baş bulunan 81 çift, 79 cümle içeriğine ve 50 belgeye yayıldı. Bu 81 çiftin 78’i önceki pilot içeriklerinin dışında. Bunların 67’sinde iki uç da P416 kart adreslerinin dışında.

| 81 çiftin ilk durduğu nokta | Çift | Gözlem |
|---|---:|---|
| P419 sonrasında kapsam engeli | 57 | 37’sinde bağlaç engeli var, 21’inde tek engel bu |
| P422’de zaten askıda | 1 | Uzun “dizin hizmeti” örneği |
| Paralel belirtme tanığı yok | 14 | “evin kapısı” dahil |
| P423’ün dar tekil baş koşulu karşılanmıyor | 9 | Çoğul veya türetimli yollar bulunuyor. Bu dokuzunda da paralel kol kaydedilmedi |

P422’nin yeniden açtığı 23 bağın 19’u hem önceki pilot içeriklerinin hem kart uçlarının dışında. “Evin kapısı”nda ev + ilgi okuması bekleniyor. Aynı işlem “oyun alanı” için oy + ilgi, “beyin fırtınası” için bey + ilgi yollarını da açık bırakıyor. Bu iki yol yanıltıcı olabilir. 23 bağın tamamını düzeltilmiş hata sayamayız. [Adresler ve rakip kökler](kosu_incelemesi.json) yeniden incelemeye hazır.

Eski 196 doğal bağın TK, ZED ve P423 deneme kararları aynı kaldı. Üç doğal örneğin tam cümledeki öbek ve kişi işaretleri de P423 ile eşleşti. “Evin kapısı çalındı” açık, kısa “dizin hizmeti” eşgüdümden engelli, uzun “dizin hizmeti” ZED’de askıda.

## P425 önerisi

14.738 engelli çift içinde tek engeli eşgüdüm olan **1.845 çift** var. Tekrarlar ayrılınca 1.821 çift, 1.712 farklı cümle içeriği, 249 belge ve 1.505 farklı aday kök yazımı kalıyor. Bu küme, dar 81 çiftin içindeki 21 örneği de içeriyor. Tüm engeller birlikte sayıldığında fiilimsi veya yan cümle işareti daha yaygın. Tek engelli çiftlerde en büyük grup eşgüdüm.

P425’te önce bu grubun tamamını bağlacın konumuna göre ayıralım. Bağlaç iki olası tamlamayı mı birleştiriyor, ortak bir başı mı paylaştırıyor, yoksa incelenen tamlamanın dışındaki bir bölümü mü bağlıyor? Engeli topluca kaldırmadan, iki uç aynı tarafta kaldığında başka bir tamlayan veya başla yarışma olup olmadığını sayalım. P422’de yeniden açılan 23 bağı ayrı risk kontrolü olarak tutalım. 1.845 sayısı inceleme kapsamıdır. Bu çiftlerin kaçının geçerli olduğu henüz bilinmiyor.

## Denetim

[Denetim betiği](kosu_denetimi.py) yalnız tamamlanan koşunun arşivini ve makbuzlarını okur. 164 kaynak, 11 paket dosyası, beş çıktı, 50 yapısal sınamanın kaydı, bağ adresleri ve tüm aşamaların kök dağılımları kontrol edildi. [Denetim makbuzu](kosu_inceleme_makbuzu.json) · [Koşu makbuzu](runs/20261217T231946693232Z/receipt.json)

Bu bir geliştirme gözlemi ve ajan incelemesidir. Koşu yeniden başlatılmadı. P21 ve modeller değişmedi. Eğitim yapılmadı, kapalı TEST açılmadı.
