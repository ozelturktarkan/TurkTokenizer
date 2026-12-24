# P226 · Kampanya etiketleri

P226 A3, P225 cümlesinde beklenen çekiliş/NOUN + CASE_DAT yolunu seçemedi. Bu sözcüğün A2 çıkışı **BPE**.

İki karşı örnekte beklenen tam yolu bulan A3 sayısı P185’te 2/2, P226’da 2/2. Düzeltilen TRAIN hedeflerine uyum 3/3.

| Konum | Beklenen ID | P185 A3 | P226 A3 | P185 → P226 çıkışı | Sonuç |
|---|---|---|---|---|---|
| P225 hedefi · tr-guide:00000709:S033 · çekilişe | [140315, 223482] | çek/VERB + VOICE_PASS + VN_IS + CASE_DAT · [141065, 222991, 223157, 223482] | çek/VERB + VOICE_PASS + VN_IS + CASE_DAT · [141065, 222991, 223157, 223482] | MORPH → BPE | iki kolda da beklenen yol seçilmedi |
| tırmanışına katılan · 3.3.8 · tırmanışına | [63231, 223156, 224054, 223491] | tırman/VERB + VN_IS + POSS_3_SING + CASE_DAT · [63231, 223156, 224054, 223491] | tırman/VERB + VN_IS + POSS_3_SING + CASE_DAT · [63231, 223156, 224054, 223491] | MORPH → MORPH | doğru yol korundu |
| eve çekilişi · bio_1348 · çekilişi | [141065, 222991, 223157, 224055] | çek/VERB + VOICE_PASS + VN_IS + POSS_3_SING · [141065, 222991, 223157, 224055] | çek/VERB + VOICE_PASS + VN_IS + POSS_3_SING · [141065, 222991, 223157, 224055] | BPE → BPE | doğru yol korundu |
| düzeltilen TRAIN · 3.42.22 · çekiliş | [140315] | çek/VERB + VOICE_PASS + VN_IS · [141065, 222991, 223157] | çekiliş/NOUN · [140315] | MORPH → MORPH | doğru yola geçti |
| düzeltilen TRAIN · 3.42.5 · çekilişe | [140315, 223482] | çek/VERB + VOICE_PASS + VN_IS + CASE_DAT · [141065, 222991, 223157, 223482] | çekiliş/NOUN + CASE_DAT · [140315, 223482] | MORPH → MORPH | doğru yola geçti |
| düzeltilen TRAIN · 3.42.6 · çekilişte | [140315, 223506] | çek/VERB + VOICE_PASS + VN_IS + CASE_LOC · [141065, 222991, 223157, 223506] | çekiliş/NOUN + CASE_LOC · [140315, 223506] | MORPH → MORPH | doğru yola geçti |

A2 uyumu 24 CALIB belgesinde öğrenildi. Eşik 17 ayrı belgede belirlendi. Eşik değeri 0.875825.

P225 hedefi daha önce incelendi. Tırmanış örneği mevcut TRAIN içinde; BOUN örneği kaynak TRAIN kontrolüdür. Üç düzeltme tek bir kampanya belgesindedir. Bu tablo hedefli bir tanı ölçümüdür.

Her adayın yerel, bağlam ve toplam puanı, önerilen ID’ler, yayımlanan ID’ler ve A2 kararı koşu klasöründeki `decisions.json` dosyasındadır.
