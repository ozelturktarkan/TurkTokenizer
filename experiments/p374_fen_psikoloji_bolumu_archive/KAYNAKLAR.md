# P374 · Kayıt izi ve denetimler

[Sonuç](SONUC.md) · [Desenler](DESENLER.md) · [Makbuz](receipt.json)

## Üç hedef

[Desen kayıtları](DESENLER.md) üç ayrı belgeden üç cümle ve 109 konum aktardı. P8 satırları (yerel kayıt) ve P15 TRAIN kayıtları (yerel kayıt) karşılaştırıldı. Her üç konumun P8, P12 ve P15 etiketi `bölüm+Noun+A3sg+Pnon+Acc`. Taslak önerisi `bölüm+Noun+A3sg+P3sg+Nom` üç kaynak aday listesinde de mevcut.

| Konum | P8 satırı | P15 satırı | P21 üstveri satırı | Birim | İşaret | Taslak tercihi |
|---|---:|---:|---:|---:|---:|---:|
| 3.14.1/25 | 225849 | 14411 | 109654 | 50 | 516157 | 516158 |
| 3.23.10/6 | 233060 | 14669 | 111896 | 12 | 525774 | 525775 |
| 3.287.30/3 | 465464 | 24543 | 186300 | 6 | 842284 | 842285 |

Dosya satırları birden, sözcük, birim ve aday dizinleri sıfırdan başlıyor. Üç işaret (yerel kayıt) iç eğitimde. P15 büyük harfli iki örnekte ayrıca özel ad adayı içeriyor. P21’de iki yazımda da aynı üç anahtar bulunuyor. “bölü + m + ü” yolu küçük harfle 104556 + 224038 + 223454, büyük harfle 104555 + 224038 + 223454.

## Sağ komşular

| Konum | Yazım | Kaynak | P21’deki karşılığı |
|---|---|---|---|
| 3.14.1/26 | öğretmeni | öğretmen+Noun+A3sg+P3sg+Nom | 40108 + 224055 |
| 3.23.10/7 | Başkanı | başkan+Noun+A3sg+P3sg+Nom | 64538 + 224054 |
| 3.287.30/4 | mezunu | mezun+Noun+A3sg+P3sg+Nom | Kaynak anahtarı eksik. P21 eğitim açığı satırı 8880 |

[Karşılaştırma](karsilastirma.json) altı öğretmeni, öncesinde “bölümü” veya kaynakta `+Noun+A3sg+P3sg+Nom` olan 32 başkanı ve 11 mezunu konumunu içeriyor. Yazımlar Türkçeye göre küçük harfe çevrilerek eşleştirildi. Kaynak, bu 49 konumda da tekil ad üzerinde üçüncü tekil iyelik ve yalın durum bildiriyor. İlk iki grupta tam kaynak yolu P21’de mevcut.

- [Desen kayıtları](DESENLER.md) on cümle kaydında. Altı küçük harfli kayıt P21 eğitim açığı satırları 8876–8881’de, büyük harfli kayıt 3686’da. P21’de sıfat köküyle adlaşma sonrası iyelik ve belirtme adayları var.
- Dört konumun kaydı P21 iç değerlendirme kaynağının 27262, 27615, 27628 ve 30769. satırlarında. Arşivde (yerel kayıt) `inner_unreachable` olarak saklandı. Her birinde `reachable=false` ve kayıtlı seçim `ADJ + ZERO_NOUN + POSS_3_SING`. Bu dört karşılaştırmaya eğitim açığı satırı atanmadı.
- Aynı kökte ayrıca sekiz “mezun” sıfatı ve bir “mezunlarının” adı var. Gruplar örtüşüyor. Bu karşılaştırmalar için etiket önerilmedi.

## Kapsam

Tarama (yerel kayıt) P15 TRAIN’in 27.512 cümlesini ve 364.498 konumunu kapsıyor. Yakın bağlam (yerel kayıt) aynı belge içinde hedefin iki yanındaki en çok ikişer kayıtla 13 cümle ve 260 konum. Karşılaştırmalarla birlikte 55 belgeden 116 cümle kaydı, 114 farklı metin ve 2.506 konum korundu. Önceki arşivle 1.318 adres ortak. 1.188 yeni adresle toplam 75.910 oldu.

- 46 yazım (yerel kayıt) için 138 yolun (yerel kayıt) yüzeyleri 345.127 ID’lik sözlükle karşılaştırıldı. P21 farkı bulunan çalıştı, seçerken ve içeren için eski adaylar (yerel kayıt) saklandı.
- 152 kanıt adresinin 117’sinde üstveri, 21’inde tekil sıklık anahtarı, onunda eğitim açığı ve dördünde iç değerlendirmede erişilemeyen kaynak anahtarı var. Eğitim açıklarından dokuzu ROOT_POS_GAP, biri ROOT_GAP. Hiçbiri üç “bölümü” hedefinde bulunmuyor.
- Doğal iç eğitimde (yerel kayıt) belirtme anahtarı 44 küçük ve beş büyük harfli “bölümü” konumunda işaretli. Bu kökün yalın üçüncü tekil iyelik yolu hiç işaretlenmemiş. Kökten bağımsız belirtme deseni 3.426, iyelik deseni 9.324 kez geçiyor. P17 her desene 144 örnek ekliyor. Ortak sayımlar yalnız bir kez sayıldı.
- Geçmiş seçimlerde (yerel kayıt) 36 eski adres, üç hedef ve P375 için ayrılan dört adres (yerel kayıt) kontrol edildi. Bu 43 “bölümü” konumundaki tek iç seçim (yerel kayıt) P366’daki 3.232.13/4. P23 ile ortak dört bağlam sözcüğü GEÇER, Bütün, bloklarını ve MİLLİ, 152 kanıt adresinin dışında kaldı. Kaynak düzeltmesi uygulanmadı.

Ajan taslağıdır. Yeni eğitim, puanlama veya bağımsız insan incelemesi yapılmadı.
