# P439 · K04.2 ve iyelik kişisi

**Benim suç duyurum** · Beklenen çift önce yok, sonra var. Son durum — Tek çift kaldı.
TRAIN’de 3532 açık bağın 184 tanesinde K04.2 etkin. 10 bağda aday çifti kümesi değişti. 10 kaynak çifti geri geldi. 0 bağda kaynaktan farklı yeni çift var.

Tasarım izi (yerel kayıt) · TRAIN izi (yerel kayıt) · Tablo (yerel kayıt) · Değişimler (yerel kayıt) · [Sayaçlar](runs/20261218T160529126873Z/result.json) · [Makbuz](runs/20261218T160529126873Z/receipt.json)

## Tasarlanmış cümleler

45 ilişki beklentisi içinde 20 olumlu, 25 olumsuz kontrol var. Her iki beklenen ucu da mevcut ve tamamlanmış olumlu örnek sayısı 20. Bağ süzgeçlerinden sonra korunan olumlu çift sayısı 17 → 18. Kaybedilen olumlu çift sayısı 0. Olumsuz kontrolde açık kalan hatalı adres sayısı 3 → 3. Yeni risk sayısı 0.

İlk iki sonuç sütunu bağ varsayılınca, son iki sütun önceki bağlantı kararından sonra kalan çifti gösterir. Olumsuz kontrolde aynı adreste herhangi bir çiftin kalması risktir. Birden fazla çift varsa seçim belirsizdir.

| Kod | Örnek ve beklenen bağ | K04.2 | Koşullu eski | Koşullu yeni | Eski | Yeni | Yeni durum |
|---|---|---|---|---|---|---|---|
| A · P421 | + Evin → kapısı | var | var | var | yok | yok | Bağ ertelendi |
| B · P421 | + Evin → kapısı | var | var | var | var | var | Tek çift kaldı |
| C · P421 | + Benim → duyurum | var | yok | var | yok | var | Tek çift kaldı |
| D · P421 | + Benim → bulunmamı | yok | yok | yok | yok | yok | Kapsam engeli |
| D · P421 | − Benim → duyurusunda | yok | var | var | yok | yok | Bağ ertelendi |
| G01 · Duyuru · uyumsuz | − Benim → duyurun | yok | yok | yok | yok | yok | Bağ yok |
| G02 · Duyuru · uyumsuz | − Benim → duyurusu | var | var | var | var | var | Yanlış bağ riski |
| G03 · Duyuru · uyumsuz | − Benim → duyurumuz | yok | yok | yok | yok | yok | Bağ yok |
| G04 · Duyuru · uyumsuz | − Benim → duyurunuz | yok | yok | yok | yok | yok | Bağ yok |
| G05 · Duyuru · uyumsuz | − Senin → duyurum | yok | yok | yok | yok | yok | Bağ yok |
| G06 · Duyuru · uyumlu | + Senin → duyurun | yok | var | var | var | var | Tek çift kaldı |
| G07 · Duyuru · uyumsuz | − Senin → duyurusu | var | var | var | var | var | Yanlış bağ riski |
| G08 · Duyuru · uyumsuz | − Senin → duyurumuz | yok | yok | yok | yok | yok | Bağ yok |
| G09 · Duyuru · uyumsuz | − Senin → duyurunuz | yok | yok | yok | yok | yok | Bağ yok |
| G10 · Duyuru · uyumsuz | − Onun → duyurum | yok | yok | yok | yok | yok | Bağ yok |
| G11 · Duyuru · uyumsuz | − Onun → duyurun | yok | yok | yok | yok | yok | Bağ yok |
| G12 · Duyuru · uyumlu | + Onun → duyurusu | var | var | var | var | var | Korundu, rakip var |
| G13 · Duyuru · uyumsuz | − Onun → duyurumuz | yok | yok | yok | yok | yok | Bağ yok |
| G14 · Duyuru · uyumsuz | − Onun → duyurunuz | yok | yok | yok | yok | yok | Bağ yok |
| G15 · Duyuru · uyumsuz | − Bizim → duyurum | yok | yok | yok | yok | yok | Bağ yok |
| G16 · Duyuru · uyumsuz | − Bizim → duyurun | yok | yok | yok | yok | yok | Bağ yok |
| G17 · Duyuru · uyumsuz | − Bizim → duyurusu | var | var | var | var | var | Yanlış bağ riski |
| G18 · Duyuru · uyumlu | + Bizim → duyurumuz | yok | var | var | var | var | Tek çift kaldı |
| G19 · Duyuru · uyumsuz | − Bizim → duyurunuz | yok | yok | yok | yok | yok | Bağ yok |
| G20 · Duyuru · uyumsuz | − Sizin → duyurum | yok | yok | yok | yok | yok | Bağ yok |
| G21 · Duyuru · uyumsuz | − Sizin → duyurun | yok | yok | yok | yok | yok | Bağ yok |
| G22 · Duyuru · uyumsuz | − Sizin → duyurusu | yok | yok | yok | yok | yok | Bağ yok |
| G23 · Duyuru · uyumsuz | − Sizin → duyurumuz | yok | yok | yok | yok | yok | Bağ yok |
| G24 · Duyuru · uyumlu | + Sizin → duyurunuz | yok | var | var | var | var | Tek çift kaldı |
| G25 · Ev | + Benim → evim | yok | var | var | var | var | Tek çift kaldı |
| G26 · Ev | + Senin → evin | yok | var | var | var | var | Tek çift kaldı |
| G27 · Ev | + Onun → evi | yok | var | var | var | var | Korundu, rakip var |
| G28 · Ev | + Bizim → evimiz | yok | var | var | var | var | Tek çift kaldı |
| G29 · Ev | + Sizin → eviniz | yok | var | var | var | var | Tek çift kaldı |
| G30 · Çoğul sahip | + Onların → evleri | yok | var | var | var | var | Korundu, rakip var |
| G31 · Çoğul sahip | + Çocukların → evleri | yok | var | var | var | var | Korundu, rakip var |
| G32 · İyelik ve belirtme | + Benim → evimi | yok | var | var | var | var | Tek çift kaldı |
| G33 · İyelik ve belirtme | + Senin → evini | yok | var | var | var | var | Korundu, rakip var |
| G34 · İyelik ve belirtme | + Onun → evini | yok | var | var | var | var | Korundu, rakip var |
| G35 · İyelik ve belirtme | + Bizim → evimizi | yok | var | var | var | var | Tek çift kaldı |
| G36 · İyelik ve belirtme | + Sizin → evinizi | yok | var | var | var | var | Tek çift kaldı |
| G37 · Nesne | − Onun → evi | yok | yok | yok | yok | yok | Kapsam engeli |
| G38 · Nesne | − Benim → kapıyı | yok | yok | yok | yok | yok | Bağ yok |
| G39 · Nesne | − Senin → kitabı | yok | yok | yok | yok | yok | Kapsam engeli |
| G40 · Öbek sınırı | − Benim → evim | yok | yok | yok | yok | yok | Bağ yok |

