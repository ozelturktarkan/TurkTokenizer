# P239 · Geniş zaman ikilemelerinde beş TRAIN düzeltmesi

İki hedefte A3 beklenen fiil yolunu **2/2** kez seçti. A2 aynı fiziksel ID dizisini **2/2** kez yayımladı. “Ortaya çıkar çıkmaz”daki P185 kabulü korundu.

A2 uyumu 24 CALIB belgesinde öğrenildi. Eşik ayrı 17 belgede belirlendi. Eşik değeri 0,87965.

| TRAIN bağlamı | Beklenen fiil ID’leri | P185 çıkışı | P239 A3 önerisi ve ID’leri | P239 A2 puanı | P239 çıkışı ve yayımlanan ID’ler |
|---|---|---|---|---:|---|
| oradan çıkar çıkmaz · 1.11.200 | [146225, 224230, 223729] | MORPH [145580] | çık/VERB + TAM_AOR + AGR_3_SING [146225, 224230, 223729] | 0,91780 | MORPH [146225, 224230, 223729] |
| dışarı çıkar çıkmaz · 1.15.627 | [146225, 224230, 223729] | MORPH [145580] | çık/VERB + TAM_AOR + AGR_3_SING [146225, 224230, 223729] | 0,91987 | MORPH [146225, 224230, 223729] |
| ortaya çıkar çıkmaz · 1.3.255 | [146225, 224230, 223729] | MORPH [146225, 224230, 223729] | çık/VERB + TAM_AOR + AGR_3_SING [146225, 224230, 223729] | 0,94026 | MORPH [146225, 224230, 223729] |
| yer yemez · 1.3.306 | [71071, 224247, 223729] | MORPH [71195] | ye/VERB + TAM_AOR + AGR_3_SING [71071, 224247, 223729] | 0,62701 | BPE [425] |
| arkasını döner dönmez · 1.15.538 | [194779, 224233, 223729] | MORPH [194623] | dön/VERB + TAM_AOR + AGR_3_SING [194779, 224233, 223729] | 0,80008 | BPE [688, 270] |
| Gelir gelmez · 3.102.74 | [216956, 224237, 223729] | MORPH [216932] | gel/VERB + TAM_AOR + AGR_3_SING [216956, 224237, 223729] | 0,94917 | MORPH [216956, 224237, 223729] |

## A3 puan farkı

Değerler fiil adayının puanından yalın isim adayının puanı çıkarılarak hesaplandı.

| TRAIN bağlamı | P185 yerel → P239 | P185 bağlam → P239 | P185 toplam → P239 |
|---|---:|---:|---:|
| oradan çıkar çıkmaz | -4,77163 → -4,03581 | -0,34039 → 7,14711 | -5,11202 → 3,11130 |
| dışarı çıkar çıkmaz | -4,77163 → -4,03581 | 0,09997 → 7,31479 | -4,67166 → 3,27898 |
| ortaya çıkar çıkmaz | -4,77163 → -4,03581 | 7,80174 → 7,65787 | 3,03011 → 3,62206 |
| yer yemez | -7,72364 → -7,17617 | -1,11147 → 9,46935 | -8,83511 → 2,29318 |
| arkasını döner dönmez | -5,96965 → -4,66847 | -0,22416 → 7,48103 | -6,19381 → 2,81256 |
| Gelir gelmez | -7,70206 → -7,35253 | 0,58621 → 9,73941 | -7,11585 → 2,38687 |

Beş düzeltme dört TRAIN belgesindedir. İki ana hedef bu beş satırın içindedir. “Ortaya çıkar çıkmaz” özgün fiil etiketiyle eğitimde kalan kontroldür. Ölçüm etiket düzeltmesine uyumu ve bu kontroldeki gerilemeyi gösterir. Yeni belgelerde genelleme ayrıca ölçülmelidir.

Koşu klasöründe `label-edits.json` beş değişikliği, `decisions.json` iki modelin aday puanlarını ve kabul gerekçelerini, `gate.json` A2’nin bağlı olduğu A3 kimliğini ve kalibrasyon belgelerini içerir.
