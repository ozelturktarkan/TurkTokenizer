# P382 · Kaynak izleri ve doğrulama

[Sonuç](SONUC.md) · Bağlar (yerel kayıt) · Eğitim izleri (yerel kayıt) · [Makbuz](receipt.json)

[Desen kayıtları](DESENLER.md) tek cümle ve 20 konum aktardı. P8 (yerel kayıt), P12 ve P15 TRAIN (yerel kayıt) her iki hedefte de `bölüm+Noun+A3sg+P3sg+Acc` işaretli.

| Konum | P8 satırı | P15 satırı | Başlangıç | P21 üstveri satırı | Birim | P2sg + Acc | P3sg + Acc işaretli |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3.350.10/7 | 518366 | 26976 | 45 | 205766 | 14 | 926130 | 926131 |
| 3.350.10/15 | 518374 | 26976 | 99 | 205773 | 30 | 926164 | 926165 |

Satırlar birden, sözcük, karakter, birim ve aday dizinleri sıfırdan başlıyor. Karakter başlangıçları boşluklarla birleştirilmiş P15 cümlesine ait. Bağlam imzası aynı. İki eğitim birimi ve iki karakter aralığı birbirinden farklı.

İki adayın (yerel kayıt) parçaları üçüncü tekilde bölüm + ü + nü (104664 + 224060 + 223478), ikinci tekilde bölüm + ün + ü (104664 + 224050 + 223454). “De” ayrı sözcük, 3.350.10/16 adresinde 166193 kimlikli bağlaç. Eşleştirme tablosunda (yerel kayıt) ilk yargıda buna karşılık gelen öge boş.

## Komşu okumaları

| Konum | Sözcük | P8 satırı | P21 işareti veya açık satırı | Bağlamda olası yol |
|---|---|---:|---|---|
| 3.350.10/9 | satmakta | 518368 | İşaret 926134 | Şimdiki zaman adayı 926135 |
| 3.350.10/18 | yapmaktadırlar | 518377 | Açık satırı 10396 | yap + makta + dır + lar |
| 3.350.11/11 | etmekte | 518392 | İşaret 926218 | Şimdiki zaman adayı 926219 |
| 3.350.11/16 | sağlamaktadırlar | 518397 | Açık satırı 9565 | sağla + makta + dır + lar |

“Satmakta” ve “etmekte” için işaretli yol `INF_MAK + CASE_LOC`. Yüklem okuması için `TAM_PROG2 + AGR_3_SING` adayı var. İki çoğul biçimde P15 kaynak anahtarının sonu `Prog2 + A3pl + Cop`. P21’de aynı kökteki uygun fiziksel yol `TAM_PROG2 + COP_GENERAL + AGR_3_PLUR`. Etiket sırası ile yüzey sırasını ayrı tuttum. Kaynak anahtarıyla bire bir eşleşme olmadığı için bu iki komşuda `SAME_ROOT_PATH_GAP` kaydı bulunuyor. Komşu kayıtları (yerel kayıt) hedef dışı. Düzeltme uygulanmadı.

## Sayım

- Tarama (yerel kayıt) 27.512 P15 TRAIN cümlesindeki 364.498 konumu kapsıyor. Yakın bağlam (yerel kayıt) iki hedef için ortak beş cümle ve 71 konum. Tüm karşılaştırmalar (yerel kayıt) 12 belge, 29 cümle, 583 konum.
- 58 konumun 53’ünde P21 üstverisi, üçünde doğal sıklıkla eşleşen tek aday, ikisinde ek sırası farkı var. 21 yazımda 133 aday yolu arşivlendi. “Yalnızca” için P11 kaydı (yerel kayıt) da saklandı.
- Doğal iç eğitimde (yerel kayıt) “bölümünü” için 23 üçüncü ve bir ikinci tekil iyelik işaretli. Üçüncü tekil iyelik ve belirtme genel deseni 3.339, ikinci tekil ve belirtme 39 kez işaretli. Ortak sayımlar ikiyle çarpılmadı.
- Eski iç seçimler (yerel kayıt) 3.146.18/11 ve 3.158.18/14 adreslerinde. P382 hedeflerinin ikisi de iç eğitimde. Önceki P380 (yerel kayıt) ve P381 (yerel kayıt) kararları yeniden sayılmadı.
- [Desen kayıtları](DESENLER.md) 48 yeni adres ve 10 kart eklendi. 78.132 adres ve 989 kart var. P383 için ayrılan üç kayıt (yerel kayıt) 65 bağlam konumuyla saklandı.
