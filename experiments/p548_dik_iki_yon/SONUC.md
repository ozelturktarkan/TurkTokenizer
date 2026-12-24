# P548 · -DIK için iki yönlü karşılaştırma

Ana 7.053 konumda 146 tam çiftli konum var. P543 A’ya göre 0 kazanım ve 6 kayıp, net -6.
P547’nin 403 kaybının 115 tanesi tekrarlandı. 489 panel eşleşmesinin 489 tanesinde kanonik anahtar ve kimlikler korundu.
Önceki sıfat-fiil seçimi devralınmadan 488 eski eşleşme yeniden bulundu.

**Koruma hedefi sağlandı.**
Yalnız çevrimdışı öneriler hesaplandı. Yeni ağırlık, eşik, kaynak düzeltmesi veya kabul kararı uygulanmadı.

## P543 A · Ayrılmış kayıtlar

| Rol | Tümü | İki tür | Tam çiftli konum | Çift sayısı | İlk tercih çift dışında | Önce | Sonra | Kazanım | Kayıp | Farklı uyuşmazlık |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| assessment | 7053 | 171 | 146 | 170 | 3 | 6790 | 6784 | 0 | 6 | 0 |
| fit | 6754 | 120 | 107 | 130 | 3 | 6507 | 6505 | 0 | 2 | 0 |
| threshold | 7120 | 150 | 127 | 141 | 1 | 6883 | 6880 | 1 | 4 | 0 |
| all | 20927 | 441 | 380 | 441 | 7 | 20180 | 20169 | 1 | 12 | 0 |

İki tür, -DIK içeren hem ad hem sıfat sonucunun bulunduğu konumları sayar. Tam çiftte kök, önceki türetmeler ve iyelik aynıdır. Bir konumda birden fazla çift olabilir. Toplam eşleşmeler rolün tamamına aittir. Ana rol assessment, fit ve threshold yardımcı karşılaştırmalardır.

## İlk seçime göre fırsat ve risk

| Rol | Yön | İlk seçim çiftte | Doğru başlangıç | Kaynak karşı aday | Kaynak bu çift dışında | Kazanım | Kayıp | Net |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| assessment | Ad → sıfat-fiil | 38 | 38 | 0 | 0 | 0 | 6 | -6 |
| assessment | Sıfat-fiil → ad | 105 | 97 | 7 | 1 | 0 | 0 | 0 |
| fit | Ad → sıfat-fiil | 22 | 20 | 2 | 0 | 0 | 1 | -1 |
| fit | Sıfat-fiil → ad | 82 | 71 | 11 | 0 | 0 | 1 | -1 |
| threshold | Ad → sıfat-fiil | 32 | 32 | 0 | 0 | 0 | 2 | -2 |
| threshold | Sıfat-fiil → ad | 94 | 82 | 11 | 1 | 1 | 2 | -1 |
| all | Ad → sıfat-fiil | 92 | 90 | 2 | 0 | 0 | 9 | -9 |
| all | Sıfat-fiil → ad | 281 | 250 | 29 | 2 | 1 | 3 | -2 |

Kaynak karşı aday sütunu, yalnız türü değiştirerek kazanılabilecek örnekleri sayar. Bu sayı sıfırsa ilgili yönde düzeltme başarısı ölçülemez.

## 403 eski kayıp

P185 başlangıcında 288 konum korunuyor, 115 öneri kaynakla uyuşmuyor. 122 konum ayrıntılı etiket incelemesine ayrıldı. Kaynakla çelişki tek başına etiket hatası kanıtı sağlamaz.

## 515 konum · İki ayrı başlangıç

| Grup | Konum | P547 eşleşmesi | Yeni eşleşme toplamı | Tam korunan | Kazanım | Kayıp | Kimlik değişti | Önceki -DIK kararı olmadan korunan |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Tümü | 515 | 489 | 489 | 489 | 0 | 0 | 0 | 488 |
| DEV | 412 | 390 | 390 | 390 | 0 | 0 | 0 | 390 |
| Web | 103 | 99 | 99 | 99 | 0 | 0 | 0 | 98 |
| İlk 484 | 484 | 484 | 484 | 484 | 0 | 0 | 0 | 484 |
| P546 ekleri | 5 | 5 | 5 | 5 | 0 | 0 | 0 | 4 |
| Üç sıfat-fiil | 3 | 3 | 3 | 3 | 0 | 0 | 0 | 2 |
| Benzer kontroller | 25 | 25 | 25 | 25 | 0 | 0 | 0 | 25 |
| Eksik yollar | 15 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

İlk kol P547’den başlar. Son sütun ad ve sıfat-fiil için P185’ten başlar ve diğer iki P547 desenini korur. Gruplar kesişir. DEV’de kanonik yol, webde ayrıca kimlikler aranır. Tam koruma iki panelde de aynı anahtar ve aynı diziyi gerektirir.

Bu bir geliştirme denetimidir. P543 A, P185 ve panel ölçümleri farklı başlangıçlara aittir. Bağımsız test, üretim değişikliği veya BPE başarımı ölçülmedi.

İki yön (yerel kayıt) · Ayrıntılı çift puanları (yerel kayıt) · Öneri farkları (yerel kayıt) · 403 inceleme (yerel kayıt) · Etiket notları (yerel kayıt) · Öncelikli inceleme (yerel kayıt) · 515 kontrol (yerel kayıt) · [Ölçümler](runs/20261223T050908055927Z/sonuclar.json) · [Makbuz](runs/20261223T050908055927Z/receipt.json)
