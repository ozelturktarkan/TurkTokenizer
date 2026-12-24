# P211 · Gün sayısı ile çekimli ay adı

Pilot hedefi karşılandı. P210'un çekimser kaldığı yedi tarihte tek doğru fiziksel kök ve ek yolu kazanan konum sayısı 7/7. Kazanım görülen TRAIN belgesi sayısı 6.

| Kol | Doğru özel ad / 105 | Çekimser özel ad / 105 | Sahte özel ad / 208 cins isim | Tek doğru fiziksel özel ad yolu |
|---|---:|---:|---:|---:|
| P210 | 5 | 100 | 0 | 4 |
| Yalnız 1–31 komşuluğu | 13 | 92 | 0 | 12 |
| Takvim ve sayı bağlamı | 12 | 93 | 0 | 11 |

Takvim kolunda 208 cins isimde yeni sahte destek 0. P210'un dört kişi adı yolu 4/4 korundu. Yedi hedef dışındaki kararlar ve yollar 306/306 korundu. Yeni yanlış tek yol 0, kaybedilen referans 0.

## Günler ve yüzde karşı örneği

‘Yüzde 2,6 Aralık’ta’ kontrolü geçti. Burada referans da özel ad olduğu için gerekçeyi sözcük türünden ayrı ölçüyoruz. Kontrolün geçmesi için yalın sayı kolunun destek vermesi, takvim kolunun oranı tanıyıp P210 kararını koruması gerekir.

| Cümle | Özgün hedef | Okunan sayı | Sayı kolu | Takvim kolu | Sayının yorumu | Takvim kolunda kalan yol |
|---|---|---|---|---|---|---|
| 3.39.25 | Mayıs'ta | 10 | PROPN | PROPN | bitişik takvim günü | mayıs/PROPN + CASE_LOC |
| 3.57.17 | Ocak'ta | 5 | PROPN | PROPN | bitişik takvim günü | ocak/PROPN + CASE_LOC |
| 3.94.68 | Ocak'ta | 24 | PROPN | PROPN | bitişik takvim günü | ocak/PROPN + CASE_LOC |
| 3.159.40 | Mayıs'ta | 25 | PROPN | PROPN | bitişik takvim günü | mayıs/PROPN + CASE_LOC |
| 3.164.41 | Aralık'ta | 17 | PROPN | PROPN | bitişik takvim günü | aralık/PROPN + CASE_LOC |
| 3.164.45 | Aralık'ta | 17 | PROPN | PROPN | bitişik takvim günü | aralık/PROPN + CASE_LOC |
| 3.314.49 | Aralık'ta | 6 | PROPN | abstain | oran, işaret veya bileşik sayının parçası | — |
| 3.315.18 | Mayıs'ta | 10 - 11 | PROPN | PROPN | gün aralığı | mayıs/PROPN + CASE_LOC |

Kaynak, P210'un önceden incelenmiş 56 yazımlık TRAIN panelidir. Pozitif örneklerde hedefin özgün büyük harfi ve kesmesi yalnız denetim ve raporlama için kullanılır. Koşu dizinindeki `decisions.jsonl` her konumun üç kararını, takvim kolunun seçtiği özel adların fiziksel ID dizilerini ve gerekçeleri içerir. ‘Yemeği 3 ocakta aynı anda pişirdik’ gibi sayıların miktar bildirdiği kullanımlar, bu panelden genelleme yapmayı sınırlar.
