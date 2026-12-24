# P378 · Kaynak izleri ve denetimler

[Sonuç](SONUC.md) · [Desenler](DESENLER.md) · [Makbuz](receipt.json)

## Hedefler

[Desen kayıtları](DESENLER.md) iki belgedeki iki cümle ve 108 konum aktardı. P8 (yerel kayıt), P12 ve P15 TRAIN (yerel kayıt) her iki konumu `bölüm+Noun+A3sg+Pnon+Acc` olarak işaretliyor. `bölüm+Noun+A3sg+P3sg+Nom` iki kaynak aday listesinde de mevcut.

| Konum | P8 satırı | P15 satırı | P21 üstveri satırı | Birim | İşaret | Taslak tercihi |
|---|---:|---:|---:|---:|---:|---:|
| 3.95.5/24 | 297753 | 17694 | 132997 | 48 | 615248 | 615249 |
| 3.97.36/15 | 300729 | 17785 | 134044 | 30 | 619754 | 619755 |

Dosya satırları birden, sözcük, birim ve aday dizinleri sıfırdan başlıyor. İki işaret (yerel kayıt) iç eğitimde. P21’de her iki adreste de üç anahtar ve üç ID dizisi var. 104664 + 223454 belirtme, 104664 + 224060 üçüncü tekil iyelik, 104556 + 224038 + 223454 “bölü + m + ü” okuması.

## Öbek sınırları

Bağlantı kayıtlarında (yerel kayıt) iki metnin sözcük ve karakter aralıkları saklandı.

- 3.95.5 içinde 6, 10, 14 ve 19. dizinlerde 1–4 sırası var. 21–24 aralığı “Planlama ve görev bölümü”. 25–26 yeni başlık, 27 iki nokta. 28 ve 35. dizinlerde sıra 1 ve 2 ile yeniden başlıyor.
- 3.97.36 içinde 1–3 aralığı kaynakta ayrı yazılmış soyadı, kesme ve “in”. Sözcük sınırları korunarak hazırlayan kişiye ait ilgi bağı kaydedildi. 11. dizin “notunun”, 12–14 başlık, 15 “bölümü”. 19–20 iki nokta ve sonraki alıntının açılış tırnağı.

| Yazım | P21 parçaları | ID | Kaynak yolu |
|---|---|---|---|
| Planlama | Planla + ma | 43920 + 223150 | İsim-fiil |
| görev | görev | 218385 | Yalın ad |
| notu | not + u | 37856 + 224058 | Üçüncü tekil iyelik |
| notunun | not + u + nun | 37856 + 224058 + 223551 | Üçüncü tekil iyelik ve ilgi |
| sonuç | sonuç | 53637 | Yalın ad |

## Komşu okumaları

Aday kanıtında (yerel kayıt) aşağıdaki karşılaştırmalar iki “bölümü” hedefinden ayrı tutuldu.

| Konum | Yazım | Kaynak | Bağlam okuması | İşaret | Alternatif dizin |
|---|---|---|---|---:|---:|
| 2.1.3391/8 | toplama | toplam + yönelme | topla + isim-fiil | 351065 | 351064 |
| 3.95.5/9 | toplama | toplam + yönelme | topla + isim-fiil | 615201 | 615200 |
| 3.95.5/32 | eylemi | Üçüncü tekil iyelik | Belirtme | 615259 | 615258 |
| 3.97.36/8 | sayfalık | Adla biten yol | Sıfatla biten yol | 619745 | 619743 |

3.97.36/18 “şöyle” için P8 satırı 300732, P21 eğitim açığı satırı 11523. Kaynakta `şöyle+Adj`, P21’de 57705 kimlikli zarf var. Dört komşu okuması ve bu kök türü farkı eğitim etiketlerine aktarılmadı.

## Kapsam ve sayım

- Tarama (yerel kayıt) P15 TRAIN’de 27.512 cümle ve 364.498 konumu kapsıyor. Yakın bağlamda (yerel kayıt) on cümle ve 282 konum var. Karşılaştırmalarla birlikte 20 belgeden 64 cümle kaydı, 62 farklı metin ve 1.302 konum korundu. P377 ile 1.125 adres ortak. 177 yeni adresle toplam 77.353 oldu.
- [Karşılaştırmalarda](karsilastirma.json) iki “bilgi toplama”, iki “bilgi notu / notunun” ve üç “notunun” var. Bu gruplar örtüşüyor. “Journal notunun üst kısmında” ve “Journal notunun alt kısmındaki” iki ayrı konum. Bölümü öncesinde çift tırnak içinde tek sözcük bulunan tek adres 3.97.36/15.
- 42 yazımın (yerel kayıt) 171 yol kaydı (yerel kayıt) 345.127 ID’lik sözlükle karşılaştırıldı. P21 farkı bulunan üç yazım için önceki adaylar (yerel kayıt) saklandı. 97 kanıt adresinde (yerel kayıt) 92 üstveri, dört tekil sıklık anahtarı ve bir ROOT_POS_GAP var.
- İç eğitimde (yerel kayıt) bölüm kökünün belirtme yolu 44 küçük ve beş büyük baş harfli yazımda işaretli. Yalın üçüncü tekil iyelik yolu aynı kökte hiç işaretlenmemiş. Kökten bağımsız belirtme deseni 3.426, iyelik deseni 9.324 kez geçiyor. P17 her desene 144 örnek ekliyor.
- Geçmiş seçimler (yerel kayıt) 47 eski adres, iki hedef ve kalan dört adres için kontrol edildi. Dört kayıtlı iç seçim (yerel kayıt) P366’daki 3.232.13/4 ile P379 için ayrılan 3.11.16/5, 3.131.11/5 ve 3.149.21/4 adreslerinde. P378’in iki hedefi için kayıtlı iç seçim yok. P23 ile ortak adres yok.

Ajan taslağıdır. Yeni eğitim, puanlama veya bağımsız insan incelemesi yapılmadı.
