# P444 · Rakip tamlayan ve kişi uyumu

Son koşulda 33/33 soru değerlendirilebildi. Baş beklenen 26 sorunun 26 tanesinde yalnız beklenen konum ve en az bir beklenen yol bulundu. Baş beklenmeyen 7 sorunun 0 tanesinde baş önerildi. Sekiz eski ad çiftinin 6 tanesi etkin kaldı.

## Beş karşılaştırma

| Koşul | Beklenen konum | Beklenen yol | Yalnız beklenen konum ve yol¹ | Fazladan baş olan soru | Baş beklenmezken öneri | P443 aynı / 17 | Etkin eski çift / 8 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Kişi | 26 | 26 | 21 | 8 | 3 | 16 | 8 |
| Kişi ve rakip tamlayan | 26 | 26 | 22 | 6 | 2 | 16 | 8 |
| Kişi ve öbek | 26 | 26 | 26 | 1 | 1 | 17 | 6 |
| İki koşul birlikte | 26 | 26 | 26 | 1 | 1 | 17 | 6 |
| Birlikte ve ilgeç denetimi | 26 | 26 | 26 | 0 | 0 | 17 | 6 |

¹ Tek konumda birden fazla yol bulunabilir. İlk 17 metinde P443’ün önerdiği yollardan en az birinin kalması ve bütün kümenin değişmeden kalması ayrı sayılır. Tam veri bulunmayan soru sayısı 0, beklenen baş yolunun adaylarda bulunmadığı soru sayısı 0.

## Yeni metinler ve karşılaştırma örnekleri

Sayılar cümlede sıfırdan başlayan konumlardır. Aynı sözcük tekrarlandığında konumu izleyin.

| Kod | Cümle | Tamlayan | Beklenti | Kişi | Rakip | Öbek | Birlikte | Son |
|---|---|---|---|---|---|---|---|---|
| K2 | Sitede , olayın aktörlerinden Hamit Altıntop'un Serkan'a , " Avukatlar , senin ismini vermem için bana baskı yaptı " ifadesine yer verildi . | senin (0) | ismini (1) | 1, 3 | 1, 3 | 1 | 1 | 1 |
| G33 | Senin evini gördüm. | Senin (0) | evini (1) | 1 | 1 | 1 | 1 | 1 |
| G34 | Onun evini gördüm. | Onun (0) | evini (1) | 1 | 1 | 1 | 1 | 1 |
| G39 | Senin için kitabı getirdim. | Senin (0) | yok | 1 | 1 | 1 | 1 | — |
| D1 | Senin değil onun evini gördüm. | Senin (0) | yok | 2, 3 | 2 | — | — | — |
| D1 | Senin değil onun evini gördüm. | onun (2) | evini (3) | 3 | 3 | 3 | 3 | 3 |
| D2 | Senin arkadaşın onun evini gördü. | Senin (0) | arkadaşın (1) | 1, 2, 3 | 1, 2 | 1 | 1 | 1 |
| D2 | Senin arkadaşın onun evini gördü. | onun (2) | evini (3) | 3 | 3 | 3 | 3 | 3 |
| D3 | Onun değil senin evini gördüm. | Onun (0) | yok | 3 | — | — | — | — |
| D3 | Onun değil senin evini gördüm. | senin (2) | evini (3) | 3 | 3 | 3 | 3 | 3 |
| D4 | Senin evini değil onun evini gördüm. | Senin (0) | evini (1) | 1, 3, 4 | 1, 3 | 1 | 1 | 1 |
| D4 | Senin evini değil onun evini gördüm. | onun (3) | evini (4) | 4 | 4 | 4 | 4 | 4 |
| D5 | Senin arkadaşın Ali'nin evini gördü. | Senin (0) | arkadaşın (1) | 1, 2, 3 | 1, 2 | 1 | 1 | 1 |
| D5 | Senin arkadaşın Ali'nin evini gördü. | Ali'nin (2) | evini (3) | 3 | 3 | 3 | 3 | 3 |
| D6 | Senin arkadaşının evini gördüm. | Senin (0) | arkadaşının (1) | 1, 2 | 1 | 1 | 1 | 1 |
| D6 | Senin arkadaşının evini gördüm. | arkadaşının (1) | evini (2) | 2 | 2 | 2 | 2 | 2 |
| D7 | Senin için rahat ama benim içim değil. | Senin (0) | için (1) | 1 | 1 | 1 | 1 | 1 |
| D7 | Senin için rahat ama benim içim değil. | benim (4) | içim (5) | 5 | 5 | 5 | 5 | 5 |

