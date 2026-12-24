# P544 · Ortak ağırlıklar ve ek sütunlar

P543’ün 20.927 kayıtlı A ve B seçimi ile referans kayıpları yeniden doğrulandı. Yeni eğitim, A2 kalibrasyonu ve model seçimi yapılmadı.

**Ana değerlendirmede** 7.053 konumun 6 tanesinde A ve B ayrıştı. A’dan yalnız ortak B ağırlıklarına geçince net +2, ek sütunlar açılınca net +2 eşleşme değişimi oldu. 105 işaretli konumda ek sütunlar 2 seçimi değiştirdi.

Üç iç roldeki **307 işaretli konumda** B’nin ek sütunları 3 kazanım ve 1 kayıp getirdi. 0 değişimde iki yol da kaynakla uyuşmadı. A ve B aynı kararı verdiği hâlde ara adımda değişen 1 konum var.

A eski ortak ağırlıkları, C yalnız B’nin ortak ağırlıklarını, B kendi ortak ve ek ağırlıklarını kullanır. D yalnız tanı için A’nın ortak ağırlıklarına B’nin ek sütunlarını ekler. A → C ortak ağırlık değişimini, C → B puanlama sırasında ek sütunların etkisini gösterir. A → D aynı ek sütunların A üzerinde etkisini kontrol eder.

| Grup | Konum | A doğru | C doğru | B doğru | D doğru | A → C kazanç / kayıp | C → B kazanç / kayıp | A → D kazanç / kayıp |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| İç değerlendirme | 7.053 | 6.790 | 6.792 | 6.794 | 6.791 | 4 / 2 | 2 / 0 | 1 / 0 |
| İç değerlendirme, işaretli | 105 | 98 | 97 | 99 | 99 | 0 / 1 | 2 / 0 | 1 / 0 |
| A2 için ayrılan | 6.754 | 6.507 | 6.506 | 6.506 | 6.507 | 2 / 3 | 1 / 1 | 1 / 1 |
| Eşik için ayrılan | 7.120 | 6.883 | 6.877 | 6.877 | 6.884 | 1 / 7 | 0 / 0 | 1 / 0 |
| Üç rol birlikte | 20.927 | 20.180 | 20.175 | 20.177 | 20.182 | 7 / 12 | 3 / 1 | 3 / 1 |
| İşaretli | 307 | 296 | 295 | 297 | 298 | 0 / 1 | 3 / 1 | 3 / 1 |
| -madan / -meden | 42 | 38 | 37 | 38 | 38 | 0 / 1 | 1 / 0 | 0 / 0 |
| -ca / -ce / -ça / -çe | 265 | 258 | 258 | 259 | 260 | 0 / 0 | 2 / 1 | 3 / 1 |
| İşaretsiz | 20.620 | 19.884 | 19.880 | 19.880 | 19.884 | 7 / 11 | 0 / 0 | 0 / 0 |
| 21 değişim | 21 | 12 | 8 | 9 | 13 | 7 / 11 | 2 / 1 | 2 / 1 |
| 83 eski kayıp | 83 | 83 | 83 | 83 | 83 | 0 / 0 | 0 / 0 | 0 / 0 |
| 17 eski kazanım | 17 | 0 | 1 | 1 | 0 | 1 / 0 | 0 / 0 | 0 / 0 |

Toplamlar iç içe geçer. Üç rol birlikte yalnız tanı amaçlıdır. 21 değişimin üçü 307 konumun içinde. İşaretsiz 18 değişimde B’nin ek sütunları puana girmedi.

20.672 ek sütunun 787 tanesi en az bir adayda kullanıldı. 787 sütun en az bir konumda adayların yalnız bir kısmında görüldü. 307 işaretli konumda en az bir eğitim sütunu bulundu. Bir sütunun görünmesi tek başına kararın değişmesini gerektirmez.

## Değişen 21 karar

Puan farkı, B’nin seçtiği adayın puanından A’nın seçtiği adayın puanı çıkarılarak hesaplandı. Pozitif katkı B’nin seçtiği adayı destekler. Adım, birinci sıranın değiştiği yeri gösterir. İki adımda değişim varsa C üçüncü bir aday seçmiştir.

