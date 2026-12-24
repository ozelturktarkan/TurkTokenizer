# P296 · Kaynaklar ve denetim

[Sonuç](SONUC.md) · [Kartlar](DESENLER.md) · [Sayım](summary.json) · [Makbuz](receipt.json) · [P295](../p295_zorunda_kalmak_archive/SONUC.md)

## Çıktılar

| Döküm | Kapsam |
|---|---|
| TRAIN (yerel kayıt) | 171 konum. Kaynak cümle, sözcük, adaylar, etiket, iç grup, mevcut P21 çok adaylı kayıt veya boşluk kaydı ve tam yazılış frekansları. |
| İnceleme (yerel kayıt) | 17 istek ve bir iyelik önerisi. DEV yorumu, gerekçeler ve yazım varyantları ayrı. |
| Parçalar (yerel kayıt) | 18 TRAIN adresinde iki yolun sözlükteki yazılış karşılıkları ve ID’leri. Model çıktısı değil. |
| Hizalama (yerel kayıt) | 35 CALIB, 18 DEV, 18 iç konum. Kayıtlı P21 seçimleri, P259 tanıkları, DEV canlı kararları ve çalışma rotaları. |
| UD TRAIN (yerel kayıt) | 49 BOUN ve 37 IMST konumu. Cümle, sözcük başlığı, varsa alt birimler ve kaynak satırı. |
| [Desen kayıtları](DESENLER.md) ve [kartlar](desenler.json) | 171 + 35 + 18 + 86 = 310 ayrı adres. İç değerlendirme adresleri TRAIN satırlarıyla birleştirildi. |

## Yöntem

1. [P295 makbuzu](../p295_zorunda_kalmak_archive/receipt.json), [Desen kayıtları](DESENLER.md), kaynak etiketleri (yerel kayıt) ve aday önerileri (yerel kayıt) karşılaştırıldı. Eski kartlar korunarak D120–D129 eklendi.
2. P15 TRAIN (yerel kayıt) içinde belge, cümle ve sıfır tabanlı sözcük indisi korundu. Yüzey karşılaştırmasında NFC ve Türkçe I/İ küçük harf dönüşümü kullanıldı. Kesme veya noktalama silinmedi. Kaynak etiketi ya da adaylarından en az biri +Opt+A1sg ile bitenler ayrıca tarandı. Bu birleşimde son eşleşmesi dışında kalan kayıt yok. Ayrı yazılış sayıları özgün harfleri koruyor. P295’teki 82 adres sırası, yazılışı ve etiketiyle eşleşiyor.
3. P21 metadata (yerel kayıt) içinde son iki olayı TAM_OPT ve AGR_1_SING olan adaylar yüzey koşulundan bağımsız arandı. 65 konumda 97 aday bulundu. 124 metadata, bir aday boşluğu (yerel kayıt) ve 46 listesi bilinmeyen konum var. Kurtarılan yollar (yerel kayıt) ve P23 incelemesi (yerel kayıt) ile bu adreslerde eşleşme yok. Tam ve iç frekanslar sözcüğün özgün yazılışı ile alındı. Tam sözcük sayımı bir konumun aday listesi veya eksik etiketi yerine kullanılmadı.
4. Kilit (yerel kayıt) ile sözlük ve ID kayıtları doğrulandı. Parça karşılaştırması kök, tür, olay ve yüzey üzerinden yapıldı. “Uyanayım”da ZERO_NOUN kanonik yolda korundu. Bu olaya tek başına karşılık gelen sözlük birimi bulunmadığından dizide ayrıca ID gösterilmedi. ∅ açıkça boş yüzey taşıyan birimi gösteriyor. Parçalar sözcüğü yeniden oluşturuyor. Aday kanıtı sözlük birleştirmesinden değil konumun mevcut metadata kaydından geliyor.
5. İç (yerel kayıt), CALIB (yerel kayıt) ve DEV (yerel kayıt) kayıtlarında son eşleşmesi, kaynak ve seçilen yolun kip/kişi sonu birlikte tarandı. Her sözcük için seçili parçalar ve ID yüzeyleri karşılaştırıldı. Tam yol eşleşmesi aynı kanonik anahtarı ifade ediyor. Kabul sayısı yalnız canlı DEV (yerel kayıt) kayıtlarından. P250 eşleştirmesinden P185, P248 ve P249 alındı. P251–P255 ayrı okundu. P259 için görülme bilgisi iç eğitim kapsamındadır.
6. BOUN TRAIN (yerel kayıt) ve IMST TRAIN (yerel kayıt) içinde sözcük yüzeyi ve aynı birimde Mood=Opt, Person=1, Number=Sing birlikteliği arandı. Çok parçalı sözcük başlığı bir kez sayıldı. Adresler cümle kimliği ve metindeki karakter başlangıcını gösteriyor. Dış kaynaklar ve ana bölümler bağımsız başarı ölçümü sayılmadı.
7. Gövde ayrımı 82 etiket ve 17 bağlam önerisinin tek tek okuması içindir. Yazım denetiminde -ayım veya -eyim öncesindeki y, olumsuz -me ve iki “diyeyim” ayrı tutuldu. Bu örnekler dışına uzanan bir otomatik çözümleme kuralı getirilmedi. Aday bulunmayan yazımlar ve etiket tartışmaları seçici hatası sayılmadı.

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