## Aynı yol ve rakip çiftler

- Kişi · D6’da aynı ara anahtarı kullanan 1 birleşim, iki ayrı okumayı birleştirecek 1 uyumsuz birleşim.
- Kişi ve rakip tamlayan · D6’da aynı ara anahtarı kullanan 1 birleşim, iki ayrı okumayı birleştirecek 0 uyumsuz birleşim.
- Kişi ve öbek · D6’da aynı ara anahtarı kullanan 1 birleşim, iki ayrı okumayı birleştirecek 1 uyumsuz birleşim.
- İki koşul birlikte · D6’da aynı ara anahtarı kullanan 1 birleşim, iki ayrı okumayı birleştirecek 0 uyumsuz birleşim.
- Birlikte ve ilgeç denetimi · D6’da aynı ara anahtarı kullanan 1 birleşim, iki ayrı okumayı birleştirecek 0 uyumsuz birleşim.

| Kod | İlk adın yolu | Eski baş | Etkin kaldığı koşullar |
|---|---|---|---|
| N2 | se + CASE_GEN | beni | Kişi, Kişi ve rakip tamlayan |
| N2 | se + POSS_2_SING + CASE_GEN | beni | Kişi, Kişi ve rakip tamlayan |
| G07 | se + CASE_GEN | duyurusu | Kişi, Kişi ve rakip tamlayan, Kişi ve öbek, İki koşul birlikte, Birlikte ve ilgeç denetimi |
| G07 | se + POSS_2_SING + CASE_GEN | duyurusu | Kişi, Kişi ve rakip tamlayan, Kişi ve öbek, İki koşul birlikte, Birlikte ve ilgeç denetimi |
| T08 | se + CASE_GEN | Zina'sı | Kişi, Kişi ve rakip tamlayan, Kişi ve öbek, İki koşul birlikte, Birlikte ve ilgeç denetimi |
| T08 | se + POSS_2_SING + CASE_GEN | Zina'sı | Kişi, Kişi ve rakip tamlayan, Kişi ve öbek, İki koşul birlikte, Birlikte ve ilgeç denetimi |
| T33 | se + CASE_GEN | Nadya'sı | Kişi, Kişi ve rakip tamlayan, Kişi ve öbek, İki koşul birlikte, Birlikte ve ilgeç denetimi |
| T33 | se + POSS_2_SING + CASE_GEN | Nadya'sı | Kişi, Kişi ve rakip tamlayan, Kişi ve öbek, İki koşul birlikte, Birlikte ve ilgeç denetimi |

Bir ad rakibinin bekletilmesi doğru baş bulunduğu anlamına gelmez. G39 ile D7 ilgeç ve iyelikli ad karşılaştırmasıdır. Tasarım beklentileri ajan taslağıdır. Sözdizimsel ilişkinin bağımsız doğruluk ölçümü yapılmadı.

26 yapısal sınama geçti. P21, eski kararlar ve kaynak etiketleri değişmedi. Eğitim, kalibrasyon ve kapalı TEST kullanılmadı.

İzler (yerel kayıt) · Tablo (yerel kayıt) · Karşılaştırma (yerel kayıt) · [Veri](runs/20261218T173212437616Z/result.json) · [Makbuz](runs/20261218T173212437616Z/receipt.json)
