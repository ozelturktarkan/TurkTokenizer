# P335 · Kaynaklar ve denetim

[Sonuç](SONUC.md) · [Kartlar](DESENLER.md) · [Desen kayıtları](DESENLER.md) · [Sayılar](summary.json) · [Makbuz](receipt.json) · [P334](../p334_cekerken_archive/SONUC.md)

## Dökümler

| Dosya | Kapsam |
|---|---|
| İlk kayıtlar (yerel kayıt) | 1.203 TRAIN adresi için P8 satır numarası, sözcük, seçim ve seçenekler. |
| Tarama (yerel kayıt) ve bağlam (yerel kayıt) | 1 hedef, bitişik kayıtlar, karşılaştırmalar ve yakın çevre için 295 cümle kaydı. |
| Kaynak (yerel kayıt) ve adaylar (yerel kayıt) | P15 etiketleri ve P21 üstverisi, sayımlar ve boşluk kayıtları. |
| İnceleme (yerel kayıt) | 1 etiket önerisi, bağlantılar, öbek aralıkları ve gerekçeler. |
| Önbellek (yerel kayıt), kanıt (yerel kayıt) ve sözlük (yerel kayıt) | 50 yazım, 268 fiziksel yol, kaynak ve sözlük satırları. |
| Geçmiş (yerel kayıt) ve hizalamalar (yerel kayıt) | Eski bağlam notları ve P21 ile UD dökümlerindeki koyarken taraması. |
| P250 (yerel kayıt) | 528. satırda DEV 3.99.31/13 için P185, P248 ve P249 kararları. |
| Yan karşılaştırmalar (yerel kayıt) | 133 ortaya, aynı belgede üç sonuçlar, altı niteleme ve P23 geçmişi. |
| P322 taraması (yerel kayıt) | Önceki 723 satır ve içindeki 120 ad köklü konum için adres karşılaştırması. |
| Kapanış (yerel kayıt) | 14 aşama, 120 adres, her biri için kararın kaynağı, anahtarlar, kimlikler ve aynı metnin ilk adresi. |
| [Kartlar](desenler.json) | D510–D519 ve adresleri. |

## Yöntem

1. [P334 makbuzu](../p334_cekerken_archive/receipt.json), [Desen kayıtları](DESENLER.md) ve P8 alanları (yerel kayıt) denetlendi. Veri makbuzunda (yerel kayıt) TRAIN atamaları ve dosya özeti doğrulandı. P8 TRAIN (yerel kayıt) satırlarının ikinci alanı ile seçenekleri okuyucuya (yerel kayıt) göre yorumlandı. 1.203 konumda P8, P12 ve P15 etiketleri karşılaştırıldı. İki yan konumda P8 ikinci alanı soru işareti ve P15 etiketi boş. Bunlar 3.310.3/14 ve 3.169.33/10.

2. P15 TRAIN (yerel kayıt) içindeki 364.498 konum NFC ve Türkçe küçük harf eşlemesiyle tarandı. D509 içindeki yedi adres doğrulandı. 3.310.5 ve iki tarafta ikişer kayıt tam alındı. Ortaya için sağdaki ilk sözcüğün koy ile başlaması veya kaynak kökünün çık olması ayrı sayıldı. Komşuluk pencereleri her yanda en çok dört sözcük. Tam cümleler bağlam dosyasında saklandı. Karakter aralıkları sıfır tabanlı, bitiş hariç. HTML vurguları UTF-16 ile kontrol edildi.

3. P322 (yerel kayıt) ile P334 (yerel kayıt) arasındaki önceki 119 ana kararın her biri kendi makbuzu üzerinden doğrulandı. Eski kararlara tek yeni karar eklendi. Aynı tam metinler bire bir eşleştirildi. P23 (yerel kayıt) içinde 44 numaralı düzeltme 3.50.55/14 çıkacak için. P21’e aktarılmadı.

