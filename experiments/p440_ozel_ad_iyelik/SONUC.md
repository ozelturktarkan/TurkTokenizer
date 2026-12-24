# P440 · Özel adlarda iyelik uyumu

**Benim Zina’m** · Kaynakla aynı çift P439’da yok, P440’ta var. Son durumda 1 çift var.
TRAIN’de 1 bağ değişti. Kaynakla aynı 1 çift geri geldi. 0 bağda kaynaktan farklı yeni çift var. Karşılaştırılamayan değişim sayısı 0.

Beş kayıt (yerel kayıt) · Tablo (yerel kayıt) · TRAIN (yerel kayıt) · Yeni örnekler (yerel kayıt) · Önceki örnekler (yerel kayıt) · [Sayaçlar](runs/20261218T162351519193Z/result.json) · [Makbuz](runs/20261218T162351519193Z/receipt.json)

## Beş TRAIN kaydı

Her iki sözcüğün kaynak anahtarı birlikte aranır. Son sütunlar bütün çiftlerin sayısını ve kaynakla aynı çiftin korunmasını gösterir.

| Tamlayan → baş | Kaynak baş | K04.2 | Çift sayısı | P439 | P440 |
|---|---|---|---:|---|---|
| benim → Zina'm | zina + PROPN + POSS_1_SING | var | 0 → 1 | yok | var |
| Turizmin → BM'si | bm + PROPN + POSS_3_SING | var | 1 → 1 | var | var |
| Ali'nin → Nadya'sı | nadya + PROPN + POSS_3_SING | var | 2 → 2 | var | var |
| dönemin → Cumhurbaşkanı | cumhurbaşkanı + NOUN + POSS_3_SING | var | 2 → 2 | var | var |
| kişinin → Soyadı | soyad + NOUN + POSS_3_SING | var | 4 → 4 | ölçülemedi | ölçülemedi |

- “genç , benim Zina'm gibi güzel” · Açık birinci tekil kişi ve özel ad. Beklenen yol P21’de mevcut.

- “BAŞARAN ULUSOY Turizmin BM'si olabiliriz Ulusoy” · Kısaltmanın üçüncü kişi iyeliği zaten P439 kapsamında.

- “Yandım Ali'nin güzel Nadya'sı Hürriyet Kelebek” · Aradaki sıfat korunuyor. Birden çok sol yol aynı özel ad başını destekleyebilir.

- “Ilıcak , dönemin Cumhurbaşkanı Süleyman Demirel'den” · Kaynak ortak ad yolunu taşıyor. Büyük harf özel ad seçimi için tek başına yeterli değil.

- “vermek istediğiniz kişinin Soyadı hücresi yanındaki” · Kaynak kökü soyad. Elde bulunan yollar soyadı köklü. Bu konum aday eksikliği grubunda.

## TRAIN kapsamı

18376 kayıtlı bağdan 3532 tanesi açık. K04.2 etkin olanların sayısı 184. 3404 bağda iki kaynak anahtarı da mevcut. 117 bağda en az bir kaynak yolu eksik. 11 bağ ayrıca karşılaştırılamadı.

| Ölçü | Sayı |
|---|---:|
| Kaynak çifti korundu | 2778 → 2779 |
| Daha önce korunan kaynak çifti kaybedildi | 0 |
| Değişen benzersiz içerik ve konum çifti | 1 |
| Eklenen çiftler / kaynaktan farklı ek çiftler | 1 / 0 |
| Değişen bağlarda birden çok çift kaldı | 0 |
| Tüm açık bağlarda birden fazla çift / hiç çift yok | 2605 / 0 |
| P439’da geri gelen 10 kaynak çifti korundu | 10 |
| P419 RF’deki 22 eski baş anahtarı korundu | 22 |

## Yeni tasarımlar

Olumlu örnekte hedeflenen zamir ve özel adın aynı çiftte kalması aranır. Uyumsuz örnekte adresteki herhangi bir çift risk sayılır. Aday eksikliği veya bölünmüş yazım, doğru ret sayılmaz.

