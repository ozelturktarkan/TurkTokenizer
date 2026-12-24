# P248 · Geri vokal yapmak ve seçilmeyen isim adayı

Altı hedefin **6/6** tanesinde A1 yalın vokal/NOUN adayını içeriyor. Bağ koşulları **6/6** konumda sağlandı. A3 geri/ADJ yolunu **6/6** konumda seçti. A2 bu yolun 217299 ID’sini **6/6** konumda yayımladı.
Bağ ve fiziksel kabul aynı konumda **6/6**. Tanık katkısı çıkarılırsa aynı 0,876515 eşiğinde 0/6 kabul kalıyor.

### Geri kararları

| Belge | Eylem | Bağ denetimi | A3 ID | Tanıksız A2 | Son A2 | Çıktı |
|---|---|---|---|---:|---:|---|
| Stefan Olsdal | yapar | alternative_noun | [217299] | 0,056626 | 0,984269 | MORPH [217299] |
| Mirkelam | yaptı | alternative_noun | [217299] | 0,069869 | 0,987390 | MORPH [217299] |
| No Doubt | yapmasıyla | alternative_noun | [217299] | 0,071597 | 0,987713 | MORPH [217299] |
| Orhan Atasoy | yaptı | alternative_noun | [217299] | 0,074245 | 0,988180 | MORPH [217299] |
| Meghan Trainor | yaptı | alternative_noun | [217299] | 0,077260 | 0,988672 | MORPH [217299] |
| Oyuna Devam | yapan | alternative_noun | [217299] | 0,073285 | 0,988014 | MORPH [217299] |

### Vokal kararları

İsim adayı yalnızca geri için bağlam bilgisi sağlar. Vokal ve sağdaki eylem P247 kararını korur. Vokal için yayımlanan yalın isim yolu sayısı 0/6.

| Belge | Kaynak türü | P247’nin seçtiği yol | Alternatif isim ID | Vokal çıktısı |
|---|---|---|---|---|
| Stefan Olsdal | VERB | vokal/ADJ → ADJ | [68886] | BPE [126, 119, 491] |
| Mirkelam | NOUN | vokal/ADJ → ADJ | [68886] | BPE [126, 119, 491] |
| No Doubt | NOUN | vokal/ADJ → ADJ | [68886] | BPE [126, 119, 491] |
| Orhan Atasoy | NOUN | vokal/ADJ → ADJ | [68886] | BPE [126, 119, 491] |
| Meghan Trainor | NOUN | vokal/ADJ → ADJ | [68886] | BPE [126, 119, 491] |
| Oyuna Devam | NOUN | vokal/ADJ → ADJ | [68886] | BPE [126, 119, 491] |

### P247 ile karşılaştırma

| Kontrol | Aynı karar ve cümle ID’leri | Yeni kural tetiklendi |
|---|---:|---:|
| P247’nin on kazanımı | 10/10 | 0 |
| P246’nın üç kazanımı | 3/3 | 0 |
| Zarflar ve gerisin geri | 15/15 | 0 |
| Ayrık, sıralı veya başka nesneli yapılar | 4/4 | 0 |
| Diğer isim bağları | 6/6 | 0 |
| Geri kalanın, BPE | 1/1 | 0 |

İncelenen konum dışında değişen fiziksel karar sayısı 0.

### Kanıtın kapsamı

Altı örnek daha önce incelenmiş TRAIN belgelerinden gelir. Kaynak altısında geri için ADJ, vokal için beşinde NOUN ve birinde VERB etiketi verir. Yeni geri/ADJ kabulleri arasında kaynak türüyle uyuşmayanların sayısı 0. Bu karşılaştırma bağımsız insan değerlendirmesi değildir.

CALIB’de 2440 cümle tarandı. 24 öğrenme belgesinde 0, 17 eşik belgesinde 0 olası üçlü bulundu. P247’nin tanık öncesi modeli ve eşiği korundu. P248’in tek katsayısı ayrı 12 TRAIN belgesinde öğrenildi (6,949277). Bu tanıklar genel geri ile vokal bağını destekler. Alternatif isim adayının kullanımı için ayrı kalibrasyon örneği yoktur.

Geri kalanın eski eşik belgesindeki regresyon kontrolüdür. Özgün kaynak etiketleri, komşu adayları ve iki modelin kararları `decisions.json` içindedir.
