# P301 · Kaynaklar ve denetim

[Sonuç](SONUC.md) · [Kartlar](DESENLER.md) · [Desen kayıtları](DESENLER.md) · [Sayılar](summary.json) · [Makbuz](receipt.json) · [P300](../p300_olaylari_archive/SONUC.md)

## Dökümler

| Dosya | Kapsam |
|---|---|
| Tarama (yerel kayıt) | P15 TRAIN sayısı, hedefler, ekli biçimler, karşılaştırmalar, bağlam adresleri ve P23 kesişimi. |
| Kaynak (yerel kayıt) ve adaylar (yerel kayıt) | P300’den 25 hedef ve dört ekli karşılaştırma. Özgün yazılış, cümle, P15 ve P21 adayları, belge grubu ve frekanslar. |
| TRAIN komşuları (yerel kayıt) | 89 konum. İlişkiyi taşıyan veya araya giren sözcüklerle seçili bağlam öğeleri. |
| Karşılaştırmalar (yerel kayıt) | Yedi çoğul ad ve “senin” sonrasında iki tekil ad. P15 kaynakları ve mevcut P21 aday kayıtları. |
| İnceleme (yerel kayıt) | 25 hedef, dört ekli karşılaştırma, dokuz diğer ad, bir nesne önerisi, bir CALIB, bir DEV ve dokuz dış TRAIN yorumu. |
| Sözlük parçaları (yerel kayıt) | Olay adından başlayan on küçük harfli yol. Tam ve iç frekanslar özgün yazılışa göre ayrıca kayıtlı. |
| Hizalama (yerel kayıt) ve seçimler (yerel kayıt) | Aynı beş adresin P21 kayıtları, parça ve seçim bilgileri. |
| Ek hizalama (yerel kayıt) ve iç komşular (yerel kayıt) | İki CALIB, üç DEV komşusu, iç değerlendirmede üç karşılaştırma ve altı komşu. |
| Dış TRAIN (yerel kayıt) | Yedi BOUN ve iki IMST sözcüğü. Kaynak satırı, çözümleme ve bağımlılık bilgisi. |
| [Kartlar](desenler.json) ve ön sayım (yerel kayıt) | D170–D179 ve önerilen sonraki incelemenin beş TRAIN adresi. Ön sayım ayrı tutuldu. |

## Yöntem

1. [P300 makbuzu](../p300_olaylari_archive/receipt.json), [Desen kayıtları](DESENLER.md) ve kullanılan dökümler SHA-256 ile doğrulandı. Önceki 154 konum içinden NFC ve Türkçe küçük harf dönüşümüyle olayların, olaylarının ve olaylarını eşleştirildi. Sayım özgün raw alanıyla yapıldı. Eski surface alanı P299’daki tekil hedef taramasından geliyor.
2. P15 TRAIN (yerel kayıt) içindeki 364.498 konum tarandı. Ana ve ekli 29 adresin metinleri, kaynakları, özgün ve P12 etiketleri doğrulandı. Tekrar eden sözcükler cümle kimliği ve sıfır tabanlı sözcük indisiyle ayrıldı. Aradaki sözcük sayısı iki indisin farkından bir çıkarılarak bulundu. Sıralı yapıda bu uzaklık boş bırakıldı. Birincil bağlantı başka olası eşleri dışlamıyor.
3. Sonu -ların veya -lerin olan ve P15 etiketinde +Noun+A3pl+P2sg+Nom bulunan sözcükler ayrıldı. “Senin” hemen sonrasında bu iki sonla eşleşme yoktu. Tekil karşılaştırma için “senin” sonrası -ın, -in, -un veya -ün ile biten, +Noun+A3sg+P2sg+Nom etiketli ve ilgi adayı olan adlar seçildi. P23 kaynak incelemesinde (yerel kayıt) yedi çoğul adın ikisi kayıtlı. Tarihsel düzeltmeler korunuyor.
4. P21 üstverisi (yerel kayıt), aday boşlukları (yerel kayıt), kurtarma (yerel kayıt), belge planı (yerel kayıt), tam (yerel kayıt) ve iç (yerel kayıt) frekanslar aynı adres ve yazılışla okundu. Karşıt eğitim üstverisinde bir satırın bulunmaması, aday yokluğu sayılmadı. P21 kilidi (yerel kayıt) ile sözlük, temel ID listesi ve P9–P11 uzantıları doğrulandı.
5. İç (yerel kayıt), CALIB (yerel kayıt), DEV (yerel kayıt) ve canlı DEV (yerel kayıt) seçimleri mevcut kayıtlardan okundu. [Puan farkı](../early/P018/context_evidence_p18.py) seçilen yol ile en yüksek rakip arasındaki farktır. Eşik ayarlanmadı. P250, P185 ile P248 ve P249’u taşıyor. P251–P255 ve P259 ayrıca denetlendi.
6. BOUN TRAIN (yerel kayıt) ve IMST TRAIN (yerel kayıt) için P300’deki beş ilgili konuma ek olarak NOUN, Case=Nom, Number=Plur, Number[psor]=Sing ve Person[psor]=2 koşullarını birlikte taşıyan dört sözcük bulundu. İki sözcük aynı cümlede. Dış etiketler özgün biçimleriyle tutuldu. Burada bağımsız bir değerlendirme yapılmadı.
7. 127 TRAIN, üç CALIB, dört DEV ve dokuz dış TRAIN adresi toplam 143 konum oluşturuyor. İç seçimler aynı TRAIN adreslerine bağlı. JSON konumları Unicode karakterleriyle, arşiv vurguları UTF-16 birimleriyle tutuldu. Önceki 46 adres korundu ve 97 yeni adres eklendi. Kapalı TEST kullanılmadı.

## Kayıtlı koşular

| Aşama | Rapor | Veri | Makbuz |
|---|---|---|
| P250 | Sonuç (yerel kayıt) | Kayıt (yerel kayıt) | [Makbuz](../p250_regression/runs/20261215T024930610319Z/receipt.json) |
| P251 | Sonuç (yerel kayıt) | Kayıt (yerel kayıt) | [Makbuz](../p251_scoped_pairs/runs/20261215T034803953856Z/receipt.json) |
| P252 | Sonuç (yerel kayıt) | Kayıt (yerel kayıt) | [Makbuz](../p252_agreement_gate/runs/20261215T041314634584Z/receipt.json) |
| P253 | Sonuç (yerel kayıt) | Kayıt (yerel kayıt) | [Makbuz](../p253_cok_context/runs/20261215T050239990404Z/receipt.json) |
| P254 | Sonuç (yerel kayıt) | Kayıt (yerel kayıt) | [Makbuz](../p254_cok_crossfit/runs/20261215T053740284876Z/receipt.json) |
| P255 | Sonuç (yerel kayıt) | Kayıt (yerel kayıt) | [Makbuz](../p255_cok_right_pos/runs/20261215T055734197874Z-report1/receipt.json) |
| P259 | Sonuç (yerel kayıt) | Kayıt (yerel kayıt) | [Makbuz](../p259_unseen_forms/runs/20261215T091030921930Z/receipt.json) |

Bütün yorumlar ajan taslağıdır. Yeni model çalıştırılmadı. Kayıtlı sonuçların ve çıktıların SHA-256 özetleri makbuzda saklandı.
