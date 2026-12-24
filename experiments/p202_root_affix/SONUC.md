# P202 · P201 hibritinde kök ve ek katkısı

**512 haberdeki sonuç**

Üç tohum ve eşlenmiş belge aralığı, kök ile ek katkısı arasında güvenilir bir sıralama vermedi.

Birim hedef UTF-8 baytı başına bittir. Kapatınca farkın pozitif olması, o bilgiyi çıkarınca tahminin kötüleştiğini gösterir.

## P200 haberleri

512 örnek, 512 belge, 7868 hedef baytı. 508 örnekte kök, 491 örnekte ek, 490 örnekte her ikisi var.

| Tohum | İkisi açık | Kök kapalı | Ek kapalı | İkisi kapalı | Kökü kapatınca fark | Eki kapatınca fark |
|---:|---:|---:|---:|---:|---:|---:|
| 201 | 2.27826 | 2.27960 | 2.27989 | 2.28147 | +0.00134 | +0.00163 |
| 202 | 2.33239 | 2.33276 | 2.33327 | 2.33296 | +0.00037 | +0.00088 |
| 203 | 2.34722 | 2.35048 | 2.34819 | 2.35093 | +0.00326 | +0.00097 |

| Karşılaştırma | Üç tohum ortalaması | Eşlenmiş %95 belge aralığı |
|---|---:|---:|
| Kökü kapatınca | +0.00166 | [+0.00032, +0.00291] |
| Eki kapatınca | +0.00116 | [+0.00018, +0.00209] |
| Kökü kapatma eksi eki kapatma | +0.00050 | [-0.00091, +0.00187] |
| İkisini kapatınca | +0.00250 | [+0.00097, +0.00403] |

## Eski DEV

512 örnek, 36 belge, 6842 hedef baytı. 506 örnekte kök, 473 örnekte ek, 469 örnekte her ikisi var.

| Tohum | İkisi açık | Kök kapalı | Ek kapalı | İkisi kapalı | Kökü kapatınca fark | Eki kapatınca fark |
|---:|---:|---:|---:|---:|---:|---:|
| 201 | 2.47197 | 2.47189 | 2.47191 | 2.47218 | -0.00008 | -0.00006 |
| 202 | 2.52406 | 2.52220 | 2.52403 | 2.52248 | -0.00187 | -0.00003 |
| 203 | 2.52270 | 2.52575 | 2.52336 | 2.52541 | +0.00305 | +0.00066 |

| Karşılaştırma | Üç tohum ortalaması | Eşlenmiş %95 belge aralığı |
|---|---:|---:|
| Kökü kapatınca | +0.00037 | [-0.00139, +0.00200] |
| Eki kapatınca | +0.00019 | [-0.00072, +0.00112] |
| Kökü kapatma eksi eki kapatma | +0.00018 | [-0.00160, +0.00189] |
| İkisini kapatınca | +0.00044 | [-0.00168, +0.00236] |

P201’in iki kontrolüne göre en büyük mutlak tekrar farkı 0.00000000 bit/bayt. Haberlerdeki kök–ek karşılaştırması birincildir. Karar üç tohumda aynı yönü ve 4.000 eşlenmiş belge örneklemesinden gelen %95 aralığın sıfırı dışlamasını gerektirir. Aralık bu üç sabit tohum için belge değişkenliğini gösterir. Tek kanalı kapatma etkisi, diğer kanal açıkken ölçülür. İki etki etkileşim nedeniyle toplanamayabilir.
