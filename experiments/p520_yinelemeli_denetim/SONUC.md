# P520 · Yinelemeli morfolojik hata denetimi

**295.907 TRAIN konumunda 18 kısmi kural dalı ve altı bağlı aşama aynı taramada çalıştı.** Tam ve artımlı kararlar her geçişte aynı çıktı. Hem kazanç sağlayan hem de izlenen gerilemeleri önleyen koşul çıkmadı. Otomatik değişiklik yapılmadı.

İndeks dahil artımlı hesaplama 0,2387 saniye daha kısa. Ortak hazırlık ve ilk kararla birlikte hesaplanan süreler tam taramada 42,8465 sn, artımlı yöntemde 42,6079 sn.

## Karar karşılaştırması

A yerel zarf, B öbek ve yüklem, C kişi denetimli B, D ortak dallarla C, E daha geniş dal oylarıyla C, F ise kişi denetimi ve ortak dallarla A. Gerilemelerin dayanağı her satırda A koşuludur.

| Koşul | Tek | Doğru | Yanlış | Teklerde uyum | Çoklu | Çelişki | Sessiz | Yeni doğru | Doğru kaybı | Yeni yanlış | Düzeltilen yanlış¹ | Eski doğruya ters¹ | Karar |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| A | 42 | 41 | 1 | %97,62 | 0 | 0 | 295865 | 0 | 0 | 0 | 0 | 0 | temel |
| B | 89 | 58 | 31 | %65,17 | 0 | 0 | 295818 | 17 | 0 | 31 | 0 | 4 | gerileme |
| C | 49 | 37 | 12 | %75,51 | 0 | 40 | 295818 | 6 | 10 | 12 | 0 | 2 | gerileme |
| D | 2990 | 2231 | 715 | %75,73 | 2466 | 40 | 290411 | 2200 | 10 | 715 | 3 | 74 | gerileme |
| E | 8485 | 5877 | 2538 | %69,84 | 4612 | 100 | 282710 | 5846 | 10 | 2538 | 14 | 246 | gerileme |
| F | 2973 | 2225 | 704 | %75,96 | 2466 | 10 | 290458 | 2194 | 10 | 703 | 3 | 72 | gerileme |

¹ Son iki sayı, kayıtlı seçici kararının üzerine tek öneri yazılsaydı oluşacak farkları gösterir. Uyum paydası kaynak yolu bulunan tek önerilerdir. Çoklu listede doğru yolun bulunması tek başarı sayılmaz.

Kaynak yolu bulunan 287.389, aday eksiği olan 8.050, değerlendirme dışında 468 konum var. Aday eksikleri ve kapsam dışı kayıtlar yanlış sayılmadı.

## Koruma denetimi

| Koşul | Kişi ile çelişen tek yol | Kaybedilen doğru zarf | Panelde eski doğruya ters |
|---|---:|---:|---:|
| A | 0 / 1834 | 0 / 41 | 0 / 257 |
| B | 19 / 1834 | 0 / 41 | 4 / 257 |
| C | 0 / 1834 | 10 / 41 | 2 / 257 |
| D | 0 / 1834 | 10 / 41 | 2 / 257 |
| E | 0 / 1834 | 10 / 41 | 2 / 257 |
| F | 0 / 1834 | 10 / 41 | 0 / 257 |

Önceki 1.834 kişi, 41 zarf ve 257 doğru seçici kaydının ortak kapsama girenleri yukarıda. Sessizlik ve çelişki kişi kararını değiştirmiyor. Tek zarf kararının kaybı ayrıca sayılıyor.

19.252 kişi kaydının 1 tanesi ortak kapsamın dışında. 13.108 konumda dal oyu var. Bunların 423 tanesinde kişi incelemesi de çalıştı. 13.166 konumda en az bir koşul A’dan ayrıldı.

## Hız ve sınırlar

Ortak kanıt 42,4617 sn, ilk karar 0,0503 sn, indeks 0,0279 sn. Altı geçişin ortanca süreleri toplamı tam 0,3345 sn, artımlı 0,0679 sn. İki yöntemin üçer tekrarını ve iz yazımını içeren gerçek tarama 44,6238 sn. Kaynak karşılaştırması ve tablo hazırlığı 14,8224 sn.

Bu ölçüm sabit adaylar ve kanıtlarla karar değişimini kapsar. Ham metin, aday veya kanıt üreticisi değişirse yeniden tarama gerekir. TRAIN uyumu yeni belgelerde bağımsız doğruluk ölçmez. P21, etiketler ve modeller değişmedi. Kapalı TEST kullanılmadı.

33 yapay sınama geçti. Önceki dal ve kişi izleriyle karşılaştırma ve başlangıca dönüş doğrulandı.

Koşullar (yerel kayıt) · Korumalar (yerel kayıt) · Kişi aşamaları (yerel kayıt) · 18 dal (yerel kayıt) · Süreler (yerel kayıt) · Farklar (yerel kayıt) · Ölçüm (yerel kayıt) · Denetimler (yerel kayıt) · [Sonuç](runs/20261222T003228266107Z/result.json) · [Makbuz](runs/20261222T003228266107Z/receipt.json)
