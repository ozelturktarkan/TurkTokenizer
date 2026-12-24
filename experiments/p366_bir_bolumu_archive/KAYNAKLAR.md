# P366 · Kaynak ve doğrulama

[Sonuç](SONUC.md) · [Desenler](DESENLER.md) · [Makbuz](receipt.json)

## P365’ten gelen hedefler

[Desen kayıtları](DESENLER.md) sekiz cümledeki 149 konumu aktardı. Her hedefin iki solunda P15 ilgi durumu, bir solunda “bir” belirleyicisi bulunuyor. Önceki aşamada bu sekiz “bölümü” için etiket kararı verilmedi. Cümle ve öbek incelemesi (yerel kayıt) ile bağlantılar (yerel kayıt) ayrı saklandı.

| Konum | P8 satırı | P15 satırı | P21 üstveri satırı | Birim | İşaretli dizin | Öneri |
|---|---:|---:|---:|---:|---:|---:|
| 2.1.1855/14 | 139847 | 9052 | 64043 | 28 | 281665 | 281666 |
| 2.1.2004/3 | 142197 | 9201 | 65420 | 6 | 288875 | 288876 |
| 2.1.3026/7 | 157411 | 10222 | 74069 | 14 | 334285 | 334286 |
| 2.1.4139/10 | 174911 | 11335 | 83897 | 20 | 384221 | 384222 |
| 3.171.29/2 | 379338 | 20815 | 156659 | 4 | 716538 | 716539 |
| 3.232.13/4 | 430294 | 23319 | 175032 | 8 | 793140 | 793141 |
| 3.352.2/2 | 519403 | 27003 | 206007 | 4 | 927177 | 927178 |
| 3.352.6/4 | 519481 | 27007 | 206053 | 8 | 927385 | 927386 |

Satırlar birden, sözcük ve aday dizinleri sıfırdan başlıyor. P8 (yerel kayıt) ve P15 (yerel kayıt) ham sözcükleri ve adayları eşleştirildi. Sekizinde de P8, P12 ve P15 kaynak etiketi `bölüm+Noun+A3sg+Pnon+Acc`. Önerilen `bölüm+Noun+A3sg+P3sg+Nom` sekiz aday kümesinde de mevcut. P23 inceleme listesi ile bu dilimde ortak adres yok.

## Kapsam

Tarama (yerel kayıt) P15 TRAIN’de 27.512 cümle ve 364.498 konum üzerinden yapıldı. Bağlamlar (yerel kayıt) her hedefin aynı belgedeki en çok iki önceki ve iki sonraki kaydıyla karşılaştırma öbeklerini kapsıyor. Toplam 117 cümle, 115 ayrı metin, 38 belge ve 2.215 adres var. Bunların 1.368’i P365 arşivinde de vardı.

- Dağılımda (yerel kayıt) 53 “bölümü” konumu, 52 cümle ve 50 ayrı metin var. Büyük ve küçük harfli biçimler birlikte tarandı. 16 konumda hemen önce “bir” var. Sekiz hedefte onun da hemen önünde ilgi durumu bulunuyor.
- [Karşılaştırma](karsilastirma.json) için 12 “bir kısmı” ve 12 “bir bölümünü” konumu alındı. İkinci küme 11 cümlede. “Bölümünü” yazımının tamamında 26 konum var. Kaynak bunların 25’inde P3sg+Acc, birinde P2sg+Acc seçmiş. P2sg kaydı “bir bölümünü” kümesinde yer almıyor.
- P11 geçmiş kayıtları (yerel kayıt) ve P21 aday farklarından 122 yazım (yerel kayıt) okundu. 345.127 ID’lik sözlükte 579 yol (yerel kayıt) ham yazıma geri bağlandı. 247 adresin (yerel kayıt) 217’sinde üstveri, 27’sinde tekil sıklık anahtarı ve üçünde eksik aday kaydı var.
- “Bankacıların” ve “bankacıların” için ROOT_GAP, “sonrasında” için ROOT_POS_GAP kayıtlı. Bunlar komşu sözcüklere ait. Sekiz “bölümü” konumunda da üç aday erişilebilir.

## İç eğitim ve kayıtlı seçim

Doğal iç eğitimde (yerel kayıt) “bölümü” 44, “Bölümü” 5 kez aynı kanonik belirtme anahtarıyla işaretli. Tam anahtar sayısı 49. P17 bu anahtara ek işaret vermiyor. Ad köklerindeki genel belirtme deseni doğal ve P17 kaynaklarında sırasıyla 3.426 ve 144 kez, üçüncü tekil iyelik deseni 9.324 ve 144 kez görülüyor. “Bölüm” köküyle yalnız iyelik içeren anahtar iki kaynakta da sıfır. Ardından durum eki gelen yollar ayrı. Aynı yazımın sekiz konumundaki ortak sayımlar toplanmadı.

P21 ve P259’un aynı seçimi (yerel kayıt) yalnızca 3.232.13/4 için mevcut. Yazım görülmüş, tam kaynak yolu desteklenmiş ve seçilmiş. Bu kayıt öneriyle ayrışıyor. Diğer yedi işaret (yerel kayıt) iç eğitime ait. Yeni seçici hatası veya bağımsız başarı ölçümü yok. Kaynak ve taslak ayrı korundu.
