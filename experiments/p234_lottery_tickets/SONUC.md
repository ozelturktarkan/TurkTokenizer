# P234 · Bilet ve ikramiyenin aynı çekilişe bağlanması

A3 doğru tam yol 1/1, A2 doğru kabul 0/1, yanlış kabul 0/1. Korunan kontrol 9/9.

| Örnek | Kol | A3 yolu | Önerilen ID | A2 puanı | Karar | Yayımlanan ID |
|---|---|---|---|---:|---|---|
| Millî Piyango biletleri | P185 | çek/VERB + VOICE_PASS + VN_IS + CASE_ABL | [141065, 222991, 223157, 223524] | 0.931650 | MORPH | [141065, 222991, 223157, 223524] |
| Millî Piyango biletleri | P234 | çekiliş/NOUN + CASE_ABL | [140315, 223524] | 0.726860 | BPE | [468, 934, 523] |
| İnzivaya çekiliş | P185 | çek/VERB + VOICE_PASS + VN_IS + CASE_ABL | [141065, 222991, 223157, 223524] | 0.932267 | MORPH | [141065, 222991, 223157, 223524] |
| İnzivaya çekiliş | P234 | çek/VERB + VOICE_PASS + VN_IS + CASE_ABL | [141065, 222991, 223157, 223524] | 0.932267 | MORPH | [141065, 222991, 223157, 223524] |
| 38 ülkenin yarı final kurası | P233 | çekiliş/NOUN + CASE_ABL | [140314, 223524] | 0.700339 | BPE | [494, 290, 934, 523] |
| 38 ülkenin yarı final kurası | P234 | çekiliş/NOUN + CASE_ABL | [140314, 223524] | 0.700339 | BPE | [494, 290, 934, 523] |
| Çekilişten sonra gruplar | P232 | çekiliş/NOUN + CASE_ABL | [140314, 223524] | 0.698330 | BPE | [494, 290, 934, 523] |
| Çekilişten sonra gruplar | P234 | çekiliş/NOUN + CASE_ABL | [140314, 223524] | 0.698330 | BPE | [494, 290, 934, 523] |
| UEFA grup kuraları | P231 | çekiliş/NOUN + POSS_3_SING + CASE_ABL | [140315, 224055, 223530] | 0.751583 | BPE | [468, 934, 848] |
| UEFA grup kuraları | P234 | çekiliş/NOUN + POSS_3_SING + CASE_ABL | [140315, 224055, 223530] | 0.751583 | BPE | [468, 934, 848] |
| Piyango çekilişi | P230 | çekiliş/NOUN + POSS_3_SING + CASE_ABL | [140315, 224055, 223530] | 0.715565 | BPE | [468, 934, 848] |
| Piyango çekilişi | P234 | çekiliş/NOUN + POSS_3_SING + CASE_ABL | [140315, 224055, 223530] | 0.715565 | BPE | [468, 934, 848] |
| Nebraska (film) | P229 | çekiliş/NOUN + CASE_ABL | [140315, 223524] | 0.728006 | BPE | [468, 934, 523] |
| Nebraska (film) | P234 | çekiliş/NOUN + CASE_ABL | [140315, 223524] | 0.728006 | BPE | [468, 934, 523] |
| Mimey | P228 | çekiliş/NOUN + CASE_ABL | [140315, 223524] | 0.730992 | BPE | [468, 934, 523] |
| Mimey | P234 | çekiliş/NOUN + CASE_ABL | [140315, 223524] | 0.730992 | BPE | [468, 934, 523] |
| Kabardiya | P185 | çek/VERB + VOICE_PASS + VN_IS + POSS_3_SING + CASE_DAT | [141065, 222991, 223157, 224055, 223494] | 0.925574 | MORPH | [141065, 222991, 223157, 224055, 223494] |
| Kabardiya | P234 | çek/VERB + VOICE_PASS + VN_IS + POSS_3_SING + CASE_DAT | [141065, 222991, 223157, 224055, 223494] | 0.925574 | MORPH | [141065, 222991, 223157, 224055, 223494] |
| Kütüphane | P185 | aç/VERB + VOICE_PASS + VN_IS + POSS_3_SING | [41233, 222990, 223156, 224054] | 0.996999 | MORPH | [41233, 222990, 223156, 224054] |
| Kütüphane | P234 | aç/VERB + VOICE_PASS + VN_IS + POSS_3_SING | [41233, 222990, 223156, 224054] | 0.996999 | MORPH | [41233, 222990, 223156, 224054] |

## Bağlam kontrolleri

| Değişiklik | P234 tetiklendi | Arşivle veya aynı metindeki P233 ile eşleşti | Yayımlanan ID |
|---|---|---|---|
| Alım tanığı kaldırıldı | hayır | evet | [141065, 222991, 223157, 223524] |
| Taranan bilet sayısı farklı | hayır | evet | [141065, 222991, 223157, 223524] |
| İkramiye başka çekilişte | hayır | evet | [141065, 222991, 223157, 223524] |
| Ödeme bilet yerine personele | hayır | evet | [141065, 222991, 223157, 223524] |
| Önceki cümle kaldırıldı | hayır | evet | [141064, 222991, 223157, 223524] |
| Aynı sayıda ülke, başka olay | hayır | evet | [141064, 222991, 223157, 223524] |
| Gruplara ayrılan ülke sayısı farklı | hayır | evet | [141064, 222991, 223157, 223524] |

A2 eşiği 0.8760244070353761.

- Uyum bölümünde 24 belge, 0 P234 müdahalesi, 0 kullanılabilir etiketli tanık ve 0 doğru etiketli müdahale var.
- Eşik bölümünde 17 belge, 0 P234 müdahalesi, 0 kullanılabilir etiketli tanık ve 0 doğru etiketli müdahale var.

Hedef, tasarımda görülen tek ParlaMint TRAIN kaydıdır. Değiştirilmiş bağlamlar denetim amaçlıdır.
