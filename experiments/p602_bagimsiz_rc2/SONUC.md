# P602 · TürkTokenizer P601 · v0.2.0-rc.2

**Temiz kurulum ve P601 karşılaştırması geçti.**

| Denetim | Eşleşen | Beklenen |
|---|---:|---:|
| Tüm karar alanları aynı cümle | 2.497 | 2.497 |
| Aralığı, seçimi ve dizisi aynı konum | 28.450 | 28.450 |
| Cümlede aynı sıradaki token kimliği | 99.675 | 99.675 |
| Kaynak aralığına hizalanamayan kabul | 2 | 2 |

Kurulu motor 99.675 token üretti. DEV’de 1.985 cümle ve 23.478 konum, P225’te 512 cümle ve 4.972 konum denetlendi. 51 partide aynı arşivden doğrulanarak yeniden kullanılan cümle sayısı 0.

## Temiz kurulum

Windows x64, CPython 3.11.9, NumPy 1.26.4 ve SciPy 1.14.1. Çevrimdışı kurulum, pip check, CLI sürümü, CLI ve API eşitliği ile 10 API kontrolü geçti. 166 kilitli P21 dosyası dahil 358 çekirdek dosyası doğrulandı. İzole Python istemcisinde proje dosyası okuması, proje modülü veya ağ bağlantısı saptanmadı.

## P601 adreslerinin korunması

| P601 grubu | Aynı karar | Hedef |
|---|---:|---:|
| P571 doğru kabul | 22.021 | 22.021 |
| Kazanım | 238 | 238 |
| Doğru kabul | 22.259 | 22.259 |
| P571 doğru tekil dizi | 21.458 | 21.458 |
| Doğru tekil dizi | 21.680 | 21.680 |
| Yeni doğru tekil dizi | 222 | 222 |
| Dizi sabitken düzelen | 12 | 12 |
| Çoklu yol kazanımı | 4 | 4 |
| Engelleme | 27 | 27 |
| Tarihsel karar | 489 | 489 |
| Kalan yanlış kabul | 150 | 150 |

P601’in 22.259/22.409 doğru kabul ve 21.680/21.781 doğru tekil dizi sonucu korundu. P601’deki 150 yanlış kabul de aynen kaldı.

Kaynak etiketleri yeniden puanlanmadı. Tablodaki gruplar örtüşebilir. DEV ve P225 geliştirme verileridir. Bu denetim yeni metinlerdeki doğruluğu ölçmez. Eğitim, kalibrasyon, kapalı TEST, kararlı sürüm değişikliği veya yayın yapılmadı.

## Yerel çıktılar

* Çevrimdışı ZIP (yerel kayıt) ve SHA-256 (yerel kayıt)
* Python wheel (yerel kayıt)
* ZIP SHA-256 `d253d26271b877ba1f6b3d6bc9b5836e3f0b2bfd9101000441fa6bb7eaff2d55`
* İçerik (yerel kayıt) · Kurulum (yerel kayıt) · Karşılaştırma (yerel kayıt)
* Konumlar (yerel kayıt) · Konum farkları (yerel kayıt) · [Makbuz](runs/20261224T165231977800Z/receipt.json)

Yalnız ZIP ve yanında verilen özet dosyası dağıtım için adaydır. Karşılaştırma kayıtlarını ve günlükleri yerel tutun.
