# P503 · Koşu incelemesi

**Tamamlandı ve doğrulandı.** P500 planındaki üç toplu incelemenin sonuçları P501–P503 eğitim karar raporunda (yerel kayıt) birleştirildi. Kullanıcı onayı bekleniyor.

[Koşu özeti](SONUC.md) · [Kapsam](YONTEM.md) · [Koşu makbuzu](runs/20261220T234405008211Z/receipt.json) · [İnceleme kaydı](kosu_incelemesi.json)

## Denetim

- Koşu \`20261220T234405008211Z\` için COMPLETE, son çalışma işaretçileri, hazırlık kimliği, 3.107 kaynak, 16 paket dosyası, 34 sınama kaydı ve 11 çıktı doğrulandı. Deney tekrarlanmadı.
- P436’nın 32.385 iç geliştirme konumu ve P502’nin dört öneri koşulu önceki kayıtlarla uyuştu. 31.231 karşılaştırılabilir konumun 25.498’i görülmüş, 5.733’ü yeni yazım. Karşılaştırılamayan 1.154 konumun 291’i yeni.
- Yeni yazımların yedi ayrık sözcük grubundaki, 16 kök ve zincir hücresindeki ve üç iç roldeki toplamları birbirini doğruladı. Sayımlar konum, erişilebilir kaynak yolu, eşleşme, başka seçim, eksik aday, kök ve tür düzeyinde denetlendi.
- Rol tablosundaki (yerel kayıt) yeni yazımlarda fit için 1.449 / 1.828, threshold için 1.544 / 1.912, assessment için 1.627 / 1.993 tam eşleşme var. Bu roller önceden geliştirmede kullanıldı.
- Kontrollerde (yerel kayıt) 78 izleme adresinden yalnız “kayıplarımız” (3.337.45/7) iç bölümle kesişti. Son koşul burada öneri üretmedi. Bu konum çıkarıldığında 14 olası düzeltme ve 246 bozulma sayısı değişmiyor. Üç yazım ve 52 eksik aday dışlamasının hiçbiri iç bölümde yer almadı.

[P501 incelemesi](../p501_isaret_erisimi/KOSU-INCELEMESI.md) · [P502 incelemesi](../p502_ortak_isaret_maliyeti/KOSU-INCELEMESI.md) · [P436 karşılaştırması](../p436_gorulmeyen_bicimler/KOSU-INCELEMESI.md)

Bu inceleme geliştirme amaçlı bir ajan taslağıdır. Model puanı üretilmedi. P21, eğitim etiketleri, üretim ve kapalı TEST korundu. Yeni deney veya eğitim başlatılmadı.
