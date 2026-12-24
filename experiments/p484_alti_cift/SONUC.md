# P484 · Altı çift ve kaynak desteği

**Altı çiftin 0 tanesi tek yola indi.** 6 çoklu soru kaldı. Önceki 351 tek yoldan 351 tanesi korundu.

| 389 soruda koşul | Tek yol | Çoklu | Ajan tercihi | Kaynak yolu | Kök ve tür kaybı |
|---|---:|---:|---:|---:|---:|
| P483 | 351 | 6 | 348 | 122 | 0 |
| İki yerel öneri zorunlu olsaydı | 353 | 4 | 348 | 121 | 0 |
| P484 çekim karşılaştırması | 351 | 6 | 348 | 122 | 0 |

Yerel öneri satırı olası kaybı göstermek içindir. P484 bu satırdan seçim devralmaz.

| Konum | Yazım | Sol / sağ | Yalnız sol | Yalnız sağ | İkisi | Yol | Gerekçe |
|---|---|---|---:|---:|---:|---:|---|
| 3.307.157/1 | babayım | yalın / yönelme | 0 | 0 | 6 | 2 | Tanık yazımlar iki yolu da taşıyor |
| 2.1.4266/4 | kapatmadan | ettirgen / gövde | 0 | 0 | 44 | 2 | Tanık yazımlar iki yolu da taşıyor |
| 2.1.6734/6 | kapatmadan | ettirgen / gövde | 0 | 0 | 44 | 2 | Tanık yazımlar iki yolu da taşıyor |
| 3.273.2/2 | bulunmadan | edilgen / gövde | 0 | 15 | 331 | 2 | Aynı ailede iki çözümlemeli başka biçim var |
| 1.1.380/2 | alma | olumsuz emir / eylem adı | — | — | — | 2 | Hitap ve aktarım önerisi ayrı tutuldu |
| 3.368.43/6 | sağlayacaktır | kişi / bildirme sırası | 0 | 0 | 92 | 2 | Tanık yazımlar iki yolu da taşıyor |

Tanıklar farklı belgelerdeki yazım ve aday kayıtlarıdır. Aday bulunması o yolun kullanıldığını kanıtlamaz. Emir için sözcük sıklığından anlam çıkarılmadı.

- Kaynak kaybı · 0
- Ajan kaybı · 0
- Kök ve tür kaybı · 0
- Tek yol kaybı · 0

## 357 soruda kaynak karşılaştırması

| Durum | P483 | P484 |
|---|---:|---:|
| kaynak destekli | 122 | 122 |
| kaynak adayı yok | 7 | 7 |
| kaynak adayı var, destek dışı | 218 | 218 |
| kaynak tanımsız | 8 | 8 |
| kaynak etiketi desteklenmiyor | 2 | 2 |

## P483’te adaylarda bulunup destek dışı kalan 218 soru

Aşağıdaki sayılar fiziksel yol farkını gösterir. Aynı soruda birden fazla fark varsa tek satırda birleştirilir.

- geniş zaman ve -ken · 156
- -madan ve eylem adı · 20
- istek kipi · 17
- aynı ek etiketleri, farklı anahtar · 9
- diğer kök veya tür farkı · 9
- ek fiil ve -ken · 5
- diğer ek farkı · 2

24 çiftte 0 ayrışma, hedefler dışında 0 daralma. 44 yapay sınama geçti. 383 bağ uyumu ve altı açık ilişki önceki kayıttan gelir. Önceden incelenmiş TRAIN örnekleri bağımsız doğruluk vermez. P21, etiket ve üretim değişmedi. Eğitim, kalibrasyon ve kapalı TEST yok.

Altı çift (yerel kayıt) · Tanıklar (yerel kayıt) · Kaynak (yerel kayıt) · Öneriler (yerel kayıt) · 389 soru (yerel kayıt) · 351 kontrol (yerel kayıt) · Altı açık (yerel kayıt) · Diğer izler (yerel kayıt) · Sonuç (yerel kayıt) · Karşılaştırma (yerel kayıt) · Sınamalar (yerel kayıt) · Girdiler (yerel kayıt) · İzler (yerel kayıt) · [Makbuz](runs/20261220T190450116921Z/receipt.json)
