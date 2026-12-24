# P485 · Bağlam kanıtı

198 soruda iki tarafı birlikte gören kural yalnız P484’ü 147, yalnız kaynağı 0, her ikisini 5 soruda destekledi. 0 başka yol önerisi ve 46 erteleme var.

Bir sütunda sayılmak için önerilen yollardan en az birinin ilgili anahtarla eşleşmesi yeterlidir. Bu sayılar bağımsız doğruluk ölçmez. Seçimler değiştirilmedi.

| Görünüm | Soru | Yalnız P484 | Yalnız kaynak | İkisi | Başka | Erteleme |
|---|---:|---:|---:|---:|---:|---:|
| Yalnız sol | 198 | 122 | 0 | 1 | 0 | 75 |
| Yalnız sağ | 198 | 17 | 0 | 5 | 0 | 176 |
| İki taraf | 198 | 147 | 0 | 5 | 0 | 46 |
| İki taraf, adres başına bir kez | 177 | 126 | 0 | 5 | 0 | 46 |
| geniş zaman ve -ken | 156 | 121 | 0 | 0 | 0 | 35 |
| ek fiil ve -ken | 5 | 0 | 0 | 5 | 0 | 0 |
| -madan ve eylem adı | 20 | 15 | 0 | 0 | 0 | 5 |
| istek kipi | 17 | 11 | 0 | 0 | 0 | 6 |

198 soru 177 adreste. 21 “ederken” iki görev taşıyor. Aynı adreste değerlendirmesi ayrışan ana çift sayısı 0. Ad ve sıfat köklerinde COP_WHILE ile CONV_KEN aynı bağlamda desteklenebilir. Bu durumda iki fiziksel yol da korunur.

## Karşılaştırma grupları

| Grup | Soru | Öneri var | P484 ile kesişiyor | Kaynakla kesişiyor | Erteleme |
|---|---:|---:|---:|---:|---:|
| diğer fark | 20 | 0 | 0 | 0 | 20 |
| kaynakla uyum | 122 | 4 | 3 | 3 | 118 |
| kaynak sınırı | 17 | 2 | 2 | 0 | 15 |
| ayrı | 32 | 0 | 0 | 0 | 32 |

122 kaynak kontrolünün 1 tanesinde öneri var ancak kaynak yolu desteklenmiyor. Ana 389 soru dışındaki 36 paket kaydında öneri çıktı. Bunlar puana katılmadı.

24 çiftte bağlam önerisi ayrışması 0. 46 yapay sınama geçti. P484’ün 351 tek yolu, altı çoklu sorusu, 383 bağ uyumu, altı açık ilişkisi ve yedi önerisi korunuyor. Önceden incelenmiş TRAIN örnekleri kullanıldı. Eğitim, kalibrasyon, etiket veya üretim değişikliği ve kapalı TEST kullanımı yok.

198 soru (yerel kayıt) · 177 adres (yerel kayıt) · 20 diğer fark (yerel kayıt) · 122 kaynak kontrolü (yerel kayıt) · 389 soru (yerel kayıt) · 351 tek yol (yerel kayıt) · Altı çoklu (yerel kayıt) · Altı açık (yerel kayıt) · Öneriler (yerel kayıt) · Ek işaretler (yerel kayıt) · Karşılaştırma (yerel kayıt) · Sonuç (yerel kayıt) · Sınamalar (yerel kayıt) · Girdiler (yerel kayıt) · İzler (yerel kayıt) · [Makbuz](runs/20261220T191527561029Z/receipt.json)
