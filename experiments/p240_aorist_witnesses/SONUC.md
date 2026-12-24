# P240 · Yer yemez ve döner dönmez

İki hedefte A3 doğru tam yolu 2/2 kez seçti. Yeni A2 beklenen ID’leri 1/2 kez yayımladı. “Ortaya çıkar çıkmaz”daki P185 ve P239 kabulü aynı ID’lerle korundu.

P239’un altı konumdaki dört doğru kabulünün 4/4’ü korundu. A2 eşiği P239’da 0,87965, P240’ta 0,87658. A2 ağırlıkları 24 CALIB belgesinde öğrenildi. Eşik ayrı 17 belgede seçildi.

| TRAIN bağlamı | Beklenen ID’ler | P239 A2 puanı ve çıkışı | P240 A3 önerisi | P240 A2 puanı | P240 çıkışı ve yayımlanan ID’ler |
|---|---|---|---|---:|---|
| yer yemez · 1.3.306 | [71071, 224247, 223729] | 0,62701 · BPE [425] | ye/VERB + TAM_AOR + AGR_3_SING [71071, 224247, 223729] | 0,66332 | BPE [425] |
| arkasını döner dönmez · 1.15.538 | [194779, 224233, 223729] | 0,80008 · BPE [688, 270] | dön/VERB + TAM_AOR + AGR_3_SING [194779, 224233, 223729] | 0,93483 | MORPH [194779, 224233, 223729] |
| ortaya çıkar çıkmaz · 1.3.255 | [146225, 224230, 223729] | 0,94026 · MORPH [146225, 224230, 223729] | çık/VERB + TAM_AOR + AGR_3_SING [146225, 224230, 223729] | 0,93696 | MORPH [146225, 224230, 223729] |
| oradan çıkar çıkmaz · 1.11.200 | [146225, 224230, 223729] | 0,91780 · MORPH [146225, 224230, 223729] | çık/VERB + TAM_AOR + AGR_3_SING [146225, 224230, 223729] | 0,91374 | MORPH [146225, 224230, 223729] |
| dışarı çıkar çıkmaz · 1.15.627 | [146225, 224230, 223729] | 0,91987 · MORPH [146225, 224230, 223729] | çık/VERB + TAM_AOR + AGR_3_SING [146225, 224230, 223729] | 0,91538 | MORPH [146225, 224230, 223729] |
| Gelir gelmez · 3.102.74 | [216956, 224237, 223729] | 0,94917 · MORPH [216956, 224237, 223729] | gel/VERB + TAM_AOR + AGR_3_SING [216956, 224237, 223729] | 0,94715 | MORPH [216956, 224237, 223729] |

## A2’nin kullandığı TRAIN sıklıkları

| Yazım | P239 fiil yolu / tüm yazımlar | P240 fiil yolu / tüm yazımlar |
|---|---:|---:|
| yer | 1/229 | 4/229 |
| döner | 1/9 | 3/11 |

İki hedef P239’un beş eğitim düzeltmesi arasındadır. Üç ek yer etiketi ve iki dış döner tanığı P240’ta birlikte kullanıldı. Bu panel ek tanıkların birlikte etkisini mevcut TRAIN cümlelerinde ölçer. Koşu klasöründe etiketler `label-edits.json`, dış tanıklar `witnesses.json`, sıralamalar ve kapı gerekçeleri `decisions.json` dosyasındadır.