4. P21 üstverisi (yerel kayıt), aday boşlukları (yerel kayıt), kurtarma (yerel kayıt), belge planı (yerel kayıt), tam (yerel kayıt) ve iç (yerel kayıt) sayımlar adres veya özgün yazılışla birleştirildi. Bir aday üstverisi satırının olmaması tek başına yokluk kanıtı sayılmadı.
5. P21 kilidi (yerel kayıt) ile deney kaydı (yerel kayıt) ve bu kayıt üzerinden değişiklik makbuzu (yerel kayıt) ile değişiklik dosyası (yerel kayıt) doğrulandı. Üst makbuz özeti P11 önbellek makbuzuyla (yerel kayıt) eşleşiyor. Bu makbuz eğitim önbelleğinin (yerel kayıt) özetini veriyor.
6. Yükleyici (yerel kayıt) ve önbellek kodu (yerel kayıt) izlenerek 50 yazım kontrol edildi. Çarpıcı, çekerken ve çıkacak için sırasıyla 4660, 4813 ve 5136. satırlardaki P21 değişiklik kayıtları kullanıldı. Koyarken, üst önbelleğin 41361. satırında. İlk kayıtlar da saklandı. P21 sözlük ekindeki (yerel kayıt) 32 kimlik, makbuzdaki (yerel kayıt) 345095–345126 aralığıyla birleştirildi. 345.127 girdiden 268 yolun kimlikleri ve yüzeyleri doğrulandı.
7. Sözlükte (yerel kayıt) 13888 koy, 13891 koyar, 13893 koymak ve 18120–18121 orta satırları incelendi. [Dönüştürücü](../early/P011/morphology_p11.py) Aor ile AorPart olaylarını ayırıyor. 135. satır fiilden sonra Agt etiketini V_AGENT olarak eşliyor. P12 eşlemesinde (yerel kayıt) koy, koyar, düşün, düşündür, çarp ve orta için ek şablon yok. P21 (yerel kayıt) önceki referansın eşlemesini kullanıyor.

8. İç değerlendirme (yerel kayıt), CALIB (yerel kayıt), DEV (yerel kayıt), BOUN TRAIN (yerel kayıt) ve IMST TRAIN (yerel kayıt) kayıtlarında koyarken için sırasıyla 0, 0, 1, 0 ve 0 tam eşleşme var. P250–P255 ve P259 makbuzları doğrulandı. P250’nin 528. satırındaki seçimler DEV’e ait. Yeni puan hesaplanmadı. Kapalı TEST açılmadı.

## Karar zinciri

| Aşama | Önceki ana inceleme | Makbuz |
|---|---|---|
| P322 | İnceleme (yerel kayıt) | [Makbuz](../p322_giderken_archive/receipt.json) |
| P323 | İnceleme (yerel kayıt) | [Makbuz](../p323_gelirken_archive/receipt.json) |
| P324 | İnceleme (yerel kayıt) | [Makbuz](../p324_cikarken_archive/receipt.json) |
| P325 | İnceleme (yerel kayıt) | [Makbuz](../p325_ederken_archive/receipt.json) |
| P326 | İnceleme (yerel kayıt) | [Makbuz](../p326_okurken_archive/receipt.json) |
| P327 | İnceleme (yerel kayıt) | [Makbuz](../p327_yerken_archive/receipt.json) |
| P328 | İnceleme (yerel kayıt) | [Makbuz](../p328_dusunurken_archive/receipt.json) |
| P329 | İnceleme (yerel kayıt) | [Makbuz](../p329_yazarken_archive/receipt.json) |
| P330 | İnceleme (yerel kayıt) | [Makbuz](../p330_cizerken_archive/receipt.json) |
| P331 | İnceleme (yerel kayıt) | [Makbuz](../p331_tutarken_archive/receipt.json) |
| P332 | İnceleme (yerel kayıt) | [Makbuz](../p332_donerken_archive/receipt.json) |
| P333 | İnceleme (yerel kayıt) | [Makbuz](../p333_batarken_archive/receipt.json) |
| P334 | İnceleme (yerel kayıt) | [Makbuz](../p334_cekerken_archive/receipt.json) |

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
