# P544 · P200, P185 ve P21 için taban kararı

**Öneri** — P544’te P543 A’yı koruyalım. Uçtan uca karşılaştırmada P185’i güçlü bir ek referans olarak kullanalım. P200’ün eşit eğitim bütçeli devam tahmini yöntemini sonraki BPE karşılaştırmasına taşıyalım. Bu öneri üretim seçimini değiştirmiyor.

## %0,753 neyi ölçüyor?

[P200’ün birincil karşılaştırmasında](../p200_fresh_docs/SONUC.md) 512 haber, toplam 7.868 hedef baytı ve üç yeni başlangıç kullanıldı. P185 girdisiyle eğitilen küçük dil modeli 3,7931 bit/bayt, düz BPE kullanan aynı mimari 3,8219 bit/bayt kayıp verdi. Yuvarlanmamış ortalamalarla göreli düşüş %0,75254. Üç tohumda da yön aynı. P185 eksi BPE farkı −0,0288 bit/bayt. Sabit üç tohum için %95 belge aralığı [−0,0362, −0,0212].

Bu deneydeki tokenizer P185. P200 tasarımı (yerel kayıt) P185 ile düz BPE’yi karşılaştırıyor. P21 için ayrı bir kol yok. Sonuç kısa devam tahminini ölçüyor. Morfolojik seçim doğruluğuna %0,753 eklenemez.

## Morfolojide P185’in doğrudan karşılığı

| Karşılaştırma | P21 doğru | P185 doğru | P21 yanlış kabul | P185 yanlış kabul |
|---|---:|---:|---:|---:|
| Tekrar kullanılan 23.478 DEV sözcüğü | 19.293 | 19.522 | 174 | 155 |
| P225’te tam yolu puanlanabilen 3.148 sözcük | 2.379 | 2.453 | 258 | 260 |

[Kararlı P21](../early/P021/README-STABLE.md) ve [P185](../p185_plural_owner/SONUC.md) kayıtlarında DEV üzerinde P185’in 229 ek doğru kabulü ve 19 daha az uyuşmazlığı var. P185’in bu ölçümünde dört açılış canlı karşılaştırıldı, diğer sonuçlar önceki kayıttan taşındı. Tasarımda tekrar kullanılan DEV tek başına genellemeyi göstermez.

[P225’in doğrudan web karşılaştırmasında](../p225_blind_paths/SONUC.md) 96 kazanım ve 22 kayıp var. Net 74 doğru tam yol kazanıldı. Yedi yeni yanlış kabul açıldı ve beş eski yanlış giderildi. Net yanlış kabul farkı +2, %95 belge aralığı [−5, 9]. Yanlış kabulü artırmama koşulu gözlenen sayılarda sağlanmadı. 4.972 sözcüğün 1.824’ünde tekil tam yol referansı yoktu.

## P544’te neden aynı A kalıyor?

P185’in kayıtlı seçici kimliğinde (yerel kayıt) P21 tam modeline (yerel kayıt) ait ağırlık özeti bulunuyor. P21’in öğrenme kodu (yerel kayıt) yalnız iç modelde grup 0 maskesi kullanıyor. Tam model 210.096 doğal örneği görüyor. Bu kapsam, P543’ün ayırdığı 20.927 örneği de içeriyor.

[P543 A](../p543_kontrollu_a3/KOSU-INCELEMESI.md) ise 189.155 doğal öğrenme örneğiyle eski P21 iç ağırlıklarını birebir üretti. P544’te bu eşleşme korunursa 20.672 ek sütunun puan etkisi ayrılabilir. Aynı iç gruplarda tam P185 karşılaştırması eğitimle örtüşür ve ek kuralların etkisini de karıştırır.

## Sonraki ölçüm

P185’in mevcut sistemi ve kendi A2’si, kararlı P21 ile yeni A3’e özel A2’si olan aday sistem ayrı kollar olarak karşılaştırılabilir. Önce model tasarımında kullanılmamış ve belge, metin, eğitim örtüşmesi denetlenmiş bir panel gerekir. Doğru ve yanlış kabulü, BPE’ye dönüşü ve geri çözümü birlikte raporlayalım. Dil modeli etkisini ayrıca P200 yöntemiyle, aynı başlangıçlar, örnekler ve bütçe altında düz BPE dahil ölçelim. P200 haberlerini tekrar kullanırsak sonuç regresyon ölçümüdür. Bu çalışmada yeni eğitim, model değişikliği veya kapalı TEST kullanımı yok.