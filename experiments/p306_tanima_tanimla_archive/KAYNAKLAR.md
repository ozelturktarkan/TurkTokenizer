# P306 · Kaynaklar ve denetim

[Sonuç](SONUC.md) · [Kartlar](DESENLER.md) · [Desen kayıtları](DESENLER.md) · [Sayılar](summary.json) · [Makbuz](receipt.json) · [P305](../p305_tanimlama_archive/SONUC.md)

## Dökümler

| Dosya | Kapsam |
|---|---|
| Tarama (yerel kayıt) | Dokuz hedef, yakın sözcükler ve karşılaştırma adresleri. |
| Kaynak (yerel kayıt) ve adaylar (yerel kayıt) | 264 TRAIN adresi, P15 etiketleri, mevcut P21 üstverisi, boşluklar ve sayımlar. |
| Bağlam (yerel kayıt) ve inceleme (yerel kayıt) | Aynı belgedeki 32 cümle, dokuz adın sınırları ve gerekçeler. |
| Sözlük ve kod (yerel kayıt) | Dokuz kök yüzeyinin tam yazılışları, beş ek parçası ve ilgili kural satırları. |
| Hizalama taraması (yerel kayıt), iç kayıt (yerel kayıt) ve P259 (yerel kayıt) | Hedefler ve seçili yakın biçimler. Tek eşleşme karşılaştırma kaydı. |
| [Kartlar](desenler.json) | D220–D229 ve ilişkili adresler. |

## Yöntem

1. [P304](../p304_tanima_archive/receipt.json) ve [P305](../p305_tanimlama_archive/receipt.json) makbuzları doğrulandı. Önceki taramadan gelen dokuz konumun yazılışı, etiketi, cümlesi ve aday dökümü kaynakla karşılaştırıldı.
2. P15 TRAIN (yerel kayıt) içinde 364.498 konum tarandı. NFC, Türkçe küçük harf dönüşümü ve düz ya da sağ kıvrımlı kesme eşlemesiyle kesmeden önce tam tanıma veya tanımla arandı. Hedeflerin hepsinde özgün kesme U+0027. Arşivde özgün yazılış korundu. Sözcük indisi sıfır tabanlı. JSON aralıklarında bitiş hariç, HTML vurgularında UTF-16 birimleri kullanıldı.
3. 2.1 belgesinde kesme içeren 818 sözcükten 169’unun hemen ardından tıklat ile başlayan sözcük geldi. Ayrı olarak TRAIN genelinde kesme içeren ve kaynak etiketinde hem +Inf2+ hem +Prop+ bulunan 26 konum seçildi. Kümelerin dört adresi ortak. Hedefler, yakın bağlam, beş yalın Tanıma, iki tanımayı ve bir tanımlayın ile toplam 264 adres var. P23 (yerel kayıt) ile kesişim yok. Hedeflerin çevresindeki satırlar aynı belgede iki veya üç satır uzaklığa kadar saklandı.
4. P21 üstverisi (yerel kayıt), aday boşlukları (yerel kayıt), kurtarma (yerel kayıt), belge planı (yerel kayıt), tam (yerel kayıt) ve iç (yerel kayıt) sayımlar adres veya özgün yazılışla birleştirildi. Bir aday üstverisi satırının olmaması tek başına yokluk kanıtı sayılmadı.
5. P21 kilidi (yerel kayıt), temel sözlük ve P9–P11 uzantılarıyla [kesme yeri](../early/P021/surface_candidates_p21.py), [ad okumaları](../early/P011/grammar_p11.py), [kalıtım](../early/P021/grammar_p21.py), [tür denetimi](../early/P021/typed_candidates_p21.py) ve [seçiciye giriş](../early/P021/pipeline_p21.py) statik olarak incelendi. Yüzey aramasında sözlükteki ROOT türü tam parçalar karşılaştırıldı. Sözlük kimlikleri yürütülebilir yol iddiası taşımıyor.
6. İç (yerel kayıt), CALIB (yerel kayıt) ve DEV (yerel kayıt) hizalamaları ile BOUN TRAIN (yerel kayıt) ve IMST TRAIN (yerel kayıt) içinde aynı kesmeli hedefler ve hizalama taramasında belirtilen yakın biçimler arandı. İç kayıttaki 3.328.32/23 ana TRAIN kümesinde de yer alıyor. Bu adresi bir kez saydık. P259 yalnız bu adres için kullanıldı. P250–P255 makbuzları önceki arşiv bağlantılarının doğrulanması için korundu. Kapalı TEST açılmadı. Bu kayıtlar geliştirme içindir.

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
