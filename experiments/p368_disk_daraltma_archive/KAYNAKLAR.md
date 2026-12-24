# P368 · Kayıt izi ve denetimler

[Sonuç](SONUC.md) · [Desenler](DESENLER.md) · [Makbuz](receipt.json)

## Yedi hedefin kaynağı

[Desen kayıtları](DESENLER.md) yedi hedefi ve 169 bağlam konumunu aktardı. P8 satırları (yerel kayıt) ile P15 TRAIN kayıtlarında (yerel kayıt) ham yazım korundu. Yedi konumda da P8, P12 ve P15 etiketi `bölüm+Noun+A3sg+Pnon+Acc`. P23 inceleme listesiyle bu dilimde ortak adres yok.

| Adres | P8 satırı | P15 satırı | P21 üstveri satırı | Birim | Korunan işaret |
|---|---:|---:|---:|---:|---:|
| 2.1.6120/23 | 204904 | 13314 | 100926 | 46 | 473435 |
| 2.1.6122/0 | 204932 | 13316 | 100941 | 0 | 473511 |
| 2.1.6123/25 | 204968 | 13317 | 100957 | 50 | 473556 |
| 2.1.6125/0 | 205011 | 13319 | 100981 | 0 | 473661 |
| 2.1.6126/14 | 205054 | 13320 | 101004 | 28 | 473759 |
| 2.1.6133/23 | 205170 | 13327 | 101070 | 46 | 474095 |
| 2.1.6136/0 | 205222 | 13330 | 101099 | 0 | 474230 |

Dosya satırları birden, sözcük, birim ve aday dizinleri sıfırdan başlıyor. Eğitim işaretleri (yerel kayıt) yedi ayrı konuma ait. 2.1.6120/23 ile 2.1.6133/23 aynı metni ve bağlam imzasını taşıyor. 2.1.6125/0 ile 2.1.6136/0 arasında bir sözcük farkı var.

## Karşılaştırmalar

Tarama (yerel kayıt) P15 TRAIN’de 27.512 cümle ve 364.498 konumu kapsıyor. Bağlam dosyasında (yerel kayıt) hedefler ve karşılaştırmalarla birlikte 22 belgeden 126 cümle kaydı, 123 farklı metin ve 2.203 konum var. 1.263 adres önceki arşivde bulunuyordu. 940 adres yeni eklendi.

- Türkçe küçük harfe dönüştürülünce “bölümü” olan 53 konumun 10’u 2.1.6120–2.1.6136 aralığında. Hemen solunda “bir” bulunan üç adresi P367 inceledi. Dağılım (yerel kayıt) bu üç adresi ve yedi yeni kararı ayrı gösteriyor.
- “Daralt” ile başlayan 48 yazımın sayımına kesmeli komut adları da giriyor. Bağlar (yerel kayıt) hedef nesne ile onu yöneten sözcüğü her cümle için ayrıca gösteriyor.
- P15 etiketi `Noun+Inf2+A3sg+Pnon+Nom` ile biten ve sağında “işlemi” bulunan 40 konumun dördünde soldaki kaynak etiketi `+Acc` ile bitiyor. Bunlar “Alanları taşıma”, “farkları giderme”, “kimliğini belirleme” ve “bölümü daraltma” örnekleri. Bu filtre yalnızca bitişik sözcükleri buluyor.

## P21 kanıtı

P11 kayıtları (yerel kayıt) ile P21 farklarından 135 yazım (yerel kayıt) okundu. 526 aday yolunun (yerel kayıt) parçaları 345.127 ID’lik sözlükle karşılaştırıldı. 330 adresin (yerel kayıt) 269’unda üstveri, 55’inde tekil sıklık anahtarı, altısında eksik aday kaydı var. Bir “görmemiş” ve iki “silin” için ROOT_GAP, üç “Daralt'ı” için NO_NATIVE_PATH kaydı var. Altı konum da yedi hedefin dışında.

Üç kanonik yol (yerel kayıt) her iki yazımda da var. “bölümü” için 104664 + 223454, 104664 + 224060 ve 104556 + 224038 + 223454 yolları sırasıyla belirtme, üçüncü tekil iyelik ve “bölü + m + ü” okumalarını veriyor. “Bölümü” için kök ID’leri 104663 ve 104555. P15’in büyük baş harfli biçimde sunduğu ek özel ad adayı P21 yol sayısına katılmadı.

Doğal iç eğitimde (yerel kayıt) 44 küçük ve beş büyük baş harfli yazım belirtme anahtarını taşıyor. “Bölüm” kökünün yalın üçüncü tekil iyelik anahtarının sayısı sıfır. Kökten bağımsız belirtme deseni doğal iç eğitimde 3.426, iyelik deseni 9.324 kez geçiyor. P17’de iki desen için de 144’er işaret var. Aynı sayımlar her hedef için yeniden toplanmadı.

Geçmişteki tek seçim (yerel kayıt) P366’daki 3.232.13/4 adresine ait. P368 ve P369 için ayrılan hedefler iç eğitimde. Kararlar (yerel kayıt) ajan taslağıdır. Bağımsız insan doğrulaması, model ölçümü veya etiket değişikliği yapılmadı.
