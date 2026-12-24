# P566 · Türemiş tamlayan ve eylem adı

**yarışmasına** için P185’in BPE yoluna döndü. Hedef ve korumalar sağlandı.
Aynı kimliklerle 22.021/22.021 doğru ve 17/17 engelleme korundu. Panelde 489/489 tarihsel öneri doğrulandı, 484 tanesi doğru kabul edildi.
P565’e göre 1 yanlış kabul BPE’ye döndü. 0 doğru kaybedildi, 0 yeni yanlış kabul oluştu.

## Tek adayın bulunduğu örnek

“rekli : '' Kızımız büyüyünce güzellik [yarışmasına] girecek ve Türkiye güzeli olacak '' derle”

Sol komşu “güzellik”, gözlenen bağımsız ad “yarışma”. Eksiz ad sayısı 2, bu yazımda seçili eylem adı yolunun sayısı 0. Kuralın gerekçesi “türemiş tamlayan ve bağımsız ad kanıtı”.

P21 aramasında “yarışma” ad köklü kaynak yolu yok. BPE’ye dönüş yanlış kabulü önleyebilir. Doğru bir morfolojik çözüm üretmez.

## P565 ile aynı konumlardaki değişimler

| Grup | Konum | Doğru | Yanlış | Belirsiz | BPE | Bölünmüş | Aynı karar ve kimlikler | Doğru kaybı |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 3. tekil iyelik ve yönelme | 32 | 28 | 0 | 0 | 4 | 0 | 31 | 0 |
| Diğer 3. tekil iyelik | 252 | 201 | 4 | 5 | 42 | 0 | 252 | 0 |
| Diğer eylem adları | 468 | 332 | 3 | 14 | 119 | 0 | 468 | 0 |
| Son iki grubun toplamı | 720 | 533 | 7 | 19 | 161 | 0 | 720 | 0 |
| Tüm eylem adları | 752 | 561 | 7 | 19 | 165 | 0 | 751 | 0 |
| 752 dışında | 27.698 | 21.460 | 391 | 1.278 | 4.459 | 110 | 27.698 | 0 |
| Tümü | 28.450 | 22.021 | 398 | 1.297 | 4.624 | 110 | 28.449 | 0 |
| Değişenler | 1 | 0 | 0 | 0 | 1 | 0 | 0 | 0 |

Toplam doğru farkı +0, yanlış farkı -1, BPE farkı +1.
22.021 doğru içinde 46/46 kazanım ve 42/42 geri alınan doğru aynı kimlikleri korudu.

## 515 konumluk panel

Tarihsel eşleşme, P546 önerisinin aday anahtarı ve kimliklerinin arşivde doğrulanmasıdır. Kabul sütunu yalnız hedef kimlikleriyle üretilen doğru çıktıları sayar.

| Grup | Hedef | Doğru kabul | Yanlış kabul | BPE | P565 ile aynı |
|---|---:|---:|---:|---:|---:|
| İlk 484 | 484 | 484 | 0 | 0 | 484 |
| Ek beş | 5 | 0 | 0 | 5 | 5 |
| Kalan 26 | 0 | — | 26 | 0 | 26 |

## Veri kümeleri ve ölçüm düzeyleri

| Kapsam | Sistem | Konum | Etiketli | Doğru | Yanlış | Belirsiz | BPE | Bölünmüş | Doğru öneriye ret | Kabul uyumu |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| DEV tam | P185 | 23.478 | 23.298 | 19.522 | 155 | 3 | 3.688 | 110 | 1.549 | %99,212 |
| DEV tam | P565 | 23.478 | 23.298 | 19.563 | 146 | 3 | 3.656 | 110 | 1.508 | %99,259 |
| DEV tam | P566 | 23.478 | 23.298 | 19.563 | 145 | 3 | 3.657 | 110 | 1.508 | %99,264 |
| Web tam | P185 | 4.972 | 3.148 | 2.453 | 260 | 1.294 | 965 | 0 | 308 | %90,417 |
| Web tam | P565 | 4.972 | 3.148 | 2.458 | 253 | 1.294 | 967 | 0 | 303 | %90,668 |
| Web tam | P566 | 4.972 | 3.148 | 2.458 | 253 | 1.294 | 967 | 0 | 303 | %90,668 |
| Web kök | P185 | 4.972 | 3.788 | 2.951 | 259 | 797 | 965 | 0 | — | %91,931 |
| Web kök | P565 | 4.972 | 3.788 | 2.951 | 257 | 797 | 967 | 0 | — | %91,989 |
| Web kök | P566 | 4.972 | 3.788 | 2.951 | 257 | 797 | 967 | 0 | — | %91,989 |

Kabul uyumunun paydası doğru ve yanlış kabul toplamıdır. Webde kök ve tam yol ölçümleri örtüşür. DEV ve P225 geliştirme verisidir. Bağımsız test, eğitim, eşik değişikliği veya üretime aktarım yapılmadı.

## Kayıtlar

- kontroller.json (yerel kayıt)
- izler.jsonl.gz (yerel kayıt)
- iz_makbuzu.json (yerel kayıt)
- [sonuclar.json](runs/20261223T222438493711Z/sonuclar.json)
- karsilastirma.tsv (yerel kayıt)
- belgeler.tsv (yerel kayıt)
- kararlar.tsv.gz (yerel kayıt)
- eylem_adi_752.tsv (yerel kayıt)
- yonelme_32.tsv (yerel kayıt)
- kontrol_720.tsv (yerel kayıt)
- degisenler.tsv (yerel kayıt)
- panel_515.tsv (yerel kayıt)
- koruma_22021.tsv.gz (yerel kayıt)
- engellenen_17.tsv (yerel kayıt)
- kazanim_46.tsv (yerel kayıt)
- geri_alinan_42.tsv (yerel kayıt)
- hedef.tsv (yerel kayıt)
- [receipt.json](runs/20261223T222438493711Z/receipt.json)
- run.log (yerel kayıt)
