# P233 · Gruplara ayrılan ülkeler ve yarı final kurası

Hedefte A3 tam yol eşleşmesi 1/1, A2 doğru kabulü 0/1, yanlış kabul 0/1. Korunan kontrol 7/7.

| Kayıt | Kol | A3 yolu | Önerilen ID | A2 puanı | Karar | Yayımlanan ID | Gerekçe |
|---|---|---|---|---:|---|---|---|
| 38 ülkenin yarı final kurası | P185 | çek/VERB + VOICE_PASS + VN_IS + CASE_ABL | [141064, 222991, 223157, 223524] | 0.917287 | MORPH | [141064, 222991, 223157, 223524] | P181_PAIRED_ACCEPT |
| 38 ülkenin yarı final kurası | P233 | çekiliş/NOUN + CASE_ABL | [140314, 223524] | 0.700339 | BPE | [494, 290, 934, 523] | P233_BPE |
| Çekilişten sonra gruplar | P232 | çekiliş/NOUN + CASE_ABL | [140314, 223524] | 0.698330 | BPE | [494, 290, 934, 523] | P232_BPE |
| Çekilişten sonra gruplar | P233 | çekiliş/NOUN + CASE_ABL | [140314, 223524] | 0.698330 | BPE | [494, 290, 934, 523] | P232_BPE |
| UEFA grup kuraları | P231 | çekiliş/NOUN + POSS_3_SING + CASE_ABL | [140315, 224055, 223530] | 0.751583 | BPE | [468, 934, 848] | P231_BPE |
| UEFA grup kuraları | P233 | çekiliş/NOUN + POSS_3_SING + CASE_ABL | [140315, 224055, 223530] | 0.751583 | BPE | [468, 934, 848] | P231_BPE |
| Piyango çekilişi | P230 | çekiliş/NOUN + POSS_3_SING + CASE_ABL | [140315, 224055, 223530] | 0.715565 | BPE | [468, 934, 848] | P230_BPE |
| Piyango çekilişi | P233 | çekiliş/NOUN + POSS_3_SING + CASE_ABL | [140315, 224055, 223530] | 0.715565 | BPE | [468, 934, 848] | P230_BPE |
| Nebraska (film) | P229 | çekiliş/NOUN + CASE_ABL | [140315, 223524] | 0.728006 | BPE | [468, 934, 523] | P229_BPE |
| Nebraska (film) | P233 | çekiliş/NOUN + CASE_ABL | [140315, 223524] | 0.728006 | BPE | [468, 934, 523] | P229_BPE |
| Mimey | P228 | çekiliş/NOUN + CASE_ABL | [140315, 223524] | 0.730992 | BPE | [468, 934, 523] | P228_BPE |
| Mimey | P233 | çekiliş/NOUN + CASE_ABL | [140315, 223524] | 0.730992 | BPE | [468, 934, 523] | P228_BPE |
| Kabardiya | P185 | çek/VERB + VOICE_PASS + VN_IS + POSS_3_SING + CASE_DAT | [141065, 222991, 223157, 224055, 223494] | 0.925574 | MORPH | [141065, 222991, 223157, 224055, 223494] | P181_PAIRED_ACCEPT |
| Kabardiya | P233 | çek/VERB + VOICE_PASS + VN_IS + POSS_3_SING + CASE_DAT | [141065, 222991, 223157, 224055, 223494] | 0.925574 | MORPH | [141065, 222991, 223157, 224055, 223494] | P181_PAIRED_ACCEPT |
| Kütüphane | P185 | aç/VERB + VOICE_PASS + VN_IS + POSS_3_SING | [41233, 222990, 223156, 224054] | 0.996999 | MORPH | [41233, 222990, 223156, 224054] | P181_PAIRED_ACCEPT |
| Kütüphane | P233 | aç/VERB + VOICE_PASS + VN_IS + POSS_3_SING | [41233, 222990, 223156, 224054] | 0.996999 | MORPH | [41233, 222990, 223156, 224054] | P181_PAIRED_ACCEPT |

## Önceki cümlenin etkisi

| Bağlam | A3 öneri ID’leri | A2 kararı | Yayımlanan ID | P232 ile aynı |
|---|---|---|---|---|
| Önceki cümle kaldırıldı | [141064, 222991, 223157, 223524] | MORPH | [141064, 222991, 223157, 223524] | evet |
| Aynı sayıda ülke, başka olay | [141064, 222991, 223157, 223524] | MORPH | [141064, 222991, 223157, 223524] | evet |
| Gruplara ayrılan ülke sayısı farklı | [141064, 222991, 223157, 223524] | MORPH | [141064, 222991, 223157, 223524] | evet |

A2 uyumu 24 belgede, eşik seçimi 17 ayrı belgede yapıldı. P233 eşiği 0.8760244070353761.

- Uyum bölümünde 15987 konumun 15429 tanesinde önceki cümle bulundu. 0 P233 müdahalesi görüldü. Kullanılabilir etiketli tanık 0, referansla eşleşen 0.
- Eşik bölümünde 11349 konumun 10929 tanesinde önceki cümle bulundu. 0 P233 müdahalesi görüldü. Kullanılabilir etiketli tanık 0, referansla eşleşen 0.

En az bir CALIB bölümünde yeni yol için kullanılabilir etiketli tanık bulunmadı.

Hedef, kural tasarımında görülen ve CoNLL17 otomatik etiketiyle karşılaştırılan tek TRAIN cümlesidir.
