# P556 · Üç koşul yapısında iyelik, öbek sınırı ve yüklem

27512 TRAIN cümlesinde 109 yüzey geçişi. Kaynak yolu eş çiftte olan 22 konumun 22’si önceki grupta, 0 tanesi bu grubun dışında.
Birlikte değerlendirildiğinde önceki seçimler 22/22, geri kazanımlar 17/17, kontrol 142/142, panel 489/489.

## Kapsam

| Yazım | Geçiş | Aday çifti var | Kaynak çiftte | 22 dışında | Diğer eylem adı veya gelecek | Kaynak adayı eksik |
|---|---:|---:|---:|---:|---:|---:|
| takdirde | 28 | 22 | 22 | 0 | 0 | 1 |
| hâlinde | 0 | 0 | 0 | 0 | 0 | 0 |
| halinde | 47 | 0 | 0 | 0 | 14 | 0 |
| durumunda | 34 | 0 | 0 | 0 | 22 | 1 |

“Halinde” ve “hâlinde” aynı başlık altında iki yazımdır. Kaynakta eylem adı veya gelecek sıfat-fiili bulunanlar ayrıca gösterilir. Kapsam sütunları kesişebilir.

Birbirini dışlayan sayım grupları

- eş çift · 22
- kaynak adayı yok · 2
- çift dışı kaynak · 85

## İki yönde karşılaştırma

| Küme | Kol | Konum | Doğru giriş korundu | Doğru bozuldu | Yanlıştan düzeldi | Girişe bağlı kaldı |
|---|---|---:|---:|---:|---:|---:|
| önceki 22 | P555 | 22 | 22 | 0 | 19 | 3 |
| önceki 22 | Yalnız kişi | 22 | 22 | 0 | 22 | 0 |
| önceki 22 | Birlikte | 22 | 22 | 0 | 20 | 2 |
| diğer TRAIN | P555 | 0 | 0 | 0 | 0 | 0 |
| diğer TRAIN | Yalnız kişi | 0 | 0 | 0 | 0 | 0 |
| diğer TRAIN | Birlikte | 0 | 0 | 0 | 0 | 0 |

Her konum, kaynak çiftinin iki ucundan ayrı ayrı başlatıldı. Doğru başlangıç ve ters başlangıç aynı konumu kullanır. Kişi kolu, önceki 22 örneğin dağılımından çıkarılmış bir varsayımdır. Birlikte kolu P555’in ortak kararını korur. Ek oy için tek çift, doğrulanmış işaret, açık sınır ve yüklemde kişi uyumu gerekir. Kişi farkı tek başına hata sayılmaz.

22 dışındaki grupta hem ad hem sıfat-fiil kaynağı görülen iyelik kişileri · yok.

## Koruma ve bağ izi

- P555’in 22 başlangıç seçimi yeniden kurulduğunda 22/22 uyum. Aynı bağ izi 22/22.
- Birlikte kolunda kaybedilen önceki seçimler · yok. Kaybedilen geri kazanımlar · yok.
- P555 karşılaştırmasında ilk seçim 18/18, eski yanıttan geri kazanım 17/18. Önceki 21 bağda yerel eylem 21/21, açık yüklem 20/20. İki soru 2/2.
- 146 kontrolün 3 konumunda koşul dalı var. Kontrol kaybı · yok. P555 tekrarında doğru sıfat-fiiller 110/110 ve karşıtlar 9/9.
- Panelde DEV 390/412, P225 web 99/103. İki başlangıçta 515/515 aynı anahtar ve ID dizisi, 0 etkin koşul konumu. Bu panel önceki seçimleri denetler.

Kaynak yolu uyumu, bir yüklem adayının gösterdiği konumdaki kayıtlı çözümlemenin adaylar arasında bulunmasıdır. Yeni bağlar için bağımsız sözdizimi referansı yok. Sonuçlar TRAIN ve geliştirme kontrollerine aittir. Eğitim, kalibrasyon, kapalı TEST ve üretim değişikliği yok.

Bağlantılar (yerel kayıt) · Tüm geçişler (yerel kayıt) · Çiftler (yerel kayıt) · Tüm kaynak türleri (yerel kayıt) · Eş çift dağılımı (yerel kayıt) · Karşıt türler (yerel kayıt) · Kollar (yerel kayıt) · 22 konum (yerel kayıt) · 17 önceki kazanım (yerel kayıt) · Kontroller (yerel kayıt) · İki soru (yerel kayıt) · Panel (yerel kayıt) · [Sonuç](runs/20261223T172506849464Z/sonuclar.json) · [Makbuz](runs/20261223T172506849464Z/receipt.json)
