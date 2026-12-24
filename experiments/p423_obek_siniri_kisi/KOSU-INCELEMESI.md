# P423 · Koşu incelemesi · 18 Aralık 2026

Koşu raporu (yerel kayıt) · Bağ izleri (yerel kayıt) · [Denetim kaydı](kosu_incelemesi.json) · [Denetim makbuzu](kosu_inceleme_makbuzu.json)

**“İsterseniz” eklendiğinde “dizin hizmeti”nin ayrı özne olduğu yorum zayıfladı.** Aynı önekte “isterse” kullanıldığında ayrı özne olasılığı açık kaldı. Kişi işareti, P422’de aynı paralel yapıyı veren iki örneği ayırmaya yardımcı oldu. Sözcüklerin morfolojik çözümü hâlâ açık.

## Aynı önekte değişen karar

| Devam | Kaynak | Kişi | İlk öbeği bağımsız özne sayma |
|---|---|---|---|
| denetlemek | TRAIN 2.1.3367, kısa | Kesit mastarda bitti | Ayrım yok |
| denetlemek isterseniz | Aynı TRAIN kaydı, T+ | İkinci çoğul | Zayıfladı |
| denetlemek isterse | Kurma T3 | Üçüncü tekil | Mümkün |
| engelliyor | Kurma W, “Evin kapısı…” | Üçüncü tekil | Mümkün |

İlk üç satır “Dizin hizmeti erişimini veya nesne erişimini” önekini paylaşıyor. İlk iki satır aynı doğal kaydın iki görünümü. T+ ile T3 karşılaştırmasında son sözcüğün kişi ve sayı işareti değişiyor. “İsterseniz” için dört aday da ikinci çoğulda, “isterse” için dört aday da üçüncü tekilde birleşiyor. Her sözcük tek kişi gözlemi veriyor.

W’de “Evin kapısı” yüklemin öznesi olabilir. Aynı sonuç T3’te de çıkıyor. Üçüncü tekil uyumu bir yorumun mümkün olduğunu gösterir. Örtük özne ve başka bir öbek sınırı hâlâ mümkün. İlk öbeğin ayrı özne olma olasılığı ile ilk sözcüğün ilgi eki taşıyıp taşımadığı farklı sorulardır.

## Karşı kontroller

- F3’te önbellekte bulunmayan “denetliyor” için sabit P21 iki aday verdi. İkisinin de son işareti üçüncü tekil. F2’de “denetleyin” ikinci çoğul ve ayrı özne yorumu zayıflıyor. Bu iki örnekte kip de değişiyor.
- F2 ile TEK aynı “denetleyin” yüklemini taşıyor. TEK’te ikinci nesne kolu kaldırılınca kişi uyuşmazlığı sürüyor, birleşik işaret ayrım yapmıyor. Bu, iki kanıtı birlikte isteyen kuralın beklenen davranışı.
- GEN’de “denetler” için sekiz aday arasında ad, sıfat ve fiil yolları var. Ortak bir kişi çıkarılmadı.
- A ve X, “Evin kapısı açıldı” ile “Dizin hizmeti açıldı” örneklerini ayıramadı. “Evin kapısı bahçe duvarına bakıyor” ve “evin kapısı çalındı” örneklerinde de paralel belirtme yapısı yok.
- Uzun 2.1.2004 örneğinde ikinci kolun arkasındaki açılış parantezi 28. indiste aramayı durdurdu. Sonraki yüklemden kişi bilgisi taşınmadı.

## 201 bağın kapsamı

[P422 ZED](../p422_belirtisiz_tamlama/KOSU-INCELEMESI.md) ile karşılaştırmada karar değişimi sıfır. **199 bağ doğrudan taşındı.** Yeniden gözlenen iki bağda da birleşik işaret ayrım üretmedi. A’da paralel nesne yoktu. Uzun “dizin hizmeti” örneği zaten askıdaydı ve parantez nedeniyle kişi görülemedi.

22 eski hedef ve altı uygun varsayım açık, üç yanıltıcı ve bir belirsiz ilişki askıda, 164 eski engel yerinde kaldı. P421’in beklenen bağlarından üçü açık ve biri engelli, yanıltıcı yakın bağı askıda. Üç yazım ve 52 aday eksikliği ayrı tutuldu.

Özne yorumunun zayıfladığı iki durum T+ ve F2, 11 ek kesit içinde. Bunlar kayıtlı bağ kararı almadı. Dolayısıyla koşu, eski bir bağdaki hatanın düzeldiğini veya yeni kuralın doğruluğu artırdığını göstermiyor.

## P424 önerisi

Yeni örnekleri tek tek üretmeden önce mevcut TRAIN önbelleğinde bu koşulların doğal metinlerde ne sıklıkta bir araya geldiğini topluca ölçelim. Yalın ad ve ilgi eki yarışan konumları, P418–P420 kapsamını geçenleri, ZED sonrasında açık kalanları, paralel nesnesi ve okunabilir yüklem kişisi bulunanları ayrı sayalım. Özellikle birleşik işaretin gerçekten değiştirebileceği açık bağları ayıralım.

Aynı cümle tekrarlarını ve daha önce incelenmiş adresleri ayrı tutalım. Farklı kök ve belge sayılarını da verelim. Hiç değişebilir bağ çıkmazsa hangi aşamada kapsamın daraldığını kaydedelim. Mevcut kontrollere dayanarak kuralı üretime taşımayalım.

## Kayıt güvencesi

[Koşu makbuzu](runs/20261217T224659687726Z/receipt.json) 21 yapısal sınamanın geçtiğini kaydediyor. [Denetim](kosu_denetimi.py) 138 kaynak, 13 paket dosyası, dört koşu çıktısı ve 212 iz üzerinden kayıtları karşılaştırıyor. Deney yeniden başlatılmadı. Bu bir geliştirme incelemesi ve ajan taslağıdır. P21 ve modeller değişmedi. Eğitim yapılmadı, kapalı TEST açılmadı.
