# P479 · İki görevde ortak fiziksel yol

**Tek desteklenen yolu kalan soru sayısı 304’ten 322’ye çıktı.** 20 soruda destek kümesi daraldı. 18’i tek yola indi, ikisinde birden fazla yol kaldı. Çoklu soru sayısı 53’ten 35’e, bu soruların bulunduğu ayrı adres sayısı 50’den 32’ye düştü.

| Gösterge | P478 | P479 |
|---|---:|---:|
| Tek hedef yolu ve bağ | 304 | 322 |
| Çoklu hedef yolu ve bağ | 53 | 35 |
| Desteklenen ajan tercihi ve bağ | 348 | 348 |
| Desteklenen kaynak yolu ve bağ | 122 | 122 |
| Bağ uyumu | 383 | 383 |
| Açık ilişki | 6 | 6 |

## 24 çift görevli adres

- **21 “ederken”** için K12.1 zaman bağı ve K10.2 birleşik eylem aynı fiil yolunda buluştu. 18 K10.2 sorusunda altı seçenekten bire inildi. Diğer üç adreste iki görev de zaten tek yolu destekliyordu.
- **Üç içerik ve edilgenlik çiftinde** K16.3 ile K17.2 bir arada değerlendirildi. “Karşılanmayacağı” için 10 ve 6 yolun ortak kümesi 6, “düşürüleceği” için 4 ve 4 yolun ortak kümesi 4, “tamamlanamayacağı” için 6 ve 4 yolun ortak kümesi 4 oldu. Bu üç adres altı çoklu sorudur.
- Her çiftte iki ajan tercihi desteklendi. İki kaynak yolunun birden desteklendiği üç adres içerik ve edilgenlik grubunda. “Ederken” kaynakta ad köklü eder + CONV_KEN, iki görevde fiil köklü et + TAM_AOR + CONV_KEN. Kaynak yolu P21 adaylarında bulunuyor, P479 öncesinde de iki görevin destek kümelerinin dışındaydı. Yeni bir kaynak veya ajan desteği kaybı yok.

29 tek görevli çoklu kontrolün destek kümeleri değişmedi. Çift grubu dışındaki iki “düşünmeden” adresinde K13.5 ayrı paketlerde yinelenmişti. Aynı dal iki bağımsız oy olarak kullanılmadı. Kesişimi boş olan uygun çift çıkmadı.

## Kapsam ve sonraki denetim

389 soruluk envanterde (yerel kayıt) yalnız daralan 20 sorunun uyumlu yol sayısı güncellendi. “son” sütunu ilişki kararının aşamasını koruyor. Yol karşılaştırması değişen sorularda (yerel kayıt) ayrıca kayıtlıdır. 383 uyum içinde dokuz hedefin yol desteği yok, 17 soruda yalnız ilişki ölçülüyor. Altı açık soru (yerel kayıt) iki eksik dayanak ve dört eksik çatı yolundan oluşuyor. Üç yazım önerisi, 52 eski aday eksiği, 63 kontrol ve 95 etkin ek öneri ayrı kaldı.

Kalan 35 soruda (yerel kayıt) kişi uyumu, doğrudan gövde ve türetme, ek-fiil, fiilimsi ve çatı ayrımları var. P480’de bu 32 adreste yapısal ve bağlamsal kanıtı ayrı sınamak, 322 eski tek yolu ve iki tür desteği izlemek gerekiyor.

Koşu `20261220T180330045580Z` için 1.979 kaynak, 15 paket dosyası, 11 çıktı ve 31 yapay sınama kaydı doğrulandı. 6.834 karar 5.913 adreste incelendi. Önceden görülmüş TRAIN kayıtları ve ajan taslakları kullanıldı. Tek yol kalması doğruluğu kanıtlamaz. Yeni koşu, eğitim, kalibrasyon, kapalı TEST ve üretime aktarım yok.

[Sonuç](SONUC.md) · Çiftler (yerel kayıt) · Kontroller (yerel kayıt) · Ek çakışmalar (yerel kayıt) · Dallar (yerel kayıt) · Paketler (yerel kayıt) · [Özet](kosu_incelemesi.json) · [Koşu makbuzu](runs/20261220T180330045580Z/receipt.json) · [İnceleme makbuzu](kosu_inceleme_makbuzu.json)