## TRAIN · aynı bağlantı ve aynı adaylar

P424’teki 18376 bağın 14738 tanesi engelli, 106 tanesi ertelenmiş. 3532 açık bağlantı 3491 ayrı içerik ve konum çiftine karşılık geliyor. K04.2 etkin olduğunda 183 ayrı bağ var. Değişenlerin 10 tanesi benzersiz.

| Ölçüm | Sayı |
|---|---:|
| İki kaynak anahtarı da adaylarda | 3404 |
| En az bir kaynak yolu adaylarda yok | 117 |
| Diğer karşılaştırılamayanlar | 11 |
| Her iki anahtar var, önceki bağlantının çiftleri arasında yok | 625 |
| Uyumlu çiftlerde yer alan kaynak | 2779 |
| Bu çiftlerden kural katmanında elenenler, eski → yeni | 11 → 1 |
| Yalnız K04.2 yüzünden elenenler, eski → yeni | 11 → 1 |
| K04.2 öncesinde diğer kuralların elediği kaynak çiftleri | 0 |
| Kaynakla aynı çift korundu, eski → yeni | 2768 → 2778 |
| Korunurken kaybedilen kaynak çifti | 0 |
| Kaynakla karşılaştırılamayan değişim | 0 |
| Eklenen çiftler | 10 |
| Eklenen ve kaynaktan farklı çiftler | 0 |
| Değişen bağlardan birden çok çiftle kalanlar | 0 |
| Son durumda çok çiftli / çiftsiz açık bağ | 2605 / 1 |

P419 RF’deki 22 koşullu bağın 22 tanesi burada bulundu. Önceki baş anahtarını koruyan bağ sayısı 22 → 22. Bu örnekler TRAIN toplamına yeniden eklenmez.

## K04.2 etkin olduğunda kişi ve sayı

İlk dört sayı iki kaynak anahtarı da mevcut olan bağlarda kaynağın sağ uç kişisine göre sayılır. Son sütun bütün ek çiftleri yeni adayın kişisine göre sayar. Tek bir bağa birden fazla çift eklenebilir.

| İyelik | Kaynak | Uyumlu çiftte | Eski | Yeni | Ek çift |
|---|---:|---:|---:|---:|---:|
| 1. tekil | 9 | 9 | 0 | 8 | 8 |
| 2. tekil | 2 | 2 | 0 | 2 | 2 |
| 3. tekil | 166 | 150 | 150 | 150 | 0 |
| 1. çoğul | 0 | 0 | 0 | 0 | 0 |
| 2. çoğul | 0 | 0 | 0 | 0 | 0 |
| 3. çoğul | 0 | 0 | 0 | 0 | 0 |
| Diğer | 0 | 0 | 0 | 0 | 0 |

## Yorum

Kaynakla aynı iki yolun korunması, bu iki sözcüğün birbirine bağlandığını kanıtlamaz. Farklı yeni çiftler yanlış kabul riski taşır. Koşullu adaylar seçilmedi. Aday yokluğu, önceki bağ kararı ve K04.2 kaybı ayrı izlenir. P418’in kişi eşleştirmesi önceden çift kurmadıysa bu deney o bağlantıyı kuramaz.

44 yapay kontrol geçti. Üç yazım ve 52 aday eksikliği kontrolü ayrı tutuldu. Bu bir geliştirme ölçümüdür. Eğitim, kalibrasyon, kapalı TEST ve üretim değişikliği yok.
