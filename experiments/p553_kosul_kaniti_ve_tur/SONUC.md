# P553 · Üç yüklem ve 13 virgülsüz tür kararı

Önceki üç eksikte kaynak yoluyla bulunan yüklem 3/3. Virgülsüz 13 eski yanlışta doğru türe dönen 11/13, tam yol 11/13.
“İstedikleri” sıfat-fiili korundu. Önceki 17 yüklemden 17/17 korundu.
Açık yüklem beklenen 20 konumda P552 kuralı 17/20, P553 20/20. Yerel eylem 21/21. Eksiltili soruda doğru erteleme 1/1.
18 ek konumda ilk seçimden 18/18 korundu. P547’nin son seçiminden başlandığında 15/18 geri kazanıldı.
Kontrol 142/142, iki başlangıçta ortak panel koruması 489/489.

## Önceki üç erteleme

| Koşul | Beklenen | Bulunan | Kaynak çekimi | Kararı destekleyen kanıt |
|---|---|---|---|---|
| yapmadığı takdirde | kararlıydı | kararlıydı | bulundu | Mastar, yönelmeli ad ve virgül sonrası ek fiil |
| oluşmadığı takdirde | verdi | verdi | bulundu | Belirleyici, yalın nesne ve son çekim |
| gerektiği takdirde | ister | ister | bulundu | Belirtme hâlli iyelikli eylem adı ve son çekim |

## P547 son seçiminden geri kazanılan tam yollar

| Grup | Konum | P552 | Yalnız bağ | Yalnız tür | Birlikte |
|---|---:|---:|---:|---:|---:|
| Üç erteleme | 3 | 0 | 1 | 0 | 3 |
| Virgülsüz | 13 | 0 | 0 | 11 | 11 |
| 18 eski kaybın tamamı | 18 | 1 | 2 | 12 | 15 |

P552’nin eski yanlıştan düzelttiği seçimlerden 1/1 korundu. Ek kazanım 14, kayıp 0. 18 kayda önceki geri kazanım ve eksiltili soru da dahil.
- Virgülsüz 13 kayıtta açık adresler · 3.11.40/4, 3.281.27/18
- Tüm 18 kayıtta açık adresler · 1.15.227/8, 3.11.40/4, 3.281.27/18
- Kaynak yüklem yolu doğrulanmadan değişenler · yok
- Kaybedilen yerel bağlar · yok

## Yüklem ve yerel eylem

| Grup | Yerel konum | Yerel kaynak yolu | P552 yüklem | P553 yüklem | Yüklem kaynak yolu | Hedef tür |
|---|---:|---:|---:|---:|---:|---:|
| Ek | 18/18 | 18/18 | 14/17 | 17/17 | 17/17 | 18/18 |
| Önceki üç | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| Toplam | 21/21 | 21/21 | 17/20 | 20/20 | 20/20 | 21/21 |
| doğrudan | 12/12 | 12/12 | 11/12 | 12/12 | 12/12 | 12/12 |
| eksiltili | 1/1 | 1/1 | — | — | — | 1/1 |
| iç içe | 8/8 | 8/8 | 6/8 | 8/8 | 8/8 | 8/8 |
| Kapsamı tartışmalı üçü hariç | 18/18 | 18/18 | 14/17 | 17/17 | 17/17 | 18/18 |

P552 aramasına göre 3 yeni doğru yüklem konumu ve 0 kayıp var. Başlangıç yolundan tam hedef eşleşmesi 21/21. Yerel yol ve yüklem yolu veya beklenen erteleme de hesaba katıldığında birlikte eşleşen 21/21.
Eksiltili soru 20 açık yüklemin dışında. İki koşul aynı cümlede ortak yükleme bağlanıyor. Bağ referansları ajan taslağıdır. Aday yolunun bulunması ve konum eşleşmesi ayrı raporlanır.

## 18 eski kayıpta iki başlangıç

| Başlangıç | Girişte tam eşleşme | P552 kuralı | P553 tam yol | P553 tür |
|---|---:|---:|---:|---:|
| P547 öncesi | 18 | 18 | 18 | 18 |
| P547 sonrası | 0 | 1 | 15 | 15 |

İki başlangıç 15/18 konumda aynı yola ulaştı. Eski karşılaştırmanın iki yolunda fiziksel kimlikler aynı. P547’deki kayıplardan seçilmiş 16 ranker_fit ve iki fit kaydı genel başarı ölçüsü vermez.

## Koruma

Kontrolde 142/146 eşleşme, 0 kazanım ve 0 kayıp var. Dört ayrı uyuşmazlıkta 0/4 eşleşme var. Üç önceki koşul 142 korumanın içinde. Bu üçünde yüklem konumu 3/3.
- Değişen kontrol seçimleri · yok

| Panel | Konum | P552 | P553 | Korunan | Baştan korunan |
|---|---:|---:|---:|---:|---:|
| DEV | 412 | 390 | 390 | 390 | 390 |
| P225 web | 103 | 99 | 99 | 99 | 99 |
| Toplam | 515 | 489 | 489 | 489 | 489 |
| Aday eksiği (dahil) | 15 | 0 | 0 | 0 | 0 |

En az bir başlangıçta farklılaşan panel kararı 0/515. Koşul araması en az bir başlangıçta 0 panel konumunda çalıştı. Koruma aynı anahtar ve fiziksel diziyi gerektirir. Aday eksikleri seçici hatası sayılmaz.
Geliştirme denetimi. Eğitim, kalibrasyon, etiket değişikliği, üretim güncellemesi ve kapalı TEST kullanımı yok.

Üç erteleme (yerel kayıt) · 13 tür kararı (yerel kayıt) · 21 kararın kanıtı (yerel kayıt) · Bağlar (yerel kayıt) · 21 koşul (yerel kayıt) · 18 tür karşılaştırması (yerel kayıt) · Adımlar (yerel kayıt) · Kontrol (yerel kayıt) · Dört ayrı kayıt (yerel kayıt) · Panel (yerel kayıt) · [Ölçümler](runs/20261223T163508573731Z/sonuclar.json) · [Makbuz](runs/20261223T163508573731Z/receipt.json)
