# P370 · Kayıt izi ve denetimler

[Sonuç](SONUC.md) · [Desenler](DESENLER.md) · [Makbuz](receipt.json)

## Üç hedef

[Desen kayıtları](DESENLER.md) üç ayrı belgedeki üç cümleyi ve bu cümlelerdeki 67 konumu aktardı. P8 alanları (yerel kayıt) ile P15 TRAIN kayıtları (yerel kayıt) eşleştirildi. Üçünde de P8, P12 ve P15 etiketi `bölüm+Noun+A3sg+Pnon+Acc`.

| Adres | P8 satırı | P15 satırı | P21 üstveri satırı | Birim | İşaret | Taslak tercihi |
|---|---:|---:|---:|---:|---:|---:|
| 1.10.31/2 | 61490 | 4633 | 28833 | 4 | 118695 | 118696 |
| 1.15.137/23 | 87655 | 6072 | 38199 | 46 | 156211 | 156211 |
| 3.129.23/16 | 328755 | 18848 | 142036 | 32 | 654833 | 654833 |

Satırlar birden, sözcük, birim ve aday dizinleri sıfırdan başlıyor. İşaretler (yerel kayıt) iç eğitimde. İlk konumda `bölüm+Noun+A3sg+P3sg+Nom` P15 adayları arasında var. Üçünde de P21 yolu mevcut.

## Karşılaştırma kümeleri

Tarama (yerel kayıt) 27.512 TRAIN cümlesi ve 364.498 konum içeriyor. Hedef başına aynı belgedeki önceki ve sonraki ikişer kayıtla birlikte 15 cümle okundu. Karşılaştırmalarla bağlam dosyası (yerel kayıt) 37 belgeden 99 cümle kaydı, 97 ayrı metin ve 2.089 konumu kapsıyor. Önceki arşivle 1.640 konum ortak. 449 yeni adresle toplam 73.854 oldu.

- Türkçe küçük harfe çevirme yalnız tarama amacıyla yapıldı. “Bölümü” yazımının hemen önünde “o”, “bu” veya “şu” bulunan dört konum var. Bunların biri P369’da, üçü P370’te ele alındı.
- [Desen kayıtları](DESENLER.md) iki önceki etiket `+Gen` ile bitiyor. Aradaki sözcük “o”, “bu” veya “şu”. Son etiket `+Noun+A3sg+P3sg+Nom` ya da `+Noun+A3sg+Pnon+Acc` ile bitiyor. Yalnızca 1.10.31/2 P370 hedefi. P23 inceleme 60, 3.109.9/3 “isteği” için kaynak iyeliğini korumuş. Geçmiş kaydı (yerel kayıt) önceki ajan incelemesini ayrı tutuyor.
- [Desen kayıtları](DESENLER.md) konumu 25 cümlede. P15 üçüncü tekil iyelik ve belirtmeyi 25 kez, ikinci tekil iyelik ve belirtmeyi bir kez işaretlemiş. İkinci tekil işareti 3.93.40/11 adresinde. Bu dağılım kaynak sayımıdır. 53 “bölümü / Bölümü” konumuna eklenmedi.
- Kaynak etiketi `+ByDoingSo` ile biten ve hemen ardından “vermeyi” gelen tek konum 3.129.23/19 “gizleyerek”. Tek örnekten genel bir bağ kuralı çıkarılmadı.
- [Desen kayıtları](DESENLER.md) iki önceki etiketi ilgi durumunda olan dört kayıt bulundu. Üçünde aradaki sözcük sıfat. 2.1.93/3’te arada “ve” var. “İnin” için P15 ad ve ilgi seçmiş. P21’de in- fiilinin çoğul emir adayı da var. İki sözcük için de P370 kararı verilmedi.

## Aday ve eğitim kayıtları

Önceki beş aday kaydı (yerel kayıt) ve P21 farklarıyla 85 yazımın önbelleği (yerel kayıt) hazırlandı. 283 aday yolunda (yerel kayıt) sözcükler 345.127 ID’lik sözlüğün yüzey parçalarından doğrulandı. Kesme işareti için 47 numaralı BPE parçası korundu.

182 kanıt adresinin (yerel kayıt) 161’inde üstveri, 20’sinde tekil sıklık anahtarı, birinde SAME_ROOT_PATH_GAP var. Eksik yol 1.15.137/4 “aşağı” için `aşağı+Noun+A3sg+Pnon+Dat`. Bu sözcüğün sıfat, ilgeç, zarf ve yalın ad adayları mevcut. Üç hedefin tamamında üçer yol (yerel kayıt) bulunuyor.

Doğal iç eğitimde (yerel kayıt) “bölüm” kökünün belirtme yolu 44 küçük ve beş büyük baş harfli yazımda işaretli. Aynı kökün yalın üçüncü tekil iyelik yolunda işaret yok. Kökten bağımsız belirtme deseni 3.426, iyelik deseni 9.324 kez işaretli. P17 iki desene de 144’er örnek ekliyor. Ortak sıklıklar her hedef için yeniden toplanmadı.

Önceki 26 adres, yeni üç hedef ve P371 için seçilen üç adres (yerel kayıt) geçmiş seçimlerde kontrol edildi. Tek iç seçim (yerel kayıt) P366’daki 3.232.13/4 kaydında. Yeni seçici hatası sayılmadı. Deney, eğitim ve bağımsız insan doğrulaması yapılmadı.
