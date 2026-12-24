# P519 · Öbek sınırı ve yüklem bağlantısı

12 eski çelişkinin 11 tanesinde kaynaktaki eksiz zarf önerildi. 1 çelişki açık kaldı. “Gönlünce” için tam ad yolu kaynakla eşleşti. Bu tek örnek özne ile iyelik sahibinin her zaman aynı olduğunu göstermez.

41 zarf uyumunun 41 tanesi, 112 kişi uyumunun 93 tanesi korundu. Önceki 1.834 kişi uyumundan 1815 tanesi kaldı. 112 konum bu toplamın içindedir. Kalan 1.722 kişi uyumu tasarım gereği sabittir.

2.173 karşılaştırma konumunda 5 yeni tam uyum ve 12 yanlış öneri var. 257 eski doğru seçime ters düşen öneri sayısı 4. Hiçbir fiziksel seçim değişmedi.

## Aynı konumlarda üç yöntem

| Kapsam | Yöntem | Tam öneri | Tam uyum | Yanlış | Çözülen çelişki | Zarf kaybı | Kişi kaybı | Eski seçime ters |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 13 odak | P518 yerel | 1 | 0 | 1 | 0 | 0 | 0 | 0 |
| 13 odak | Sınır | 13 | 12 | 1 | 12 | 0 | 0 | 0 |
| 13 odak | Sınır ve yüklem | 12 | 12 | 0 | 11 | 0 | 0 | 0 |
| 2.339 ana | P518 yerel | 42 | 41 | 1 | 0 | 0 | 0 | 0 |
| 2.339 ana | Sınır | 159 | 62 | 97 | 12 | 0 | 50 | 10 |
| 2.339 ana | Sınır ve yüklem | 89 | 58 | 31 | 11 | 0 | 19 | 4 |
| 2.216 süzülmüş | P518 yerel | 38 | 37 | 1 | 0 | 0 | 0 | 0 |
| 2.216 süzülmüş | Sınır | 150 | 58 | 92 | 12 | 0 | 47 | 10 |
| 2.216 süzülmüş | Sınır ve yüklem | 83 | 54 | 29 | 11 | 0 | 18 | 4 |

Tam öneri özgün zarf veya ad anahtarıdır. Öneri gelmezse P517 kişi işareti korunur. Önceki kişi ipuçları tam çözüm sayılmaz. Süzülmüş grup ana grubun alt kümesidir.

## 13 konumun bağları

| Adres | Hedef | Öbek ipucu | P518 ilk aday | P519 yüklem adayı | Bağ türü | Sonuç |
|---|---|---|---|---|---|---|
| 1.11.124/2 | gönlünce | özne olasılığı | yaşadı | yaşadı | çekim | tam ad yolu |
| 1.13.167/2 | sonunda | sayı ve ad | kaybetmişlerdi | kaybetmişlerdi | çekim | zarf uyumu |
| 2.1.1159/2 | sonunda | virgüllü öbek | olur | taşınmaz | sonda çekim | zarf uyumu |
| 2.1.3402/2 | sonunda | virgüllü öbek | etkindir | etkindir | çekim | zarf uyumu |
| 2.1.3702/2 | ardından | virgüllü öbek | ayrılmış | gelir | sonda çekim | zarf uyumu |
| 3.109.49/5 | sonunda | özel ad dizisi | etti | etti | çekim | zarf uyumu |
| 3.131.1/31 | aksine | virgüllü öbek | — | kişilik | ad yüklemi | zarf uyumu |
| 3.135.37/2 | aslında | özel ad dizisi | — | dayısı | ad yüklemi | zarf uyumu |
| 3.164.2/10 | ardından | iç iyelik ve fiilimsi | belirtmiş | belirtmiş | sonda çekim | zarf uyumu |
| 3.199.7/3 | sonunda | iç iyelik ve fiilimsi | şaşırmadık | desek | çekim | zarf uyumu |
| 3.327.32/16 | ardından | iç iyelik ve fiilimsi | başlamaya | hazırlanıyor | çekim | zarf uyumu |
| 3.327.36/13 | ardından | iç iyelik ve fiilimsi | — | — | açık | çelişki sürüyor |
| 3.347.24/3 | sonunda | virgüllü öbek | bulunduğum | gerekiyordu | çekim | zarf uyumu |

“Gönlünce” için özne adayı Kızcağız. Karar gerekçesi “yalın özne ve bitişik üçüncü tekil yüklem”. Yüklem ve özne bağlantıları adaylardan çıkarılmış varsayımlardır.

## Kayıtlar

- Odak (yerel kayıt), 41 zarf (yerel kayıt), 112 kişi (yerel kayıt), 1.834 koruma (yerel kayıt)
- Diğer 2.173 (yerel kayıt), tüm panel (yerel kayıt), yerelden değişenler (yerel kayıt)
- Denetimler (yerel kayıt), [sayılar](runs/20261222T000614371671Z/result.json), [makbuz](runs/20261222T000614371671Z/receipt.json)

79 yapay sınama geçti. İç TRAIN incelemesi ve ajan taslağı. P21 ve etiketler korundu. Eğitim, kalibrasyon ve kapalı TEST kullanılmadı.
