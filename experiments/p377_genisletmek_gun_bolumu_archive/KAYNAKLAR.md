# P377 · Kaynak izleri ve denetimler

[Sonuç](SONUC.md) · [Desenler](DESENLER.md) · [Makbuz](receipt.json)

## Hedefler

[Desen kayıtları](DESENLER.md) aynı belgedeki iki cümle ve 36 konum aktardı. P8 (yerel kayıt), P12 ve P15 TRAIN (yerel kayıt) iki hedefte de `bölüm+Noun+A3sg+Pnon+Acc` işaretliyor. `bölüm+Noun+A3sg+P3sg+Nom` iki kaydın aday listesinde de var.

| Konum | P8 satırı | P15 satırı | P21 üstveri satırı | Birim | İşaret | Taslak tercihi |
|---|---:|---:|---:|---:|---:|---:|
| 2.1.93/3 | 113096 | 7290 | 48935 | 6 | 200389 | 200389 |
| 2.1.1541/24 | 135349 | 8738 | 61512 | 48 | 267920 | 267921 |

Dosya satırları birden, sözcük, birim ve aday dizinleri sıfırdan başlıyor. İki işaret (yerel kayıt) iç eğitimde. P21’de her iki adreste de üç farklı anahtar ve üç farklı ID dizisi var. 104664 + 223454 belirtme, 104664 + 224060 üçüncü tekil iyelik, 104556 + 224038 + 223454 “bölü + m + ü” okuması.

## Öbeklerin denetimi

Bağlantı kayıtlarında (yerel kayıt) iki cümlenin tüm sözcük ve karakter aralıkları saklandı. Aşağıdaki yollar P21’deki kaynak karşılıklarıdır.

| Biçim | Parçalar | ID | İlişki |
|---|---|---|---|
| genişletmek | genişle + t + mek | 217061 + 223015 + 223147 | Amaç öbeği, nesne bölümü |
| seçeneğini | seçeneğ + i + ni | 49957 + 224055 + 223472 | İyelik ve belirtme, tıklatın emrinin nesnesi |
| tıklatın | tıklat + ∅ + ın | 74728 + 224146 + 223844 | İkinci çoğul emir |
| insanların | insan + lar + ın | 10950 + 222970 + 223533 | Sıfat-fiilin ilgi ekli öznesi |
| seyrederek | seyred + erek | 51414 + 223293 | Zarf-fiil |
| geçirdikleri | geç + ir + dik + leri | 216810 + 224452 + 223186 + 224126 | Sıfat-fiil ve üçüncü çoğul kişi |
| gün | gün | 219378 | Süre adının ilk ögesi |

2.1.1541 ve 2.1.2525 kayıtlarında sıfır tabanlı 20–22 aralığında aynı “televizyon seyrederek geçirdikleri” dizisi var. İkisinde de 23 ve 24. dizinlerde bir süre adı yer alıyor. Kaynaktaki noktalama ve sözcükler değişmeden saklandı.

## Karşılaştırma olarak tutulan komşular

| Konum | Yazım | Kaynak | Bağlama uyan aday | İşaret | Aday dizini |
|---|---|---|---|---:|---:|
| 2.1.93/1 | inin | Ad ve ilgi eki | in- fiili, emir ve ikinci çoğul | 200384 | 200386 |
| 2.1.1541/4 | işlevi | Belirtme | Üçüncü tekil iyelik | 267815 | 267816 |
| 2.1.1541/11 | şeyin | İkinci tekil iyelik | İlgi eki | 267850 | 267849 |
| 2.1.2525/4 | işlevi | Belirtme | Üçüncü tekil iyelik | 312190 | 312191 |
| 2.1.2525/24 | dilimi | dil + im + i | dilim + i, üçüncü tekil iyelik | 312311 | 312313 |

Komşu adaylarının (yerel kayıt) eğitim işaretleri korundu. “İşlevi … kullanılır” içinde edilgen yüklemin öznesi işlev adı. Önceki 2.1.1540/4 “işlevini verir” kaydında ise aynı kök hem iyelik hem belirtme alıyor. “Herhangi bir şeyin değişimini” tamlamasında ilgi eki, değişim adındaki iyeliğe bağlanıyor. “Dilimi” için kaynak 184729 + 224028 + 223449, bağlam okuması 185203 + 224055.

## Kapsam ve sayım

- Tarama (yerel kayıt) P15 TRAIN’in 27.512 cümlesini ve 364.498 konumunu kapsıyor. Yakın bağlamda (yerel kayıt) on cümle ve 140 konum var. Karşılaştırmalarla birlikte 24 belgeden 67 cümle kaydı, 65 farklı metin ve 1.347 konum saklandı. P376 ile 1.117 adres ortak. 230 yeni adresle toplam 77.176 oldu.
- [Karşılaştırmalarda](karsilastirma.json) üç seyrederek, beş geçirdikleri adresi var. Bu gruplarda iki cümle ortak. Bölümü ardından mastar ve için gelen iki konum 2.1.93/3 ve 2.1.6122/0. İkincisi P368’de incelendi.
- 48 yazımda (yerel kayıt) 237 yolun (yerel kayıt) yüzeyleri 345.127 ID’lik sözlükle karşılaştırıldı. P21 farkı olan beş yazımın önceki adayları (yerel kayıt) saklandı. 123 kanıt adresi (yerel kayıt) 109 üstveri, 13 tekil sıklık anahtarı ve P376’dan gelen 2.1.470/10 odaklanılan için bir ROOT_GAP içeriyor. İki yeni hedefte de kaynak yolu mevcut.
- Doğal iç eğitimde (yerel kayıt) belirtme anahtarı 44 küçük, beş büyük harfli bölüm yazımında işaretli. Aynı kökün yalın üçüncü tekil iyelik yolu hiç işaretlenmemiş. Kökten bağımsız belirtme deseni 3.426, iyelik deseni 9.324 kez geçiyor. P17 her desene 144 örnek ekliyor.
- Geçmiş seçimlerde (yerel kayıt) 45 eski adres, iki hedef ve P378 için ayrılan iki adres (yerel kayıt) kontrol edildi. 49 bölüm konumundaki tek iç seçim (yerel kayıt) P366’daki 3.232.13/4. P23 ile örtüşen adres yok.

Ajan taslağıdır. Yeni eğitim, puanlama veya bağımsız insan incelemesi yapılmadı.
