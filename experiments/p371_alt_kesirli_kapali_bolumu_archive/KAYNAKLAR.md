# P371 · Kayıt izi ve denetimler

[Sonuç](SONUC.md) · [Desenler](DESENLER.md) · [Makbuz](receipt.json)

## Üç kaynağın karşılaştırılması

[Desen kayıtları](DESENLER.md) üç hedefi ve 17 bağlam konumunu aktardı. P8 satırları (yerel kayıt) ile P15 TRAIN kayıtlarında (yerel kayıt) yazım ve aday kümeleri karşılaştırıldı. Üç adreste de P8, P12 ve P15 etiketi `bölüm+Noun+A3sg+Pnon+Acc`. Önerilen `bölüm+Noun+A3sg+P3sg+Nom` mevcut adaylardan biri.

| Konum | P8 satırı | P15 satırı | P21 üstveri satırı | Birim | İşaret | Taslak tercihi |
|---|---:|---:|---:|---:|---:|---:|
| 1.15.138/2 | 87667 | 6073 | 38207 | 4 | 156233 | 156234 |
| 2.1.3760/2 | 169202 | 10956 | 80736 | 4 | 368257 | 368258 |
| 3.36.42/2 | 245708 | 15375 | 116622 | 4 | 546241 | 546242 |

Dosya satırları birden, sözcük, birim ve aday dizinleri sıfırdan başlıyor. Eğitim işaretleri (yerel kayıt) üç ayrı belge ve bağlam imzasına ait. Üçü de iç eğitimde.

## Kapsam

Tarama (yerel kayıt) 27.512 cümle ve 364.498 TRAIN konumunu kapsıyor. Her hedefin önceki ve sonraki ikişer kaydıyla birlikte 15 cümle, 216 konum okundu. Bağlam dosyası (yerel kayıt) karşılaştırmalarla birlikte 40 belgeden 101 cümle, 98 ayrı metin ve 1.799 konum içeriyor. Önceki arşivle 1.205 adres ortak, 594 adres yeni.

- [Desen kayıtları](DESENLER.md) “gövdesinin”den iki sözcük sonra “bölüm” ile başlayan dört yazım var. P370’teki 1.15.137/23 “bu bölümü” ayrıca gösterildi. 1.15.141/6 “üst bölümünü” farklı bir parçayı anlatıyor.
- [Desen kayıtları](DESENLER.md) “kesirli”den hemen sonra gelen üç yazım var. İlki “bölümü”, diğer ikisi “bölüm”. 2.1.3762/8 “tam sayı bölümü” ayrı tutuldu.
- [Desen kayıtları](DESENLER.md) 3.36 belgesinde, etiketi `+Num+Card` ile biten bir sözcüğün hemen ardından “kişilik” gelen iki cümle. Sayılar ve noktalama ham kayıtlarda korundu. Hedefteki 80 için ayrıca P21 adayı çıkarılmadı.
- [Desen kayıtları](DESENLER.md) ilk kaynak etiketinin `+Gen` ile bitmesi, ikincinin son türetim grubunda `+Adj` bulunması ve üçüncünün `+Noun+A3sg+P3sg+Nom` ya da `+Noun+A3sg+Pnon+Acc` ile bitmesi arandı. Sıfat-fiiller de bu ölçüte girebilir. 38 cümle kaydında 37 ayrı metin var. Sayım kaynak etiketlerini gösteriyor.
- P370’ten kalan 24 “bölümü / Bölümü” adresinin dördünde iki soldaki etiket ilgi durumunda. “Aşağı inin ve bölümü…” cümlesindeki “ve” bağlaç. [Desen kayıtları](DESENLER.md) bu üç karara katılmadı. “İnin” için kaynak ad ve ilgi etiketini seçmiş. P21’de emir adayı da bulunuyor.

## Aday ve seçim kayıtları

P11’den aktarılan kayıt (yerel kayıt) ve P21 önbelleğiyle 68 yazım (yerel kayıt) incelendi. 208 aday yolunun (yerel kayıt) yüzeyleri 345.127 ID’lik sözlük üzerinden doğrulandı. 137 kanıt konumunun (yerel kayıt) 119’unda üstveri, 17’sinde tekil sıklık anahtarı, birinde SAME_ROOT_PATH_GAP kaydı var. Bu son kayıt 1.15.137/4 “aşağı” sözcüğünde. P370’te de görülen bu komşu yol eksikliği yeni seçici hatası sayılmadı.

Üç hedefte aynı üç yol (yerel kayıt) var. Belirtme için 104664 + 223454, üçüncü tekil iyelik için 104664 + 224060, “bölü + m + ü” için 104556 + 224038 + 223454. Doğal iç eğitimde (yerel kayıt) 44 küçük ve beş büyük baş harfli yazım aynı belirtme anahtarını taşıyor. “Bölüm” kökünün yalın üçüncü tekil iyelik yolunun işaret sayısı sıfır. Kökten bağımsız belirtme deseni 3.426, iyelik deseni 9.324 kez işaretli. P17 iki desene de 144’er işaret ekliyor. Ortak sıklıklar üç kez toplanmadı.

Geçmiş seçimlerde (yerel kayıt) önceki 29 adres, üç hedef ve P372 için seçilen iki adres (yerel kayıt) denetlendi. Tek iç seçim (yerel kayıt) P366’daki 3.232.13/4 adresine ait. Bu dilimde P23 ile ortak adres yok. İnsan doğrulaması veya model ölçümü yapılmadı.
