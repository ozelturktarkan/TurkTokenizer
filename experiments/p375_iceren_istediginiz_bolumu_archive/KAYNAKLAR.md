# P375 · Kaynak izleri ve denetimler

[Sonuç](SONUC.md) · [Desenler](DESENLER.md) · [Makbuz](receipt.json)

## Kaynaktan taslağa

[Desen kayıtları](DESENLER.md) dört cümlede 66 konum aktardı. P8 (yerel kayıt), P12 ve P15 TRAIN (yerel kayıt) dört hedefi de `bölüm+Noun+A3sg+Pnon+Acc` olarak işaretliyor. `bölüm+Noun+A3sg+P3sg+Nom` dört aday listesinde de mevcut.

| Konum | P8 satırı | P15 satırı | P21 üstveri satırı | Birim | İşaret | Taslak tercihi |
|---|---:|---:|---:|---:|---:|---:|
| 2.1.4196/6 | 175964 | 11392 | 84482 | 12 | 387638 | 387639 |
| 2.1.4364/6 | 178364 | 11560 | 85812 | 12 | 394278 | 394279 |
| 2.1.4997/12 | 187866 | 12192 | 91039 | 24 | 421232 | 421232 |
| 2.1.4998/3 | 187886 | 12193 | 91049 | 6 | 421287 | 421287 |

Dosya satırları birden, sözcük, birim ve aday dizinleri sıfırdan başlıyor. Eğitim işaretleri (yerel kayıt) dört farklı bağlam imzasıyla iç eğitimde. Yakın iki tanım ayrı adresler olarak korundu. Her hedefte P21 üç kanonik aday ve üç fiziksel yol içeriyor.

## Kararı destekleyen yollar

| Biçim | Yüzey parçaları | P21 ID dizisi | İşlev |
|---|---|---|---|
| listesinin | liste + si + nin | 26336 + 224066 + 223548 | İyelik ve ilgi |
| alanlarını | alan + lar + ı + nı | 210432 + 222970 + 224054 + 223469 | Çoğul, iyelik ve belirtme |
| içeren | içer + en | 9111 + 223174 | Sıfat-fiil |
| istediğiniz | iste + diğ + iniz | 11716 + 223383 + 224100 | Sıfat-fiil ve ikinci çoğul kişi |
| seçin | seç + ∅ + in | 49981 + 224146 + 223845 | Emir |
| seçerken | seç + er + ken | 49981 + 224233 + 223366 | Geniş zaman ve zarf-fiil |
| bölümünü | bölüm + ü + nü | 104664 + 224060 + 223478 | İyelik ve belirtme |
| bölgeyi | bölge + yi | 104352 + 223460 | Belirtme |

Bağlar (yerel kayıt) her cümledeki öbeklerin sözcük ve karakter aralıklarını içeriyor. Aday kanıtında (yerel kayıt) baştaki “Alanı” için 210431 + 224054 iyelik yolu ve 210431 + 223448 belirtme yolu bulunuyor. Kaynak ilkini işaretlemiş. Bu iki komşu konumu P375 önerilerine eklemedim.

[Karşılaştırmalar](karsilastirma.json) iki ayrı aday eksikliğini gösteriyor. 2.1.4997/24 “Ekle’yi” için P21 eğitim açığı satırı 1734, NO_NATIVE_PATH. 2.1.470/10 “odaklanılan” için satır 9230, ROOT_GAP. İkinci kayıtta kaynak odakla fiiliyle, mevcut iki aday odak adıyla başlıyor. Bu kayıt P376 bağlamında.

## Kapsam ve sayım

- Tarama (yerel kayıt) P15 TRAIN’in 27.512 cümlesini ve 364.498 konumunu kapsıyor. Yakın bağlam (yerel kayıt) 16 cümle, 219 konum. Karşılaştırmalarla birlikte 22 belgeden 134 cümle kaydı, 132 farklı metin ve 2.209 konum var. P374 arşiviyle 1.392 adres ortak. 817 yeni adresle toplam 76.727 oldu.
- [Desen kayıtları](DESENLER.md) grubunun 23 orta sözcüğünden 19’u belirtme, dördü iyelikli yalın işaretli. 2.1 belgesinde “eklemek / koymak istediğiniz” dizisi 15 konumda, iki grup üç konumda örtüşüyor. Yedi “seçerken / SEÇERKEN” altı cümlede geçiyor.
- 67 yazım (yerel kayıt) için 288 yolun (yerel kayıt) yüzey parçaları 345.127 ID’lik sözlükle karşılaştırıldı. P21 farkı olan altı yazım için eski adaylar (yerel kayıt) korundu. 228 kanıt adresi (yerel kayıt) 191 üstveri, 35 tekil sıklık anahtarı ve iki eğitim açığı içeriyor.
- Doğal iç eğitimde (yerel kayıt) bölüm kökünün yalın üçüncü tekil iyelik yolu hiç işaretlenmemiş. Belirtme yolu 44 küçük, beş büyük harfli konumda işaretli. Kökten bağımsız iyelik deseni 9.324, belirtme deseni 3.426 kez geçiyor. P17 her desene 144 örnek ekliyor. Ortak sıklıklar dört kez toplanmadı.
- Geçmiş seçimlerde (yerel kayıt) 39 eski adres, dört hedef ve P376 için ayrılan iki adres (yerel kayıt) kontrol edildi. 45 bölüm konumunda tek iç seçim (yerel kayıt) P366’daki 3.232.13/4. P23 ile ortak 3.149.5/0 “Bu” bağlamda kaldı. 228 kanıt adresiyle P23 örtüşmesi yok.

Ajan taslağıdır. Eğitim, model puanlaması veya bağımsız insan incelemesi yapılmadı.
