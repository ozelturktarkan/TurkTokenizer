# P486 · Yakın bağ ve öbek sınırı

P485’te ertelenen 46 sorudan 10 tanesine tek, 23 tanesine birden çok yol önerildi. 13 erteleme kaldı. Önceden öneri alan 152 sorunun 152 tanesinde öneri listesi aynı kaldı.

198 soruda son aşama yalnız P484’ü 180, yalnız kaynağı 0, her ikisini 5 soruda destekledi. 0 başka yol önerisi ve 13 erteleme var.

Bir sütunda sayılmak için önerilen yollardan en az birinin ilgili anahtarla eşleşmesi yeterlidir. Bu sayılar bağımsız doğruluk ölçmez. Seçimler değiştirilmedi.

| Görünüm | Soru | Yalnız P484 | Yalnız kaynak | İkisi | Başka | Erteleme |
|---|---:|---:|---:|---:|---:|---:|
| P485 | 198 | 147 | 0 | 5 | 0 | 46 |
| Yakın bağ denetimi | 198 | 147 | 0 | 5 | 0 | 46 |
| Genişletme | 198 | 180 | 0 | 5 | 0 | 13 |
| Önceki 46 erteleme, yakın bağ | 46 | 0 | 0 | 0 | 0 | 46 |
| Önceki 46 erteleme, son aşama | 46 | 33 | 0 | 0 | 0 | 13 |
| Önceki 152 öneri, son aşama | 152 | 147 | 0 | 5 | 0 | 0 |
| Son aşama, adres başına bir kez | 177 | 159 | 0 | 5 | 0 | 13 |
| geniş zaman ve -ken | 156 | 144 | 0 | 0 | 0 | 12 |
| ek fiil ve -ken | 5 | 0 | 0 | 5 | 0 | 0 |
| -madan ve eylem adı | 20 | 19 | 0 | 0 | 0 | 1 |
| istek kipi | 17 | 17 | 0 | 0 | 0 | 0 |

198 soru 177 adreste. 21 “ederken” iki görev taşıyor. Aynı adreste değerlendirmesi ayrışan ana çift sayısı 0. Ad ve sıfat köklerinde COP_WHILE ile CONV_KEN aynı bağlamda desteklenebilir. Bu durumda iki fiziksel yol da korunur.

## Karşılaştırma grupları

| Grup | Soru | Öneri var | P484 ile kesişiyor | Kaynakla kesişiyor | Erteleme |
|---|---:|---:|---:|---:|---:|
| diğer fark | 20 | 0 | 0 | 0 | 20 |
| kaynakla uyum | 122 | 5 | 5 | 5 | 117 |
| kaynak sınırı | 17 | 3 | 3 | 0 | 14 |
| ayrı | 32 | 0 | 0 | 0 | 32 |

## Yakın bağ kontrolleri

| Sözcük | Adres | P485 | Koruma | Genişletme | Son gerekçe |
|---|---|---|---|---|---|
| dönüştürmeden | 2.1.2950/7 | ikisi | ikisi | ikisi | zaman ilgeci |
| sıralamadan | 2.1.3789/1 | ikisi | ikisi | ikisi | zaman ilgeci |
| dönüştürmeden | 2.1.482/1 | ikisi | ikisi | ikisi | zaman ilgeci |
| özelleştirmeden | 3.315.28/27 | ertele | ikisi | ikisi | bitişik ayrılma isteyen fiil veya gelecek sıfat-fiili ve yönelme |
| değişmeden | 3.356.6/17 | başka | ikisi | ikisi | bitişik ayrılma isteyen fiil veya gelecek sıfat-fiili ve yönelme |

122 kaynak kontrolünün 0 tanesinde öneri var ancak kaynak yolu desteklenmiyor. Ana 389 soru dışındaki 40 paket kaydında öneri çıktı. Bunlar puana katılmadı.

Önceki 36 ek önerinin 34 tanesinde yine öneri var. 2 öneri geri çekildi. 6 ek kayıtta yeni öneri görüldü. Tüm izlerde öneri kümesi değişen kayıt sayısı 44.

- “deneyim” için 1.3.274/2 · çekildi · araç bildiren eşgüdümlü ad öbeği
- “erken” için 1.8.13/8 · çekildi · derece belirteci, yalın zarf adayı ve bulunma hâlindeki ad

24 çiftte bağlam önerisi ayrışması 0. 61 yapay sınama geçti. P484’ün 351 tek yolu, altı çoklu sorusu, 383 bağ uyumu, altı açık ilişkisi ve yedi önerisi korunuyor. Önceden incelenmiş TRAIN örnekleri kullanıldı. Eğitim, kalibrasyon, etiket veya üretim değişikliği ve kapalı TEST kullanımı yok.

Önceki 46 erteleme (yerel kayıt) · Tüm değişimler (yerel kayıt) · 198 soru (yerel kayıt) · 177 adres (yerel kayıt) · 20 diğer fark (yerel kayıt) · 122 kaynak kontrolü (yerel kayıt) · 389 soru (yerel kayıt) · 351 tek yol (yerel kayıt) · Altı çoklu (yerel kayıt) · Altı açık (yerel kayıt) · Öneriler (yerel kayıt) · Ek işaretler (yerel kayıt) · Karşılaştırma (yerel kayıt) · Sonuç (yerel kayıt) · Sınamalar (yerel kayıt) · Girdiler (yerel kayıt) · İzler (yerel kayıt) · [Makbuz](runs/20261220T192835753878Z/receipt.json)
