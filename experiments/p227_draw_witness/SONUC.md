# P227 · Çekilişte ödül ve kazanan bağı

Beş TRAIN hedefinde A3 tam yolu 5/5 seçti. A2 0/5 beklenen yolu kabul etti. Beklenmeyen kabul 0, BPE 5.
İki kontrolde P185 kararı ve fiziksel çıktı 2/2 korundu.

| Belge | Tanık | A3 önerisi (fiziksel ID) | P185 → P227 | Yayımlanan ID | A2 gerekçesi |
|---|---|---|---|---|---|
| Renault Twizy | sonraki cümlede kazananlara aynı ürünün teslimi | çekiliş/NOUN · [140315] | MORPH → BPE | [468, 934] | P227_BPE |
| HBB | çekilişle alıcıya verilen ödül | çekiliş/NOUN + CASE_INS · [140315, 223978] | MORPH → BPE | [468, 934, 299] | P227_BPE |
| Grand Theft Auto IV | ödül sunan çekiliş yarışması | çekiliş/NOUN · [140315] | MORPH → BPE | [468, 934] | P227_BPE |
| Dominic Purcell | çekilişi kazanan | çekiliş/NOUN + POSS_3_SING + CASE_ACC · [140315, 224055, 223472] | MORPH → BPE | [468, 934, 337] | P227_BPE |
| TBMM | çekilişte açıklanan ikramiye | çekiliş/NOUN + NUMBER_PL + POSS_3_SING + CASE_LOC · [140315, 222967, 224055, 223512] | BPE → BPE | [468, 934, 922] | P227_BPE |
| Kabardiya | yok | çek/VERB + VOICE_PASS + VN_IS + POSS_3_SING + CASE_DAT · [141065, 222991, 223157, 224055, 223494] | MORPH → MORPH | [141065, 222991, 223157, 224055, 223494] | P181_PAIRED_ACCEPT |
| Kütüphane | yok | aç/VERB + VOICE_PASS + VN_IS + POSS_3_SING · [41233, 222990, 223156, 224054] | MORPH → MORPH | [41233, 222990, 223156, 224054] | P181_PAIRED_ACCEPT |

A2 uyumunda 24, eşik seçiminde 17 ayrı CALIB belgesi kullanıldı. Eşik 0.8760244070353761.

CALIB içinde A3 müdahalesi görülen konumlar:
- Uyum: 0 değişim, 0 çözümlü referans, 0 referansla eşleşme.
- Eşik: 0 değişim, 0 çözümlü referans, 0 referansla eşleşme.

En az bir CALIB bölümünde yeni yol için etiketli tanık yok. Bu yolun A2 puanı genel CALIB örneklerinden aktarılmıştır.

Panel geliştirme sırasında görülen TRAIN cümleleridir. Beklenen yollar bağlam incelemesiyle işaretlendi.
Aday puanları, kapı puanları, kaynak konumları ve iki kolun ID dizileri decisions.json dosyasındadır.
