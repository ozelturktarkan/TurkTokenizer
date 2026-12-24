# P244 · Sözcükler arasındaki boşluksuz virgül

P243'te BPE'ye düşen altı doğrulanmış tam yolun **6/6** tanesi özgün cümlede kaynakla eşleşen fiziksel ID'lerle yayımlandı.

| Hedef | P243 ID | P244 rota ve ID | A2 puanı | Tam yol açıldı |
|---|---|---|---:|---|
| Ben | [465] | MORPH [77576] | 0,977039 | evet |
| diskolara | [283, 123, 611, 586] | MORPH [188797, 222970, 223480] | 0,951632 | evet |
| Fang'a | [78, 268, 111, 870] | MORPH [131389, 47, 223480] | 0,935788 | evet |
| buzula | [1449, 125, 284] | MORPH [111717, 223480] | 0,908258 | evet |
| hayata | [1865, 311] | MORPH [221700, 223480] | 0,992087 | evet |
| içe | [335, 109] | MORPH [9069, 223482] | 0,988684 | evet |

## Chandrika Kumaratunga

> Chandrika Kumaratunga,göreve gelir gelmez annesi Sirimavo Bandaranaike'yi başbakanlığa atadı.

| Sözcük | P243 rota ve ID | P244 rota ve ID | P244 A2 | Doğru yol açıldı |
|---|---|---|---:|---|
| göreve | BPE [741, 321] | MORPH [218385, 223482] | 0,990386 | evet |
| gelir | MORPH [216933] | MORPH [216957, 224237, 223729] | 0,990459 | evet |

## TÜKETİM

Sınır izni **açık**. A2 puanı 0,848777, eşik 0,876582. P244 çıktısı **BPE [92, 768, 83, 77, 92, 2036]**. Eşik altı ret aynı BPE ID’lerini korudu mu? **Evet.**

## Diğer sekiz TRAIN konumu

| Hedef | Kaynak denetimi | P243 → P244 | P244 ID |
|---|---|---|---|
| Ve | Kaynakta daha dar sözcük türü | BPE → MORPH | [68051] |
| çarpıktır | Önceki aday kaynak yoluyla uyuşmuyor | BPE → BPE | [1252, 120, 368, 400] |
| maliyetin | Referans hizalaması sorunlu | BPE → MORPH | [27722, 223534] |
| kaya | Önceki aday kaynak yoluyla uyuşmuyor | BPE → MORPH | [17243] |
| klavye | Çoklu virgül ve referans uyuşmazlığı | BPE → MORPH | [233953] |
| glomerulusa | Önceki A3 önerisi boş | BPE → BPE | [111, 116, 119, 1015, 125, 356, 305] |
| trona | Önceki A3 önerisi boş | BPE → BPE | [817, 851] |
| yükümlüye | Önceki aday kaynak yoluyla uyuşmuyor | BPE → MORPH | [72520, 223656, 223488] |

Panelde izlenen sözcüklerin dışındaki rota veya ID değişimleri

- BPE → MORPH · 18 konum

İki kol da 16/16 cümleyi özgün yazımıyla geri çözdü. 45 virgülün aralığı ve ID’leri denetlendi. Cümlenin diğer sözcüklerindeki değişimler ve virgül konumları koşunun `decisions.json` dosyasında.

Bu panel daha önce incelenmiş TRAIN kayıtlarından oluşuyor. P185 sabit tabandır.
