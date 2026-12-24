# P223 · Üç belge tanığıyla soyadı kabulü

A2 eşiği **0,88184**. Kullanılabilir dış belge tanığı **27/27**. Pilot ölçütü **geçti**.

| Dış belge | İlk A2 eşiğini geçen | Kişi bağıyla doğru kök ID’si | Tabanlıoğlu Mimarlık, kişi koşulsuz | Tabanlıoğlu Mimarlık, kişi koşullu | Aynı BPE ID’lerinde kalan yer/kurum |
|---:|---:|---:|---|---|---:|
| 1 | 0/9 | 0/9 | BPE | Aynı BPE | 33/33 |
| 2 | 0/9 | 0/9 | BPE | Aynı BPE | 33/33 |
| 3 | 9/9 | 9/9 | MORPH | Aynı BPE | 33/33 |

| Hedef | TRAIN cümlesi | 1 belge | 2 belge | 3 belge | Beklenen kök ID’si | Son çıktı |
|---|---|---:|---:|---:|---:|---|
| Serdaroğlu | 3.120.10 | 0,76557 | 0,85876 | 0,89697 | 176172 | MORPH [176172] |
| Çakmakoğlu | 3.122.5 | 0,76557 | 0,85876 | 0,89697 | 122545 | MORPH [122545] |
| Canalioğlu | 3.166.35 | 0,76557 | 0,85876 | 0,89697 | 118004 | MORPH [118004] |
| Kadıoğlu | 3.166.81 | 0,76557 | 0,85876 | 0,89697 | 145966 | MORPH [145966] |
| Behramoğlu | 3.189.19 | 0,76557 | 0,85876 | 0,89697 | 112778 | MORPH [112778] |
| Çavuşoğlu | 3.24.18 | 0,76557 | 0,85876 | 0,89697 | 122806 | MORPH [122806] |
| Tabanlıoğlu | 3.24.50 | 0,76557 | 0,85876 | 0,89697 | 181929 | MORPH [181929] |
| Babaoğlu | 3.357.6 | 0,76557 | 0,85876 | 0,89697 | 110459 | MORPH [110459] |
| Eroğlu | 3.39.10 | 0,76557 | 0,85876 | 0,89697 | 129760 | MORPH [129760] |

**Tabanlıoğlu Mimarlık** için yerel bağlam gerekçesi «yerel kişi tanığı yok». Üç belgeli ilk A2 puanı 0,89697. Kişi koşulu olmadan MORPH [181929], koşulla BPE [1238, 728, 294, 865]. P185’in çıktısı BPE [1238, 728, 294, 865].

Diğer 33 yer/kurum kontrolünün 0 tanesinde bu dokuz soyadından biri geçiyor. Bunların tek tek kararları decisions.jsonl dosyasında. Tanıkların kaynak cümleleri, belge kimlikleri ve fiziksel yolları witnesses.json dosyasında.

Bu, önceden incelenmiş TRAIN kayıtlarında yeniden üretim ölçümüdür. Vikipedi’de belge ayrımı arşiv kimliğine dayanır. Bazı arşiv başlıkları cümlenin konusuyla uyuşmaz.
