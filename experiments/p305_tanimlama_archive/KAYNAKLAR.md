# P305 · Kaynaklar ve denetim

[Sonuç](SONUC.md) · [Kartlar](DESENLER.md) · [Desen kayıtları](DESENLER.md) · [Sayılar](summary.json) · [Makbuz](receipt.json) · [P304](../p304_tanima_archive/SONUC.md)

## Dökümler

| Dosya | Kapsam |
|---|---|
| Tarama (yerel kayıt) | TRAIN büyüklüğü, tanımla ile başlayan yüzeyler, hedefler ve karşılaştırma adresleri. |
| Kaynak (yerel kayıt) ve adaylar (yerel kayıt) | 176 TRAIN konumunun cümlesi, özgün etiketi, P15 adayları, mevcut P21 üstverisi ve sayımları. |
| Bağlam (yerel kayıt) ve inceleme (yerel kayıt) | 56 cümle, altı önerilen okuma, gerekçeler ve karşılaştırmalar. |
| Sözlük (yerel kayıt) | İki yazılış için ortak dört çözümlemenin kimlikleri ve özel ad seçenekleri. |
| Hizalama taraması (yerel kayıt), hizalamalar (yerel kayıt) ve seçimler (yerel kayıt) | Kayıtlı sekiz yakın biçim, parça kimlikleri ve seçili adresler için sonraki aşamalar. |
| Dış TRAIN (yerel kayıt) | BOUN kaydındaki tek tam eşleşme. |
| [Kartlar](desenler.json) | D210–D219 ve ilişkili adresler. |

## Yöntem

1. [P304 makbuzu](../p304_tanima_archive/receipt.json) ile önceki arşiv ve dökümler doğrulandı. D206 içindeki altı adresin etiketi, cümlesi, P15 ve P21 adayları yeniden eşleştirildi.
2. P15 TRAIN (yerel kayıt) içindeki 364.498 konumda NFC ve Türkçe küçük harf dönüşümüyle tam tanımlama yazılışı arandı. Özgün harfler korundu. Tanımla ile başlayan 151 konum farklı kökler içeriyor. Örnekler arasında tanımlar da var. Bu önek kümesinden ana altı konuma ek olarak tanımlama ile başlayan diğer biçimler, Tanımla’yı, tanımlayın ve tanımlayarak seçildi. Kaynak kökü tanımla olup daralma gösteren tanımlıyor ayrıca korundu.
3. Altı hedef için aynı belgedeki önceki ve sonraki 2, 7, 8, 3, 3 ve 2 satır saklandı. Özgün sıralama tarama (yerel kayıt) dosyasında. 56 satırın cümleleri tek boşlukla kuruldu. Belge ve cümle kimliğinden sonraki sözcük indisi sıfırdan başlıyor. HTML vurguları UTF-16 birimleriyle, JSON adresleri Unicode karakterleriyle hesaplandı.
4. Teknik belge 2.1 içinde son sözcüğü ayrı bir nokta işareti olan kayıtlarda, sondan ikinci sözcüğü -ma veya -me ile biten ve P15 adaylarında hem +Noun+Inf2+ hem +Neg+Imp+A2sg bulunan 50 konumu seçtik. Adaylar aynı kökten gelmek zorunda değil. Dağılım özgün etiketleri sayıyor. Aynı belgede Neg+Imp+A2sg ve Neg+Imp+A2pl ile biten kaynak etiketleri ayrıca sayıldı. P304’ten üç emir karşılaştırması korundu. Kümelerin birleşimi adresle tekilleştirildi. Seçili 176 adres P23 (yerel kayıt) ile kesişmiyor.
5. P21 üstverisi (yerel kayıt), aday boşlukları (yerel kayıt), kurtarma (yerel kayıt), belge planı (yerel kayıt), tam (yerel kayıt) ve iç (yerel kayıt) sayımlar birleştirildi. Aday yokluğu yalnız açık boşluk kaydına dayanıyor. P21 kilidinin (yerel kayıt) sözlük, temel ID listesi ve P9–P11 uzantı özetleri denetlendi. Parçalar sözlük düzeyinde eşleştirildi.
6. İç (yerel kayıt), CALIB (yerel kayıt) ve DEV (yerel kayıt) içinde tanıml ile başlayan 11 yazılış konumundan sekizinin kaynak kökü tanımla. Canlı DEV (yerel kayıt) ve P250–P255 karşılaştırmaları 3.96.2/24, P259 iç kaydı 3.347.42/24 için eklendi. [Puan farkı](../early/P018/context_evidence_p18.py) kayıtlı seçimin en yüksek rakibe göre farkı. P250 kaydı P185, P248 ve P249 seçimlerini içeriyor.
7. BOUN TRAIN (yerel kayıt) ve IMST TRAIN (yerel kayıt) kaynaklarında tam tanımlama yazılışı arandı. P304 dış TRAIN kaydının özgün satırı eşleşti. 176 ana TRAIN, bir CALIB, altı DEV ve bir dış TRAIN konumu ile toplam 184 adres var. İç kayıt zaten TRAIN içinde. Önceki 18 adrese notlar eklendi. 166 adres yeni. Kapalı TEST açılmadı. İnceleme geliştirme içindir.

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
