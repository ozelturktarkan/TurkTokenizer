# P376 · Kaynak izleri ve denetimler

[Sonuç](SONUC.md) · [Desenler](DESENLER.md) · [Makbuz](receipt.json)

## Hedefler

[Desen kayıtları](DESENLER.md) iki belgeden iki cümle ve 55 konum aktardı. P8 (yerel kayıt), P12 ve P15 TRAIN (yerel kayıt) iki hedefte de `bölüm+Noun+A3sg+Pnon+Acc` işaretliyor. Her birinde üç P21 anahtarı ve üç fiziksel yol var. 104664 + 223454 belirtme, 104664 + 224060 iyelik, 104556 + 224038 + 223454 “bölü + m + ü” okuması. İki cümlede de birinci tekil iyeliğe bağlanacak öge bulunmadı.

| Konum | P8 satırı | P15 satırı | P21 üstveri satırı | Birim | İşaret | Taslak tercihi |
|---|---:|---:|---:|---:|---:|---:|
| 2.1.470/11 | 119442 | 7667 | 52637 | 22 | 222229 | 222229 |
| 3.316.34/11 | 492132 | 25945 | 195531 | 23 | 881457 | 881457 |

Dosya satırları birden, sözcük, birim ve aday dizinleri sıfırdan başlıyor. İki eğitim işareti (yerel kayıt) de iç eğitimde. Yeni etiket önerisi yok.

## Odaklanılan ve bulacağınız

[Desen kayıtları](DESENLER.md) için P21 eğitim açığı satırları 4128–4131 ve 9230. Küçük harfli 2.1.470/10 için iki anahtar tek fiziksel yola karşılık geliyor. Dört büyük harfli biçimde ad ve özel ad kökleriyle dört anahtar, iki fiziksel yol var. P15’in `odakla+Verb^DB+Verb+Pass+Pos^DB+Adj+PresPart` çözümü beşinde de eksik. 2.1 belgesinde üç “odaklanmak”, iki “Odaklanmayı” ve bir “odaklanmanın” için odakla yolu var.

[Desen kayıtları](DESENLER.md) için P8 satırı 492131, P21 üstveri satırı 195530. Dokuz yol kaydından sekiz farklı anahtar ve üç farklı fiziksel dizi çıkıyor. Aşağıdaki üç aday aynı `bul + acağ + ınız` dizisini kullanıyor.

| Dizin | Kök sonrası işlemler | Son tür | Yorum |
|---|---|---|---|
| 881448 | PART_FUT + POSS_2_PLUR | ADJ | Bölümü niteleyen bağlam okuması |
| 881451 | PART_FUT + ZERO_NOUN + POSS_2_PLUR | NOUN | Sıfır türetim içeren diğer aday |
| 881454 | PART_FUT + POSS_2_PLUR | NOUN | Kaynak işareti |

Komşu kanıtları (yerel kayıt) içinde “alanın” için 222219 işaretli, 222221 bağlama uygun. “Ürünleri” için 881446 işaretli, 881444 bağlama uygun. Bu okumalar hedef önerisi sayılmadı. “Uzaklığında” için ayrıca ROOT_GAP, “klasik” ve “herkes” için ROOT_POS_GAP kaydedildi.

## Kaynak noktalaması ve P21 karşılığı

Noktalama kaydı (yerel kayıt) 3.316.34 içindeki a., b., c., bilirsiniz. ve alırsınız. biçimlerini koruyor. Noktalı biçimlerin P11 önbelleğinde tam yol yok. P21 üstverisinde iki fiil, özgün sözcük numaralarıyla `PROJECTED_WORD` olarak eşleştirilmiş.

| Konum | P15 | P21 üstveri satırı | P21 karşılığı | İşaretli ID dizisi |
|---|---|---:|---|---|
| 3.316.34/13 | bilirsiniz. | 195542 | bilirsiniz | 91197 + 224237 + 223792 |
| 3.316.34/20 | alırsınız. | 195543 | alırsınız | 216243 + 224236 + 223789 |

Bu fiillerin noktalı yazımlarını yeni aday eksikliği saymadım. Kaynak cümleler ve konumlar bağlantı kayıtlarında (yerel kayıt) değişmeden tutuldu.

## Kapsam ve sayım

- Tarama (yerel kayıt) P15 TRAIN’in 27.512 cümlesini ve 364.498 konumunu kapsıyor. Yakın bağlamda (yerel kayıt) on cümle, 165 konum var. Karşılaştırmalarla birlikte 21 belgeden 72 cümle kaydı, 69 farklı metin ve 1.376 konum saklandı. P375 ile 1.157 ortak adres var. 219 yeni adresle toplam 76.946 oldu.
- 56 yazımda (yerel kayıt) 229 yolun (yerel kayıt) yüzeyleri 345.127 ID’lik sözlükle karşılaştırıldı. P21 farkı olan beş yazımın eski adayları (yerel kayıt) saklandı. 124 kanıt adresi (yerel kayıt) 108 üstveri, sekiz tekil sıklık anahtarı ve sekiz eğitim açığı içeriyor. Noktalama kayıtları ayrı tutuldu.
- Doğal iç eğitimde (yerel kayıt) bölüm kökü için belirtme anahtarı 44 küçük, beş büyük harfli konumda işaretli. Bu kökün yalın üçüncü tekil iyelik yolu hiç işaretlenmemiş. Kökten bağımsız belirtme deseni 3.426, iyelik deseni 9.324 kez geçiyor. P17 her desene 144 örnek ekliyor.
- Geçmiş seçimlerde (yerel kayıt) 43 eski adres, iki hedef ve P377 için ayrılan iki adres (yerel kayıt) kontrol edildi. 47 bölüm konumunda tek iç seçim (yerel kayıt) P366’daki 3.232.13/4. P23 ile örtüşen adres yok.

Ajan taslağıdır. Yeni eğitim, puanlama veya bağımsız insan incelemesi yapılmadı.
