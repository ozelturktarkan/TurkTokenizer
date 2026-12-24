# P200 · P185 ve düz BPE, yeni tohumlar ve yeni belgeler

P185 girdisi bu pilotta daha düşük kayıp verdi.

Yeni tohum ve yeni belgelerde P185'in düz BPE'ye göre göreli kayıp azalması **%+0.753**. P198'de bu değer %+0.461 idi. Değişim +0.292 yüzde puan. Pozitif değer P185 lehinedir.

| Yeni tohum | P185 bit/bayt | BPE bit/bayt | Fark (P185 − BPE) | P185 ilk bayt (bit) | BPE ilk bayt (bit) |
|---:|---:|---:|---:|---:|---:|
| 201 | 3.7650 | 3.7885 | -0.0235 | 5.4012 | 5.4115 |
| 202 | 3.7835 | 3.8088 | -0.0254 | 5.3878 | 5.4019 |
| 203 | 3.8309 | 3.8684 | -0.0374 | 5.5295 | 5.5267 |

| Tohumlar | Belgeler | P185 bit/bayt | BPE bit/bayt | Fark | %95 belge aralığı | P185 lehine tohum |
|---|---|---:|---:|---:|---|---:|
| Eski | Eski DEV | 3.5888 | 3.6054 | -0.0166 | [-0.0237, -0.0091] | 2/3 |
| Yeni | Eski DEV | 3.5713 | 3.5882 | -0.0168 | [-0.0243, -0.0094] | 3/3 |
| Eski | Yeni haber | 3.7935 | 3.8070 | -0.0135 | [-0.0217, -0.0055] | 2/3 |
| Yeni | Yeni haber | 3.7931 | 3.8219 | -0.0288 | [-0.0362, -0.0212] | 3/3 |

Birincil ölçüm yeni tohum × yeni haber satırıdır. Daha düşük bit/bayt daha iyidir. Aralıklar, üç tohum sabitken belgelerin eşlenmiş biçimde 4.000 kez yeniden örneklenmesine dayanır. Önceden belirlenen üstünlük ölçütü üç tohumda aynı yön ve sıfırı dışlayan belge aralığıdır. Diğer üç satır tohum ve belge değişimini yorumlamak içindir.

P198 TRAIN örnekleri, mimari ve eğitim ayarları tekrar kullanıldı. Her model 5.897.552 parametreyle iki epoch, 384 adım, 80.834 eğitim hedef baytı ve 589.824 dolgulu konum işledi. Dış panel 512 ayrı Halk TV haberinden birer devam ve toplam 7868 hedef baytı içerir. Kaynak ve örtüşme denetiminin kapsamı material.json içinde kayıtlıdır. Sonuç bu kaynak ve bütçe için geçerlidir.
