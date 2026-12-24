# P307 · Kaynaklar ve denetim

[Sonuç](SONUC.md) · [Kartlar](DESENLER.md) · [Desen kayıtları](DESENLER.md) · [Sayılar](summary.json) · [Makbuz](receipt.json) · [P306](../p306_tanima_tanimla_archive/SONUC.md)

## Dökümler

| Dosya | Kapsam |
|---|---|
| Tarama (yerel kayıt) | Dört hedef, yakın sözcükler ve karşılaştırma adresleri. |
| Kaynak (yerel kayıt) ve adaylar (yerel kayıt) | 283 TRAIN adresi, P15 etiketleri, kayıtlı P21 üstverisi, boşluklar ve sayımlar. |
| Bağlam (yerel kayıt) ve inceleme (yerel kayıt) | 36 cümle, dört adın sınırları, gerekçeler ve yakın bağlam. |
| Sözlük ve kod (yerel kayıt) | Kök yüzeyleri, ilgili ekler, üç yakın yolun parçaları ve kural satırları. |
| Hizalama taraması (yerel kayıt), hizalamalar (yerel kayıt) ve seçimler (yerel kayıt) | Kesmeli hedefler ve yakın biçimler. Üç iç kayıt ve bir CALIB karşılaştırması. |
| Dış TRAIN (yerel kayıt) | Dört BOUN ve üç IMST karşılaştırması. |
| [Kartlar](desenler.json) | D230–D239 ve ilişkili adresler. |

## Yöntem

1. [P306 makbuzu](../p306_tanima_tanimla_archive/receipt.json), D229 adresleri ve kayıtlı veriler doğrulandı. P15 TRAIN (yerel kayıt) içinde 364.498 konum incelendi. NFC, Türkçe küçük harf dönüşümü ve düz veya sağ kıvrımlı kesme eşlemesiyle kesmeden önce aç veya açma arandı. Özgün yazılış ve P15 sözcükleri korundu. Sıfır tabanlı sözcük indisleri, Unicode metin aralıkları ve UTF-16 HTML vurguları doğrulandı.
2. Bağlam için hedeflerin çevresinde aynı belgeden dört veya beş satır uzaklığa kadar metin ve 2.1.2659 ile 2.1.4099 seçeneğini örnekleri saklandı. Tekrarlanan adresler birleştirildi. İki kısa yönergenin tam metni ve P21 context_signature alanı karşılaştırıldı. Komşu cümleler yalnız bağlam yorumu için kullanıldı.
3. Oturum sözcüğünden hemen sonra aç ile başlayan 103 yüzey, teknik belgedeki 85 açın yazılışı, seçili yalın ve çekimli örnekler, P306’dan kesmeli karşılaştırmalar ve altı Sıralama kaydı eklendi. P306’daki 169 tıklat- komşusundan kanonik adayları PROPN üzerinde yalnız CASE_ACC ve POSS_3_SING olanlar seçildi. Kartlar örtüşüyor. Birleşimde 283 TRAIN adresi var. P23 (yerel kayıt) ile kesişim yok.
4. P21 üstverisi (yerel kayıt), aday boşlukları (yerel kayıt), kurtarma (yerel kayıt), belge planı (yerel kayıt), tam (yerel kayıt) ve iç (yerel kayıt) sayımlar adres veya özgün yazılışla birleştirildi. Bir aday üstverisi satırının olmaması tek başına yokluk kanıtı sayılmadı.
5. P21 kilidi (yerel kayıt), temel sözlük ve P9–P11 uzantılarıyla [kesme yeri](../early/P021/surface_candidates_p21.py), [ad okumaları](../early/P011/grammar_p11.py), [kalıtım](../early/P021/grammar_p21.py), [tür denetimi](../early/P021/typed_candidates_p21.py) ve [seçiciye giriş](../early/P021/pipeline_p21.py) statik olarak incelendi. Yüzey aramasında sözlükteki ROOT türü tam parçalar karşılaştırıldı. Sözlük kimlikleri yürütülebilir yol iddiası taşımıyor.
6. İç (yerel kayıt), CALIB (yerel kayıt) ve DEV (yerel kayıt) hizalamaları ile BOUN TRAIN (yerel kayıt) ve IMST TRAIN (yerel kayıt) içinde aynı kesmeli hedefler ve hizalama taramasında belirtilen yakın biçimler arandı. Dört hizalama ve yedi dış TRAIN adresi ana TRAIN dökümündeki 283 adresten farklı. Kesmeli hedefler için bu kaynaklarda karar yok. P259 iç kayıtları doğrulandı. P250–P255 makbuzları önceki arşiv bağlantıları için korundu. Kapalı TEST açılmadı. Bu sonuçlar geliştirme içindir.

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
