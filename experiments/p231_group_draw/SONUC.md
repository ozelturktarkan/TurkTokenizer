# P231 · Grup kuraları çekilişinden sonra

Hedefte A3 tam yol eşleşmesi 1/1, A2 doğru kabulü 0/1, yanlış kabul 0/1. Korunan kontrol 5/5.

| Kayıt | Kol | A3 yolu | Önerilen ID | A2 puanı | Karar | Yayımlanan ID | Gerekçe |
|---|---|---|---|---:|---|---|---|
| UEFA grup kuraları | P185 | çek/VERB + VOICE_PASS + VN_IS + POSS_3_SING + CASE_ABL | [141065, 222991, 223157, 224055, 223530] | 0.904892 | MORPH | [141065, 222991, 223157, 224055, 223530] | P181_PAIRED_ACCEPT |
| UEFA grup kuraları | P231 | çekiliş/NOUN + POSS_3_SING + CASE_ABL | [140315, 224055, 223530] | 0.751583 | BPE | [468, 934, 848] | P231_BPE |
| Piyango çekilişi | P230 | çekiliş/NOUN + POSS_3_SING + CASE_ABL | [140315, 224055, 223530] | 0.715565 | BPE | [468, 934, 848] | P230_BPE |
| Piyango çekilişi | P231 | çekiliş/NOUN + POSS_3_SING + CASE_ABL | [140315, 224055, 223530] | 0.715565 | BPE | [468, 934, 848] | P230_BPE |
| Nebraska (film) | P229 | çekiliş/NOUN + CASE_ABL | [140315, 223524] | 0.728006 | BPE | [468, 934, 523] | P229_BPE |
| Nebraska (film) | P231 | çekiliş/NOUN + CASE_ABL | [140315, 223524] | 0.728006 | BPE | [468, 934, 523] | P229_BPE |
| Mimey | P228 | çekiliş/NOUN + CASE_ABL | [140315, 223524] | 0.730992 | BPE | [468, 934, 523] | P228_BPE |
| Mimey | P231 | çekiliş/NOUN + CASE_ABL | [140315, 223524] | 0.730992 | BPE | [468, 934, 523] | P228_BPE |
| Kabardiya | P185 | çek/VERB + VOICE_PASS + VN_IS + POSS_3_SING + CASE_DAT | [141065, 222991, 223157, 224055, 223494] | 0.925574 | MORPH | [141065, 222991, 223157, 224055, 223494] | P181_PAIRED_ACCEPT |
| Kabardiya | P231 | çek/VERB + VOICE_PASS + VN_IS + POSS_3_SING + CASE_DAT | [141065, 222991, 223157, 224055, 223494] | 0.925574 | MORPH | [141065, 222991, 223157, 224055, 223494] | P181_PAIRED_ACCEPT |
| Kütüphane | P185 | aç/VERB + VOICE_PASS + VN_IS + POSS_3_SING | [41233, 222990, 223156, 224054] | 0.996999 | MORPH | [41233, 222990, 223156, 224054] | P181_PAIRED_ACCEPT |
| Kütüphane | P231 | aç/VERB + VOICE_PASS + VN_IS + POSS_3_SING | [41233, 222990, 223156, 224054] | 0.996999 | MORPH | [41233, 222990, 223156, 224054] | P181_PAIRED_ACCEPT |

A2 uyumu 24 belgede, eşik seçimi 17 ayrı belgede yapıldı. P231 eşiği 0.8760244070353761.

- Uyum bölümünde 0 P231 müdahalesi görüldü. Kullanılabilir etiketli tanık 0, referansla eşleşen 0.
- Eşik bölümünde 0 P231 müdahalesi görüldü. Kullanılabilir etiketli tanık 0, referansla eşleşen 0.

En az bir CALIB bölümünde yeni yol için kullanılabilir etiketli tanık bulunmadı.

Hedef, kural tasarımında görülen ve CoNLL17 otomatik etiketiyle karşılaştırılan tek TRAIN cümlesidir.
