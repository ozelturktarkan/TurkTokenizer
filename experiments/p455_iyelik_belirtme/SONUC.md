# P455 · İyelik ve belirtme

12 konumun 10’unda eylem bağı için bir inceleme taslağı var. Ortak koşulda 10/10 konumda kaynak yolu ve beklenen eylem birlikte desteklendi. 5 tek öneri, 5 çoklu eşleşme var.
İki ayrı konumda 0 nesne önerisi çıktı. 12/12 kaynak yolu korundu.

## Aşamalar

| Koşul | Uyum | Tek | Çoklu | Yol farkı | Eylem farkı | Erteleme |
|---|---:|---:|---:|---:|---:|---:|
| Sağ komşu | 9 | 0 | 9 | 0 | 0 | 1 |
| Eşgüdümlü ara öbek de var | 10 | 0 | 10 | 0 | 0 | 0 |
| İyelik ve belirtme birlikte | 10 | 5 | 5 | 0 | 0 | 0 |
| Ayrı çoğul tercihi | 10 | 10 | 0 | 0 | 0 | 0 |

Uyum, arşivdeki sözcük anahtarının ve taslaktaki eylem konumuyla kaynak anahtarının öneriler arasında bulunmasıdır. Son satırdaki tercih ana sayımdan ayrıdır.
K04.1 dalında 10/10 kaynak yolu desteklendi. Altı iyelikli nesnede K04.3 ile kaynak yolu 6/6, sol komşunun tam anahtarı 4/6 kez desteklendi.

## Konumlar

| Adres | Biçim | Taslak | Sol bağ | Eylem veya baş | Ortak koşul | Yol | Tercih |
|---|---|---|---|---|---|---:|---:|
| 2.1.379/5 | verileri | Kapsam açık | — | kaynağına · 2.1.379/6 | disarida | 0 | 0 |
| 2.1.2459/10 | verileri | Belirtme | bilgisayardaki | açamaz · 2.1.2459/11 | uyum | 1 | 1 |
| 2.1.2466/7 | verilerini | İyelik + belirtme | tarihin | görüntüler · 2.1.2466/8 | uyum | 1 | 1 |
| 2.1.5543/5 | verileri | Belirtme | sağlanan | kullanarak · 2.1.5543/6 | uyum | 1 | 1 |
| 2.1.5619/9 | verilerini | İyelik + belirtme | geçmiş | görüntülerken · 2.1.5619/10 | uyum | 3 | 1 |
| 2.1.5620/16 | verilerini | İyelik + belirtme | performans | görüntüleyemez · 2.1.5620/17 | uyum | 3 | 1 |
| 2.1.5623/5 | verilerini | İyelik + belirtme | performans | görüntüleyebilir · 2.1.5623/6 | uyum | 3 | 1 |
| 2.1.5623/10 | verileri | Belirtme | zamanlı | görüntülerken · 2.1.5623/11 | uyum | 1 | 1 |
| 2.1.5644/4 | verilerini | İyelik + belirtme | performans | görüntülemek · 2.1.5644/13 | uyum | 3 | 1 |
| 2.1.5662/6 | verilerinin | İlgi kontrolü | — | temsilini · 2.1.5662/9 | disarida | 0 | 0 |
| 2.1.5662/20 | verilerini | İyelik + belirtme | günlük | görüntüleyebilirsiniz · 2.1.5662/21 | uyum | 3 | 1 |
| 2.1.5684/21 | verileri | Belirtme | sağladığı | kullanın · 2.1.5684/22 | uyum | 1 | 1 |

## P454 · performans verilerini

Ortak koşulda alternatifler kaldı. Ayrı çoğul tercihi kaynak anahtarını tek öneriye indirdi.
Önceki yardımcı yol ortak önerilerde yer almadı. P454’ün araç adı kararı ve kaynak veriler değiştirilmedi.

## Ayrı inceleme

- 2.1.379/5 · verileri için nesne önerilmedi, baş ve kaynak anahtarı eşleşti.
- 2.1.5662/6 · verilerinin için nesne önerilmedi, baş ve kaynak anahtarı eşleşti.

“Günlük verileri kaynağına” için belirtme etiketi tek başına nesne bağlantısını kanıtlamaz. “Verilerinin görsel bir temsilini” öbeğinde ilgi eki taşıyan ilk ad ile belirtme eki taşıyan baş ayrı incelenir.

P454’ün 36 kayıtlı eşleşmesi, 27 tek önerisi, 1 ertelemesi ve 49 kontrolü ayrı denetlendi. Hedef dışı 13 K04 önerisi puanlanmadı. Önceki deney tekrar çalıştırılmadı.
42 yapay sınama geçti. Sonuçlar tek TRAIN belgesinin geliştirme kayıtlarıdır. P21 sabit. Eğitim, kalibrasyon ve kapalı TEST yok.

Tablo (yerel kayıt) · İzler (yerel kayıt) · Aşamalar (yerel kayıt) · Önceki kontroller (yerel kayıt) · [Sonuç](runs/20261218T215938675069Z/result.json) · [Makbuz](runs/20261218T215938675069Z/receipt.json)
