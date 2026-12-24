# P247 · Geri vokal yapmak

On hedefte doğrulanan isim–fiil bağı **10/10**, A3’ün seçtiği doğru tam yol **10/10**, A2’nin yayımladığı **217299** sayısı **10/10**.
Hem doğru bağ hem fiziksel kabul aynı konumda **10/10**.

A2 eşiği 0,876515. Aynı eşikte dış tanık katkısı çıkarıldığında doğru yol 0/10 konumda açılıyor.

### Hedefler

| TRAIN belgesi | Sağdaki eylem | Bağ | A3 adayı | Yeni yolda tanıksız A2 | Son A2 puanı | Yayımlanan ID |
|---|---|---|---|---:|---:|---|
| Amy Lee | yapsa | attached | [217299] | 0,064896 | 0,986365 | MORPH [217299] |
| Enya | yaptı | attached | [217299] | 0,070891 | 0,987583 | MORPH [217299] |
| Christopher Wolstenholme | yapmaktadır | attached | [217299] | 0,057825 | 0,984610 | MORPH [217299] |
| Deniz Seki | yapmış | attached | [217299] | 0,039934 | 0,977457 | MORPH [217299] |
| Jeordie White | yaptı | attached | [217299] | 0,075383 | 0,988370 | MORPH [217299] |
| Rain Phoenix | yaptı | attached | [217299] | 0,070154 | 0,987444 | MORPH [217299] |
| Harvest | yapmıştır | attached | [217299] | 0,063262 | 0,985994 | MORPH [217299] |
| Creeping Death | yapmaya | attached | [217299] | 0,065362 | 0,986468 | MORPH [217299] |
| B2K | yaparken | attached | [217299] | 0,053201 | 0,983214 | MORPH [217299] |
| Fettah Can | yapması | attached | [217299] | 0,067755 | 0,986973 | MORPH [217299] |

### Kontroller

| Kontrol | Aynı karar ve cümle ID’leri | Kural tetiklendi |
|---|---:|---:|
| P246’nın üç kazanımı | 3/3 | 0 |
| Zarflar ve gerisin geri | 15/15 | 0 |
| Vokal için yalın isim yolu görülmeyen altı konum | 6/6 | 0 |
| Ayrık, sıralı veya başka nesneli yapılar | 4/4 | 0 |
| Önceki diğer isim bağları | 6/6 | 0 |
| Geri kalanın, BPE | 1/1 | 0 |

İşaretli konumların dışında değişen fiziksel karar sayısı 0.

### Kanıtın kapsamı

On hedef daha önce incelenmiş TRAIN örnekleridir. Beklenen geri/ADJ yolu bağlam incelemesine dayanır. Özgün kaynak etiketleri decisions.json içinde korunur. On hedef A2 öğrenimine ve eşik seçimine katılmadı.
12 dış TRAIN belgesi geri/ADJ ile vokal/NOUN bağını doğrular. Yeni yap/VERB bağının CALIB desteği aşağıda ayrıca sayılır. “Geri kalanın” eski eşik belgesinden alınan regresyon kontrolüdür.

| CALIB | Kural etkin | Etiketle uyumlu | Uyuşmayan | Doğrulanamayan |
|---|---:|---:|---:|---:|
| Öğrenme, 24 belge | 0 | 0 | 0 | 0 |
| Eşik, 17 belge | 0 | 0 | 0 | 0 |
