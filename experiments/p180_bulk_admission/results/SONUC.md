# P180 · Tüm kaynak sözcüklerinde P21 ve toplu A2 denemesi

Bu DEV ölçümünde daha fazla doğru kabul ve risk bütçesine uyum.

| Tekrar kullanılan DEV | P21 | P180 |
|---|---:|---:|
| Kaynak sözcüğü | 23478 | 23478 |
| Referansla uyumlu tam yol kabulü | 19293 | 19517 |
| Referansla uyuşmayan kabul | 174 | 160 |
| Referansı belirsiz kabul | 3 | 3 |
| BPE | 3898 | 3688 |
| Birden çok birime bölünmüş kaynak sözcüğü | 110 | 110 |
| Bölünmüşlerin içinde kısmi morfolojik çıktı | 2 | 2 |

| P21’den P180’e değişen kabuller | Eklenen | Kalkan |
|---|---:|---:|
| Doğru | 377 | 153 |
| Uyuşmayan | 24 | 38 |
| Belirsiz | 0 | 0 |

## P21’de 23.478 sözcüğün izlediği yollar

| Kaynak sözcüğü | Morfolojik kabul | BPE veya ayrı yönlendirme |
|---|---:|---:|
| A3 doğru tam yolu seçti | 19293 | 1778 |
| Referans adayı var, başka yol seçildi | 133 | 430 |
| Referans yolu adaylarda yok | 41 | 1162 |
| Tam eşleşen birimde belirsiz referans | 3 | 78 |
| Doğrudan morfoloji dışı sözcük | 0 | 450 |
| Bölünmüş kaynak sözcüğü | 0 | 110 |

174 uyuşmaz kabulün 122’sinde kök veya başlangıç sözcük türü farklı. Diğer 52’sinde aynı kök ve başlangıç türüyle ek zinciri veya son tür farklı. Kökü/türü farklı olanlarda ek zinciri de farklı olabilir. Bunlar donmuş yarı otomatik referansla karşılaştırmadır.

## Toplu A2 nasıl ölçüldü?

İç TRAIN’de 51 belgeden 30709 çözümlenmiş, kabule uygun sözcük için P21 ailesinin kayıtlı önerileri kullanıldı. Aynı yüzey ve yol, kök ve tür, ek zinciri ve aday sayısına göre her belgenin öneri doğruluğu bir kez oy verir. Az belgeyle görülen grupların oranı genel orana doğru yumuşatılır. Dört sinyalin P21 güven puanına katkısı 24 CALIB fit belgesindeki 15604 belge dışı temel kapı tahmininden öğrenildi. Eşik ayrı 17 belgede, yanlış ve belirsiz kabul bütçeleri hem kaynak sözcüğü hem birim sayımında ayrı tutulup doğru kaynak kabulü en çok olacak şekilde seçildi. Tek tarif ve eşik DEV ölçümünden önce sabitlendi. Üretim P21’de kaldı.

174 uyuşmaz kabul (yerel kayıt) · Diğer eksik ve belirsiz çıktılar (yerel kayıt) · P180 ile değişen kararlar (yerel kayıt) · [Sayısal döküm](result.json)