| Grup | Olumlu | İki aday var | Korundu | Uyumsuz | İki aday var | Riskli adres | K04.2 etkin |
|---|---:|---:|---:|---:|---:|---:|---:|
| Zina ve Nadya | 10 | 10 | 6 → 10 | 40 | 40 | 6 → 6 | 12 |
| Kıvrımlı kesme | 5 | 5 | 3 → 5 | 0 | 0 | 0 → 0 | 3 |
| Belirtme hâli | 5 | 5 | 5 → 5 | 0 | 0 | 0 → 0 | 0 |
| İzmir | 5 | 5 | 5 → 5 | 0 | 0 | 0 → 0 | 0 |

Olumlu örneklerde 6 yeni koruma ve 0 kayıp görüldü. Uyumsuz kontrollerde 0 yeni riskli adres var. Tüm tasarımlarda beklenen çift dışında eklenen çift sayısı 0.

| Kod | Öbek | Beklenti | K04.2 | P439 | P440 | Durum |
|---|---|---|---|---|---|---|
| T01 | Benim Zina'm | uyumlu | var | yok | var | Tek çift |
| T02 | Benim Zina'n | uyumsuz | yok | yok | yok | Bağ kurulmadı |
| T03 | Benim Zina'sı | uyumsuz | var | var | var | Yanlış bağ riski |
| T04 | Benim Zina'mız | uyumsuz | yok | yok | yok | Bağ kurulmadı |
| T05 | Benim Zina'nız | uyumsuz | yok | yok | yok | Bağ kurulmadı |
| T06 | Senin Zina'm | uyumsuz | yok | yok | yok | Bağ kurulmadı |
| T07 | Senin Zina'n | uyumlu | var | yok | var | Tek çift |
| T08 | Senin Zina'sı | uyumsuz | var | var | var | Yanlış bağ riski |
| T09 | Senin Zina'mız | uyumsuz | yok | yok | yok | Bağ kurulmadı |
| T10 | Senin Zina'nız | uyumsuz | yok | yok | yok | Bağ kurulmadı |
| T11 | Onun Zina'm | uyumsuz | yok | yok | yok | Bağ kurulmadı |
| T12 | Onun Zina'n | uyumsuz | yok | yok | yok | Bağ kurulmadı |
| T13 | Onun Zina'sı | uyumlu | var | var | var | Rakip var |
| T14 | Onun Zina'mız | uyumsuz | yok | yok | yok | Bağ kurulmadı |
| T15 | Onun Zina'nız | uyumsuz | yok | yok | yok | Bağ kurulmadı |
| T16 | Bizim Zina'm | uyumsuz | yok | yok | yok | Bağ kurulmadı |
| T17 | Bizim Zina'n | uyumsuz | yok | yok | yok | Bağ kurulmadı |
| T18 | Bizim Zina'sı | uyumsuz | var | var | var | Yanlış bağ riski |
| T19 | Bizim Zina'mız | uyumlu | yok | var | var | Tek çift |
| T20 | Bizim Zina'nız | uyumsuz | yok | yok | yok | Bağ kurulmadı |
| T21 | Sizin Zina'm | uyumsuz | yok | yok | yok | Bağ kurulmadı |
| T22 | Sizin Zina'n | uyumsuz | yok | yok | yok | Bağ kurulmadı |
| T23 | Sizin Zina'sı | uyumsuz | yok | yok | yok | Bağ kurulmadı |
| T24 | Sizin Zina'mız | uyumsuz | yok | yok | yok | Bağ kurulmadı |
| T25 | Sizin Zina'nız | uyumlu | yok | var | var | Tek çift |
| T26 | Benim Nadya'm | uyumlu | var | yok | var | Tek çift |
| T27 | Benim Nadya'n | uyumsuz | yok | yok | yok | Bağ kurulmadı |
| T28 | Benim Nadya'sı | uyumsuz | var | var | var | Yanlış bağ riski |
| T29 | Benim Nadya'mız | uyumsuz | yok | yok | yok | Bağ kurulmadı |
| T30 | Benim Nadya'nız | uyumsuz | yok | yok | yok | Bağ kurulmadı |
| T31 | Senin Nadya'm | uyumsuz | yok | yok | yok | Bağ kurulmadı |
| T32 | Senin Nadya'n | uyumlu | var | yok | var | Tek çift |
| T33 | Senin Nadya'sı | uyumsuz | var | var | var | Yanlış bağ riski |
| T34 | Senin Nadya'mız | uyumsuz | yok | yok | yok | Bağ kurulmadı |
| T35 | Senin Nadya'nız | uyumsuz | yok | yok | yok | Bağ kurulmadı |
| T36 | Onun Nadya'm | uyumsuz | yok | yok | yok | Bağ kurulmadı |
| T37 | Onun Nadya'n | uyumsuz | yok | yok | yok | Bağ kurulmadı |
| T38 | Onun Nadya'sı | uyumlu | var | var | var | Rakip var |
| T39 | Onun Nadya'mız | uyumsuz | yok | yok | yok | Bağ kurulmadı |
| T40 | Onun Nadya'nız | uyumsuz | yok | yok | yok | Bağ kurulmadı |
| T41 | Bizim Nadya'm | uyumsuz | yok | yok | yok | Bağ kurulmadı |
| T42 | Bizim Nadya'n | uyumsuz | yok | yok | yok | Bağ kurulmadı |
| T43 | Bizim Nadya'sı | uyumsuz | var | var | var | Yanlış bağ riski |
| T44 | Bizim Nadya'mız | uyumlu | yok | var | var | Tek çift |
| T45 | Bizim Nadya'nız | uyumsuz | yok | yok | yok | Bağ kurulmadı |
| T46 | Sizin Nadya'm | uyumsuz | yok | yok | yok | Bağ kurulmadı |
| T47 | Sizin Nadya'n | uyumsuz | yok | yok | yok | Bağ kurulmadı |
| T48 | Sizin Nadya'sı | uyumsuz | yok | yok | yok | Bağ kurulmadı |
| T49 | Sizin Nadya'mız | uyumsuz | yok | yok | yok | Bağ kurulmadı |
| T50 | Sizin Nadya'nız | uyumlu | yok | var | var | Tek çift |
| T51 | Benim Zina’m | uyumlu | var | yok | var | Tek çift |
| T52 | Senin Zina’n | uyumlu | var | yok | var | Tek çift |
| T53 | Onun Zina’sı | uyumlu | var | var | var | Rakip var |
| T54 | Bizim Zina’mız | uyumlu | yok | var | var | Tek çift |
| T55 | Sizin Zina’nız | uyumlu | yok | var | var | Tek çift |
| T56 | Benim Zina'mı | uyumlu | yok | var | var | Tek çift |
| T57 | Senin Zina'nı | uyumlu | yok | var | var | Tek çift |
| T58 | Onun Zina'sını | uyumlu | yok | var | var | Rakip var |
| T59 | Bizim Zina'mızı | uyumlu | yok | var | var | Tek çift |
| T60 | Sizin Zina'nızı | uyumlu | yok | var | var | Tek çift |
| T61 | Benim İzmir'im | uyumlu | yok | var | var | Tek çift |
| T62 | Senin İzmir'in | uyumlu | yok | var | var | Tek çift |
| T63 | Onun İzmir'i | uyumlu | yok | var | var | Rakip var |
| T64 | Bizim İzmir'imiz | uyumlu | yok | var | var | Tek çift |
| T65 | Sizin İzmir'iniz | uyumlu | yok | var | var | Tek çift |

## Sınırlar

Önceki 45 beklentinin kayıtlı bağlantılarında 0 değişim. Önceden açık kalan riskler G02, G07, G17. Üç yazım kontrolü ve 52 aday eksikliği kontrolü ayrı tutuldu.

48 yapay denetim geçti. Bir çifti korumak, o ilişkiyi bağımsız olarak doğrulamaz. Etiket, üretim seçimi, P21, eğitim ve kalibrasyon değişmedi. Kapalı TEST açılmadı.