| Sözcük | Konum | Sonuç | Karar değişimi | Ortak katkı | Ek katkı | Yapı | Sol | Sağ |
|---|---|---|---|---:|---:|---:|---:|---:|
| Düzce | 3.347.48/3 | kazanım | ek adımda | -0,46909 | +1,37684 | +1,23150 | +0,14535 | +0,00000 |
| ahmakça | 3.257.9/11 | kayıp | ek adımda | -0,80090 | +1,13086 | +0,95802 | +0,17284 | +0,00000 |
| geldiğince | 3.271.27/29 | kazanım | ek adımda | -0,29520 | +0,60631 | +0,41304 | +0,19327 | +0,00000 |
| getirecek | 1.18.42/10 | kazanım | ortak adımda | +0,14886 | +0,00000 | +0,00000 | +0,00000 | +0,00000 |
| anlattıkları | 3.131.115/13 | kazanım | ortak adımda | +0,18344 | +0,00000 | +0,00000 | +0,00000 | +0,00000 |
| çok | 3.214.19/10 | kazanım | ortak adımda | +0,02730 | +0,00000 | +0,00000 | +0,00000 | +0,00000 |
| karşı | 3.303.39/13 | kazanım | ortak adımda | +0,01320 | +0,00000 | +0,00000 | +0,00000 | +0,00000 |
| istedikleri | 3.322.35/5 | kayıp | ortak adımda | +0,21383 | +0,00000 | +0,00000 | +0,00000 | +0,00000 |
| İŞLETMECİNİN | 3.10.17/0 | kazanım | ortak adımda | +0,05248 | +0,00000 | +0,00000 | +0,00000 | +0,00000 |
| çıkartacağı | 3.118.3/34 | kayıp | ortak adımda | +0,08235 | +0,00000 | +0,00000 | +0,00000 | +0,00000 |
| ifadeleri | 3.271.27/23 | kayıp | ortak adımda | +0,09364 | +0,00000 | +0,00000 | +0,00000 | +0,00000 |
| kiminiz | 3.271.45/3 | kazanım | ortak adımda | +0,01074 | +0,00000 | +0,00000 | +0,00000 | +0,00000 |
| güzel | 3.274.3/10 | kayıp | ortak adımda | +0,10638 | +0,00000 | +0,00000 | +0,00000 | +0,00000 |
| değil | 3.138.86/4 | kayıp | ortak adımda | +0,07171 | +0,00000 | +0,00000 | +0,00000 | +0,00000 |
| Sayar | 3.138.96/5 | kayıp | ortak adımda | +0,07092 | +0,00000 | +0,00000 | +0,00000 | +0,00000 |
| günleri | 3.155.27/10 | kayıp | ortak adımda | +0,08051 | +0,00000 | +0,00000 | +0,00000 | +0,00000 |
| kitabı | 3.156.23/7 | kayıp | ortak adımda | +0,03763 | +0,00000 | +0,00000 | +0,00000 | +0,00000 |
| istemediklerinden | 3.220.15/21 | kayıp | ortak adımda | +0,10887 | +0,00000 | +0,00000 | +0,00000 | +0,00000 |
| dinamit | 3.220.15/26 | kayıp | ortak adımda | +0,09569 | +0,00000 | +0,00000 | +0,00000 | +0,00000 |
| sonra | 3.40.28/5 | kazanım | ortak adımda | +0,04093 | +0,00000 | +0,00000 | +0,00000 | +0,00000 |
| ister | 3.78.8/2 | kayıp | ortak adımda | +0,17155 | +0,00000 | +0,00000 | +0,00000 | +0,00000 |

A ve B birlikte eğitilmedi. Her ikisi aynı veride ayrı ayrı öğrenildi. Bu ayrım ek sütunların sabit ağırlıklarla puana katkısını ölçer. Ortak ağırlıkların eğitim sırasında neden değiştiğini tek başına belirlemez. İç veri, bağımsız başarı ve BPE üstünlüğü iddiası sağlamaz.

21 değişim (yerel kayıt) · 307 konum (yerel kayıt) · 100 kontrol (yerel kayıt) · 20.672 sütun (yerel kayıt) · Grup ölçüleri (yerel kayıt) · [Sonuç verisi](runs/20261223T030121696546Z/result.json) · [Makbuz](runs/20261223T030121696546Z/receipt.json)
