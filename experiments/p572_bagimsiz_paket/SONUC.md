# P572 · P571 bağımsız kurulum denetimi

**Temiz kurulum ve bütün karşılaştırmalar geçti.**

Yeni ortamda 2.497/2.497 cümle tüm alanlarda eşleşti.
DEV 1985 ve P225 512 cümle. 99685 token üretildi.
51 partide önceki çalıştırmadan kullanılan cümle sayısı 0.

## Kurulum

* Windows x64, CPython 3.11.9, NumPy 1.26.4 ve SciPy 1.14.1
* Çevrimdışı pip kurulumu, pip check, CLI sürümü ve 10 API denetimi geçti.
* P21 kilidine bağlı 166 dosya dahil 248 çekirdek dosyası doğrulandı.
* İzole süreçte proje modülü, proje dosyası okuması veya ağ bağlantısı saptanmadı.
* Cümle başına kimlik dizisi, sınırlar, rota, adaylar, puanlar, üç kol ve karar aşamaları karşılaştırıldı.

## P571 ile ilişki

Kayıtlı P571 çıktıları birebir yeniden üretildi. P571'in 28.450 konumlu değerlendirmesindeki 22021 doğru kabul, 27 engelleme ve 489 tarihsel eşleşme (484 doğru kabul ve 5 BPE) bu eşitlikle korunuyor.
P571 kaydındaki 388 yanlış kabul de sürüyor.

Bu bir DEV ve P225 regresyon denetimidir. Etiketler tekrar puanlanmadı. Kapalı TEST açılmadı. P21 seçimi değişmedi. Otomatik yayın yapılmadı.

## Yerel dosyalar

* Çevrimdışı ZIP (yerel kayıt) ve SHA-256 (yerel kayıt)
* Python wheel (yerel kayıt)
* Dosya listesi (yerel kayıt), kurulum (yerel kayıt) ve karşılaştırma (yerel kayıt)
* ZIP SHA-256 `de2ff9d0adc768ae1b360547fa0257e3b207506d9d4246e1cee0bbdc8299c009`

Yayın öncesinde paket içeriği ve köken bildirimleri ayrıca incelenmeli. Çekirdek, kilitteki eski inceleme kayıtlarını ve modellerin gerektirdiği destek tablolarını içerir.
