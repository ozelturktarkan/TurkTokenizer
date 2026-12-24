# P547 · Üç sabit desenin TRAIN denetimi

295.907 konumda 980 karşılaştırılabilir rakip konumu. 0 yeni eşleşme, 403 kayıp, 0 farklı uyuşmazlık. Net değişim -403.
P546’nın 489 eşleşmesinden 489 tanesinde hem çözüm hem kimlikler korundu. 515 konumda son eşleşme 489.

**Panel koruma hedefi sağlandı.**
TRAIN üzerinde her desenin kazanımı ve kaybı ayrı değerlendirilmelidir.

## TRAIN · P185 A3 ve üç desen

| Kapsam | Konum | Erişilebilir | A1 eksik | Diğer | Önce | Sonra | Kazanım | Kayıp | Farklı uyuşmazlık | Değişim |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Hepsi | 295907 | 287389 | 8050 | 468 | 287359 | 286956 | 0 | 403 | 0 | 403 |
| Yapısal rakip | 980 | 979 | 1 | 0 | 979 | 576 | 0 | 403 | 0 | 403 |
| Sıfat-fiil ve sağ ad başı | 967 | 966 | 1 | 0 | 966 | 563 | 0 | 403 | 0 | 403 |
| ↳ Panel dışı kök | 338 | 337 | 1 | 0 | 337 | 204 | 0 | 133 | 0 | 133 |
| Değerlendirme yüklemi | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| ↳ Panel dışı kök | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Etkin kök ve edilgen çatı | 13 | 13 | 0 | 0 | 13 | 13 | 0 | 0 | 0 | 0 |
| ↳ Panel dışı kök | 9 | 9 | 0 | 0 | 9 | 9 | 0 | 0 | 0 | 0 |

Önce ve sonra yalnız erişilebilir referanslarda kanonik yol eşleşmesini sayar. Değişim, referanssız konumları da kapsar. Tek adaylı konumda tek mevcut yol kullanıldı. Küçük gruplarda kayıp görülmemesi tek başına güvenlik kanıtı sağlamaz.

| Desen | Kök | Belge | Panel dışı kök | Bu köklerin belgeleri | Kazanım belgesi | Kayıp belgesi | Yalnız tür veya yol değişti | Kimlik değişti |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Sıfat-fiil ve sağ ad başı | 190 | 214 | 138 | 119 | 0 | 155 | 403 | 0 |
| Değerlendirme yüklemi | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Etkin kök ve edilgen çatı | 7 | 6 | 3 | 2 | 0 | 0 | 0 | 0 |

Panel dışı kök, P185’in ilk tercihindeki kökün 515 konumun tüm adaylarından çıkarılan 478 kök arasında bulunmamasıdır. Modelin eğitim geçmişi hakkında çıkarım sağlamaz.

- Sıfat-fiil ve sağ ad başı · tek öneri 403, yetersiz kanıt 564, çatışma 0, fiziksel erteleme 0, aday havuzu farkı 0.
- Değerlendirme yüklemi · tek öneri 0, yetersiz kanıt 0, çatışma 0, fiziksel erteleme 0, aday havuzu farkı 0.
- Etkin kök ve edilgen çatı · tek öneri 0, yetersiz kanıt 13, çatışma 0, fiziksel erteleme 0, aday havuzu farkı 0.

## P546 karşılaştırması

| Panel | Konum | P546 | P547 | Anahtar ve kimlik korundu | Kazanım | Kayıp | Yolu değişen | Kimliği değişen |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Hepsi | 515 | 489 | 489 | 489 | 0 | 0 | 1 | 1 |
| DEV | 412 | 390 | 390 | 390 | 0 | 0 | 1 | 1 |
| Web | 103 | 99 | 99 | 99 | 0 | 0 | 0 | 0 |
| P185 kazanımları | 484 | 484 | 484 | 484 | 0 | 0 | 0 | 0 |
| P546 kazanımları | 5 | 5 | 5 | 5 | 0 | 0 | 0 | 0 |
| Benzer 25 | 25 | 25 | 25 | 25 | 0 | 0 | 0 | 0 |
| A1 eksikleri | 15 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

Alt gruplar kesişir. DEV’de anahtar, webde anahtar ve kayıtlı kimlik dizisi karşılaştırıldı. 489 korumada ayrıca önceki kimliklerle birebir uyum arandı.

## Üç açık örnek

- **ettiklerini** · Koşutluk bulundu · aldıklarını → söylüyorlar
- **vardıklarını** · İkinci bağlaç veya ayraçta durdu · ve
- **ister** · Sağ öbekte eş hâl doğrulanmadı · noktalama veya simge · .

Kişi ve bağlaç kuralları burada tanı içindir. Seçim P185’in önerisinden başlar. P546’nın bu iki dalda yaptığı değişiklikler otomatik aktarılmadı.

Bu bir gelişim ve regresyon denetimidir. P185’in eğitimde gördüğü TRAIN verisi ile daha önce incelenmiş DEV ve web paneli kullanıldı. A2 kabulü, dil modeli başarımı veya bağımsız doğruluk ölçülmedi.

TRAIN karşılaştırmaları (yerel kayıt) · Kazanımlar (yerel kayıt) · Kayıplar (yerel kayıt) · 515 konum (yerel kayıt) · [Üç örnek](UC-ORNEK.md) · Tanı verisi (yerel kayıt) · [Ölçümler](runs/20261223T044354851979Z/sonuclar.json) · [Makbuz](runs/20261223T044354851979Z/receipt.json)
