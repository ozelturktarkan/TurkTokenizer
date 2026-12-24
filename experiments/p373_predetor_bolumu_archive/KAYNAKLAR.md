# P373 · Kayıt izi ve denetimler

[Sonuç](SONUC.md) · [Desenler](DESENLER.md) · [Makbuz](receipt.json)

## İki hedef

[Desen kayıtları](DESENLER.md) aynı belgeden iki cümle ve 35 konum aktardı. P8 satırları (yerel kayıt) ve P15 TRAIN kayıtları (yerel kayıt) karşılaştırıldı. İki konumun da P8, P12 ve P15 etiketi `bölüm+Noun+A3sg+Pnon+Acc`. Taslaktaki `bölüm+Noun+A3sg+P3sg+Nom` kayıtlı adaylar arasında bulunuyor.

| Konum | P8 satırı | P15 satırı | P21 üstveri satırı | Birim | İşaret | Taslak tercihi |
|---|---:|---:|---:|---:|---:|---:|
| 3.35.25/18 | 244043 | 15275 | 115913 | 36 | 543184 | 543185 |
| 3.35.26/1 | 244049 | 15276 | 115915 | 2 | 543189 | 543190 |

Dosya satırları birden, sözcük, birim ve aday dizinleri sıfırdan başlıyor. İşaretler (yerel kayıt) iç eğitim kayıtlarına ait. “Bölümü” için iki adreste de üç fiziksel yol var. 104664 + 223454 belirtme, 104664 + 224060 üçüncü tekil iyelik, 104556 + 224038 + 223454 ise “bölü + m + ü” okuması.

## Özel adların kaynak izleri

İki hedefin çevresinde (yerel kayıt) ikişer önceki ve sonraki kayıt, ortak cümleler bir kez sayılınca altı cümle ve 76 konum oluşturuyor. Adlara ilişkin aday kanıtı (yerel kayıt) ayrıca 3.35.29’daki “Kelp Forest”ı içeriyor.

| Yazım | Adresler | P8 satırları | P21 eksik yol satırları |
|---|---|---|---|
| Predetor | 3.35.25/12, 3.35.26/0, 3.35.28/4 | 244037, 244048, 244082 | 4467, 4468, 4469 |
| Kelp | 3.35.25/14, 3.35.28/7, 3.35.29/0 | 244039, 244085, 244092 | 3134, 3135, 3136 |
| Forest | 3.35.25/15, 3.35.28/8, 3.35.29/1 | 244040, 244086, 244093 | 1945, 1946, 1947 |

Predetor ve Kelp için önbellekte arama tamamlanmış, yol sayısı sıfır. Her yazımın üç kullanımına karşılık tek bir önbellek kaydı var. Forest için P15 genel ad, P21 özel ad yolu veriyor. Ad ve sayı bağları (yerel kayıt) özgün sözcük sınırlarıyla gösterildi. “İki” P15’te sayı etiketiyle saklandı. Sayı ve noktalama için ayrıca P21 adayı çıkarılmadı.

## Kapsam

Tarama (yerel kayıt) P15 TRAIN’de 27.512 cümle ve 364.498 konumu kapsıyor. [Karşılaştırmalarla](karsilastirma.json) birlikte 21 belgeden 61 cümle kaydı, 59 farklı metin ve 1.224 konum saklandı. Önceki arşivle 1.092 adres ortak. 132 yeni adresle toplam 74.722 oldu.

- “Adlı”nın hemen ardından “iki” gelen tek adres 3.35.25/16. Hemen öncesindeki kaynak etiketi `+Num+Card` ile biten tek “bölümü” aynı cümlede. Bu tek örnek genelleme için yeterli değil.
- 3.35 belgesinde “bölüm” ile başlayan dört yazım konumu var. İki hedefi izleyen 3.35.27/10 “bölümde” ve 3.35.28/9 “bölümünde” kaynakları korunuyor. TRAIN’de “akvaryum” ile başlayan yedi konum ayrıca gösterildi.
- P11 kaydı (yerel kayıt) ve P21 farklarıyla 43 yazım (yerel kayıt) incelendi. 101 yolun (yerel kayıt) yüzey parçaları 345.127 ID’lik sözlükle karşılaştırıldı.
- 100 kanıt adresinde (yerel kayıt) 77 üstveri, altı tekil sıklık anahtarı ve 17 kaynak yolu eksikliği var. Yedi NO_NATIVE_PATH, sekiz ROOT_POS_GAP ve iki ROOT_GAP kaydı bulunuyor. Bu sayılar bağlam ve karşılaştırma adreslerine ait. İki “bölümü” hedefinin ikisinde de kaynak yolu mevcut.
- Doğal iç eğitimde (yerel kayıt) belirtme anahtarı 44 küçük ve beş büyük baş harfli “bölümü” yazımında işaretli. Aynı kökün yalın üçüncü tekil iyelik anahtarı hiç işaretlenmemiş. Kökten bağımsız belirtme deseni 3.426, iyelik deseni 9.324 kez geçiyor. P17 her desene 144 örnek ekliyor. Ortak sayımlar iki kez toplanmadı.

Geçmiş seçimlerde (yerel kayıt) eski 34 adres, iki hedef ve P374 için ayrılan üç adres (yerel kayıt) kontrol edildi. Tek iç seçim (yerel kayıt) P366’daki 3.232.13/4 kaydında. Bu dilimde P23 ile ortak adres yok. Bağımsız insan doğrulaması veya model ölçümü yapılmadı.
