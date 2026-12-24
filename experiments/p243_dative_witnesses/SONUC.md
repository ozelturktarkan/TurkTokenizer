# P243 · Dış TRAIN tanıklarıyla A2

Dört hedefte P242 A3 aynı tam fiil yolunu **4/4** kez önerdi. P243 A2 **4/4** kez bu yolu yayımladı. P242'ye göre **4** yeni doğru kabul var.

| Hedef | A3 öneri ID’leri | P242 A2 | P243 A2 | P242 → P243 rota ve ID |
|---|---|---:|---:|---|
| 2013-06-19 · göreve | [216957, 224237, 223729] | 0,440654 | 0,990295 | BPE [1758] → MORPH [216957, 224237, 223729] |
| 2013-07-07 · göreve | [216957, 224237, 223729] | 0,439397 | 0,990246 | BPE [1758] → MORPH [216957, 224237, 223729] |
| 2013-12-20 · iktidara | [216957, 224237, 223729] | 0,440990 | 0,990308 | BPE [1758] → MORPH [216957, 224237, 223729] |
| 2014-01-22 · göreve | [216957, 224237, 223729] | 0,437333 | 0,990165 | BPE [1758] → MORPH [216957, 224237, 223729] |

Üç TRAIN belgesinden öğrenilen katsayı 4,863871. P242 eşiği 0,876515. Hedef dışındaki tüm konumlar dört cümlenin 4 tanesinde aynı ID ve rotada kaldı.

## Kontroller

| Grup | P242 ile aynı cümle ID’leri ve rotaları | Bağ tetiklenen |
|---|---:|---:|
| Gerçek gelir/NOUN | 6/6 | 0 |
| İster istemez | 6/6 | 0 |
| Yönelme bağı bulunmayan gelir gelmez | 2/2 | 0 |

Üç farklı Vikipedi makalesi öğrenmeye birer olumlu örnek verdi. Dört hedef için doğruluk, bağlamdan incelenmiş gel/VERB + TAM_AOR + AGR_3_SING yoluna ve [216957, 224237, 223729] ID’lerine göre sayıldı. ParlaMint bu konumları gelir/NOUN etiketliyor.

P242’nin ayrı 17 eşik belgesinde bu bağ için örnek yoktu. Panel, önceden incelenen TRAIN cümlelerindeki değişimi ölçüyor. Yeni belgelerdeki yanlış kabul oranı açık kalıyor.
