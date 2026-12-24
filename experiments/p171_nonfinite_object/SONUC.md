# P171 fiilimsi ve nesne bağı

Sayılar, TRAIN kaynak etiketleriyle karşılaştırılan yerel iyelik desteğini gösterir. Kaldırılan destek hedefte belirtme seçmez. Modelin ilk aday seçimi veya A2 kabul başarımı ölçülmedi.

| Ana ölçüm | TRAIN | Ayrı TRAIN belgeleri |
|---|---:|---:|
| Ana payda | 187 | 26 |
| P170'in iyelik önerisi | 0 | 0 |
| Olası tamlayanla varsayımsal iyelik desteği | 13 | 0 |
| Fiilimsi denetiminden sonra kalan destek | 12 | 0 |
| Referansı belirtme olanlarda kaldırılan destek | 1 | 0 |
| Referansı iyelik olanlarda kaybedilen destek | 0 | 0 |

| Ayrı döküm | TRAIN | Ayrı TRAIN belgeleri |
|---|---:|---:|
| Önceden incelenen 18 kayıt dışındaki ana çiftler · çift | 174 | 26 |
| Önceden incelenen 18 kayıt dışındaki ana çiftler · veto | 0 | 0 |
| Şüpheli referanslar · çift | 3 | 1 |
| Şüpheli referanslar · veto | 1 | 0 |
| Çift dışı referanslar · çift | 68 | 8 |
| Çift dışı referanslar · veto | 1 | 0 |

## Önceden incelenen kayıtlar

| Bölüm | Kimlik · birim | Tamlayan adayı → hedef | Grup | Kaynak | Yerel iyelik desteği | Fiilimsi |
|---|---|---|---|---|---|---|
| train | 3.159.16 · 14 | kişilerin → isimleri | main | poss | 1 → 1 | — |
| train | 1.5.121 · 2 | Büyükbabanın → ağzı | main | poss | 1 → 1 | — |
| train | 3.169.18 · 40 | Avrupa'nın → sınırları | suspect | acc | 1 → 1 | — |
| train | 3.64.28 · 17 | ligin → tuzu | main | poss | 1 → 1 | — |
| train | 3.97.32 · 12 | ANAP'ın → barajı | main | acc | 1 → 0 | geçememeleri |
| train | 3.166.55 · 8 | ABD'nin → pozisyonu | main | poss | 1 → 1 | — |
| train | 3.143.76 · 40 | halkın → talebi | suspect | acc | 1 → 1 | — |
| train | 3.202.11 · 2 | Konakların → yanı | main | poss | 1 → 1 | — |
| train | 3.216.3 · 6 | Türkiye'nin → barışı | main | poss | 1 → 1 | — |
| train | 3.135.111 · 2 | Babanın → cevabı | main | poss | 1 → 1 | — |
| train | 3.304.68 · 2 | Yarının → savcıları | main | poss | 1 → 1 | — |
| train | 3.198.71 · 4 | takımın → kaptanı | main | poss | 1 → 1 | — |
| train | 3.217.246 · 8 | takımın → taraftarı | main | poss | 1 → 1 | — |
| train | 3.272.19 · 16 | konuların → gündemi | suspect | poss | 1 → 0 | etmesine |
| train | 3.94.70 · 52 | kameraların → bunu | outside | outside | 1 → 0 | ettiğini |
| train | 3.200.66 · 2 | Onların → saadeti | main | poss | 1 → 1 | — |
| train | 3.216.9 · 2 | Bunun → gereği | main | poss | 1 → 1 | — |
| heldout | 3.56.22 · 8 | sayın → bakanı | suspect | poss | 1 → 1 | — |

Ana sayımlar bilinen dört şüpheli hedefi ve çift dışı yolları hariç tutar. İncelenen örnekler tasarımda görüldü. Ayrı belge sütunu da TRAIN içi geliştirme verisidir. Tam aday zincirleri ve iki bağın konumları koşunun pairs.jsonl dosyasındadır.
