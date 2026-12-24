# P592 · Dört grupta bağlam ve kaynak denetimi

P591 geniş kolundaki 64 uyuşmazlık 61 cümleye yayılıyor. 393 adayın incelendiği bu grupta başlangıçta hem tam çözümleme hem token dizisi farklıydı.

| Kol | Hedefte morfoloji | Hedefte dizi | Doğru kabul | Yanlış kabul | Kazanım | Kayıp | Dizi kazanımı | Dizi kaybı |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| P591 geniş | 0/64 | 0/64 | 22.238 | 171 | 0 | 0 | 0 | 0 |
| Dar | 3/64 | 3/64 | 22.241 | 168 | 3 | 0 | 3 | 0 |
| Geniş | 9/64 | 9/64 | 22.247 | 162 | 9 | 0 | 9 | 0 |

- **Dar** · Tüm korumalar sağlandı. Hedefte 3 kazanım, hedef dışında 0 değişiklik, 0 farklı yanlış, 0 diğer değişim ve 0 hizasız birim değişimi var.
- **Geniş** · Tüm korumalar sağlandı. Hedefte 9 kazanım, hedef dışında 0 değişiklik, 0 farklı yanlış, 0 diğer değişim ve 0 hizasız birim değişimi var.

## Grup ve panel sonuçları

Hücrelerde ilk oran tam çözümleme, ikinci oran sıralı token kimlikleridir.

| Küme | P591 geniş | Dar | Geniş |
|---|---:|---:|---:|
| Kök | 0/22 · 0/22 | 0/22 · 0/22 | 2/22 · 2/22 |
| Tür | 0/14 · 0/14 | 0/14 · 0/14 | 3/14 · 3/14 |
| Ek zinciri | 0/24 · 0/24 | 1/24 · 1/24 | 2/24 · 2/24 |
| İkileme | 0/4 · 0/4 | 2/4 · 2/4 | 2/4 · 2/4 |
| Hedef | 0/64 · 0/64 | 3/64 · 3/64 | 9/64 · 9/64 |
| DEV | 19.612/19.706 · 19.035/19.078 | 19.613/19.706 · 19.036/19.078 | 19.615/19.706 · 19.038/19.078 |
| P225 | 2.626/2.703 · 2.628/2.703 | 2.628/2.703 · 2.630/2.703 | 2.632/2.703 · 2.634/2.703 |
| Toplam | 22.238/22.409 · 21.663/21.781 | 22.241/22.409 · 21.666/21.781 | 22.247/22.409 · 21.672/21.781 |

DEV için P578 tekil aday yolu, P225 için kayıtlı tam dizi kullanıldı. Dizisi ölçülemeyen kayıtlar token oranının dışında. BPE sayısı 4.634. Her iki kolun çıktıları özgün metne geri çözüldü.

## Kaynak etiketlerini inceleme

Codex'in ön değerlendirmesi kararlar kapatıldıktan sonra ölçüme eklendi. Şüpheli kayıtlar ana sayımlarda kalır. Bir etiketle uyum, tek başına dilbilgisel doğrulama sağlamaz.

| İnceleme taslağı | Konum | Dar uyum | Geniş uyum |
|---|---:|---:|---:|
| Olası kaynak hatası | 41 | 0 | 0 |
| Gösterim farkı | 8 | 2 | 5 |
| Belirsiz bağlam | 10 | 0 | 2 |
| Her iki okuma da tartışmalı | 3 | 0 | 0 |
| Kaynak yönünde kanıt | 2 | 1 | 2 |

Olası kaynak hatası örnekleri aşağıda. 64 gerekçenin tamamı kaynak_ayrimi.tsv içinde.

- **marka** · Nike ve Nestle ile karşılaştırılan bir ticari marka. Para birimine yönelme bağlamı görünmüyor.
- **o** · Ardından virgül geliyor. Belirleyicinin bağlanacağı açık ad yok ve zamir özne olabilir.
- **kemerini** · Beline ve gerdanına aynı üçüncü kişiye bağlanıyor. İkinci tekil iyelik için kişi değişimi görünmüyor.
- **şimdi** · İki sözcük birlikte yeni başlayan bir durumu zaman bakımından niteliyor. İlk öğenin bağımsız ad okuması zayıf.

## Hedefte değişen seçimler

- **atıklarla** (DEV, Tür) · Dar aynı, geniş kazanım. araç ekli çoğul ad öbeğinde adlaşmış sıfat olasılığı. Gösterim farkı.
- **olmaları** (DEV, Ek zinciri) · Dar kazanım, geniş kazanım. sıralı özel ad tamlayanı ve eylem adında çoğul sahip. Kaynak yönünde kanıt.
- **bulunmazken** (DEV, Kök) · Dar aynı, geniş kazanım. karşıt varlık ifadesinde edilgen çözümleme olasılığı. Belirsiz bağlam.
- **haram** (P225, Tür) · Dar aynı, geniş kazanım. tamlayan ile iyelikli olma yapısı arasında ad yüklemi olasılığı. Belirsiz bağlam.
- **anlatıyor** (P225, Kök) · Dar aynı, geniş kazanım. tarz bildiren öğe ve soruda ekli ettirgen okuması. Gösterim farkı.
- **çeneleri** (P225, Ek zinciri) · Dar aynı, geniş kazanım. işteş zamir ve cümle sonundaki başta dağıtımlı iyelik olasılığı. Kaynak yönünde kanıt.
- **yok** (P225, Tür) · Dar aynı, geniş kazanım. belirtmeli nesne ve yok saymak kalıbı. Gösterim farkı.
- **Sık** (P225, İkileme) · Dar kazanım, geniş kazanım. ikilemeden sonra araya nesne alan sıfat-fiil. Gösterim farkı.
- **sık** (P225, İkileme) · Dar kazanım, geniş kazanım. ikilemeden sonra araya nesne alan sıfat-fiil. Gösterim farkı.

## Koruma denetimi

| Küme | Dar | Geniş |
|---|---:|---:|
| Doğru kabul | 22.238/22.238 | 22.238/22.238 |
| Doğru token dizisi | 21.663/21.663 | 21.663/21.663 |
| P591 kazanımı | 12/12 | 12/12 |
| P591 alternatif yorum | 7/7 | 7/7 |
| P590 kazanımı | 2/2 | 2/2 |
| P589 kazanımı | 19/19 | 19/19 |
| P587 kazanımı | 41/41 | 41/41 |
| P588 düzeltmesi | 1/1 | 1/1 |
| Engelleme | 27/27 | 27/27 |
| Tarihsel eşleşme | 489/489 | 489/489 |
| A1 eksiği | 98/98 | 98/98 |
| Çoklu yol | 9/9 | 9/9 |

Kümeler örtüşür. Önceki 12 kazanım doğru kabullerin, yedi tartışmalı yorum bu kazanımların içindedir. Doğru token dizilerinde her konumun kimlik sırası ayrıca karşılaştırıldı. Kayıplar kayiplar.tsv ve dizi_kayiplari.tsv dosyalarında ayrı tutulur.

DEV ve P225 geliştirme kayıtlarıdır. P21, modeller, kaynak etiketleri ve yayın değişmedi. Eğitim, kalibrasyon ve kapalı TEST kullanımı yok.
