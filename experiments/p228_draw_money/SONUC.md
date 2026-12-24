# P228 · Çekilişten para kazanmak

Mimey için A3 tam yol eşleşmesi 1/1, A2 doğru kabulü 0/1. Yanlış kabul 0/1. P185 ile aynı kalan kontrol 2/2.

| Belge | Kol | A3 kök ve ek yolu | Önerilen ID | A2 puanı | Çıktı | Yayımlanan ID | Gerekçe |
|---|---|---|---|---:|---|---|---|
| Mimey | P185 | çek/VERB + VOICE_PASS + VN_IS + CASE_ABL | [141065, 222991, 223157, 223524] | 0.951091 | MORPH | [141065, 222991, 223157, 223524] | P181_PAIRED_ACCEPT |
| Mimey | P228 | çekiliş/NOUN + CASE_ABL | [140315, 223524] | 0.730992 | BPE | [468, 934, 523] | P228_BPE |
| Kabardiya | P185 | çek/VERB + VOICE_PASS + VN_IS + POSS_3_SING + CASE_DAT | [141065, 222991, 223157, 224055, 223494] | 0.925574 | MORPH | [141065, 222991, 223157, 224055, 223494] | P181_PAIRED_ACCEPT |
| Kabardiya | P228 | çek/VERB + VOICE_PASS + VN_IS + POSS_3_SING + CASE_DAT | [141065, 222991, 223157, 224055, 223494] | 0.925574 | MORPH | [141065, 222991, 223157, 224055, 223494] | P181_PAIRED_ACCEPT |
| Kütüphane | P185 | aç/VERB + VOICE_PASS + VN_IS + POSS_3_SING | [41233, 222990, 223156, 224054] | 0.996999 | MORPH | [41233, 222990, 223156, 224054] | P181_PAIRED_ACCEPT |
| Kütüphane | P228 | aç/VERB + VOICE_PASS + VN_IS + POSS_3_SING | [41233, 222990, 223156, 224054] | 0.996999 | MORPH | [41233, 222990, 223156, 224054] | P181_PAIRED_ACCEPT |

A2 uyumunda 24, eşik seçiminde 17 ayrı CALIB belgesi kullanıldı. P228 eşiği 0.8760244070353761.

- Uyum bölümünde 0 öneri değişti. Bunların 0 tanesi etiketli ve kalibrasyona uygundu, 0 yol referansla eşleşti.
- Eşik bölümünde 0 öneri değişti. Bunların 0 tanesi etiketli ve kalibrasyona uygundu, 0 yol referansla eşleşti.

En az bir CALIB bölümünde bu müdahale için kullanılabilir etiketli örnek bulunmadı. Oradaki sonuç yeni yolun güvenilirliğini tek başına ölçmez.

Mimey kural tasarımında görülen, beklenen yolu cümle bağlamından incelenmiş tek TRAIN örneğidir. Kök ve ek ID’leri, aday puanları ve iki kontrolün kabul kararları decisions.json dosyasında yer alır.
