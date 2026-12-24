# P497 · 26 eski dalın ortak denetimi

26 dalın 26 tanesi için kayıt bulundu. TRAIN bölümünde 348 hedefin 186 tanesinde tek, 65 tanesinde birden çok ortak yol var. Ayrı kayıtlardaki dolu öneriler 0 hedefte ayrıştı.

Bu sayım eski denemelerin aday uyumunu gösterir. Aynı sözcük için farklı görevler ölçülmüş olabilir. Yeni model doğruluğu veya doğrulanmış kural sayısı olarak kullanılamaz.

## Kayıt birimleri

P475’in 539 satırındaki 310 ana adres için 349 eski kayıt alındı. 44 ikilemede ikinci sözcükler de ayrıldığında 393 iz var. Dört CALIB çiftinin sekiz sözcüğü ana TRAIN sonuçlarından ayrı tutuldu.

| TRAIN hedeflerinin durumu | Adet |
|---|---:|
| aynı | 15 |
| daralma | 1 |
| iz uyuşmazlığı | 3 |
| tek kayıt | 235 |
| yol yok | 94 |

P496 ile adresi ve yazımı ortak 20 hedef var. Her iki tarafta öneri bulunanlardan 0 tanesi aynı, 0 tanesi kısmen örtüşüyor, 0 tanesinde ortak yol yok. Önerisiz taraf uyum olarak sayılmadı.

## Bağlantı denetimi

3.532 P441 bağlantısının 3520 tanesinde iki uç birlikte P416 biçimlerini destekliyor. 12880 eski aday çiftinin 0 tanesi iki koşulu birlikte geçemedi. 423 bağlantıda K05.4 çoğul ve ilgi biçimi görüldü. Sahip sayısı kanıtlanmış sayılmadı.

| Ek önerilerle bağ karşılaştırması | Bağ |
|---|---:|
| karşılaştırılamaz | 3516 |
| ortak | 4 |
| uygun çift yok | 12 |

## Dal dökümü

| Dal | Birim | TRAIN | Yol desteği | Çoklu | Bağ | Eksik veya uyumsuz yol | CALIB |
|---|---|---:|---:|---:|---:|---:|---:|
| K01.1 | sözcük | 3 | 3 | 0 | 0 | 0 | 0 |
| K03.1 | bağlantı ucu | 3532 | 3520 | 1942 | 0 | 0 | 0 |
| K03.2 | bağlantı ucu | 3532 | 3520 | 1460 | 0 | 0 | 0 |
| K03.3 | sözcük | 20 | 7 | 4 | 0 | 0 | 0 |
| K04.1 | sözcük | 29 | 26 | 6 | 0 | 0 | 0 |
| K04.2 | sözcük | 17 | 1 | 0 | 0 | 0 | 0 |
| K04.3 | sözcük | 29 | 15 | 6 | 0 | 0 | 0 |
| K05.1 | sözcük | 7 | 7 | 0 | 0 | 0 | 0 |
| K05.2 | sözcük | 7 | 6 | 0 | 0 | 0 | 0 |
| K05.3 | sözcük | 7 | 6 | 0 | 0 | 0 | 0 |
| K05.4 | biçim kontrolü | 3532 | 423 | 166 | 0 | 0 | 0 |
| K08.1 | sözcük | 3 | 3 | 3 | 0 | 0 | 0 |
| K08.2 | sözcük | 15 | 15 | 13 | 0 | 3 | 0 |
| K08.3 | sözcük | 26 | 26 | 7 | 0 | 0 | 0 |
| K08.4 | sözcük | 1 | 1 | 0 | 0 | 0 | 0 |
| K11.1 | sözcük | 40 | 33 | 2 | 0 | 0 | 4 |
| K11.2 | sözcük | 40 | 33 | 2 | 0 | 0 | 4 |
| K13.6 | sözcük | 24 | 24 | 2 | 0 | 0 | 0 |
| K15.2 | sözcük | 37 | 37 | 18 | 0 | 0 | 0 |
| K15.3 | sözcük | 7 | 7 | 7 | 0 | 0 | 0 |
| K16.2 | sözcük | 4 | 4 | 0 | 0 | 0 | 0 |
| K18.1 | ilişki | 5 | 0 | 0 | 5 | 0 | 0 |
| K18.2 | ilişki | 7 | 0 | 0 | 7 | 0 | 0 |
| K19.1 | sözcük | 86 | 37 | 9 | 0 | 0 | 0 |
| K19.2 | sözcük | 10 | 7 | 0 | 0 | 0 | 0 |
| K19.3 | sözcük | 10 | 10 | 0 | 0 | 0 | 0 |

K18.1 ve K18.2 için yalnız ilişki ölçülür. K03.1, K03.2 ve K05.4 aynı bağlantıları farklı açılardan sayar. K05.1–3 ve K19.2–3 seçenekleri birbirine eklenmez.

35 yapay sınama geçti. P496’daki 10 çoklu adres, altı açık ilişki ve 60 varlık kontrolü korundu. Üç yazım ve 52 eski aday eksiği ayrı. Model, P21 ve etiketler sabit. Eğitim, kalibrasyon ve kapalı TEST yok.

26 dal (yerel kayıt) · Adresler (yerel kayıt) · Uyarılar (yerel kayıt) · Kesişimler (yerel kayıt) · Bağlantılar (yerel kayıt) · Koruma (yerel kayıt) · Ölçümler (yerel kayıt) · [Makbuz](runs/20261220T221748978783Z/receipt.json)
